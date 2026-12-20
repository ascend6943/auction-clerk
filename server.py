"""Local file operations and isolated server process for Auction Clerk."""
import os
import secrets
import socket
import sqlite3
from contextlib import closing
from datetime import datetime
from ipaddress import ip_address
from pathlib import Path

import psutil
from filelock import FileLock, Timeout


def addresses(port):
    up = psutil.net_if_stats()
    ips = {
        item.address for name, items in psutil.net_if_addrs().items()
        if name in up and up[name].isup
        for item in items if item.family == socket.AF_INET
        and ip_address(item.address).is_private and not ip_address(item.address).is_loopback
        and not ip_address(item.address).is_link_local
    }
    return [f"http://{ip}:{port}" for ip in sorted(ips)]


def read_database(path):
    return sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=10)


def validate(path):
    with closing(read_database(path)) as db:
        tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not {"django_migrations", "clerk_event", "clerk_bidder", "clerk_sale"} <= tables:
            raise ValueError("Choose an Auction Clerk database, not a spreadsheet or another database.")
        if db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise ValueError("This database is damaged. Open a backup instead.")
        return {row[0] for row in db.execute("SELECT name FROM django_migrations WHERE app='clerk'")}


def save_copy(source, destination):
    """Create a standalone snapshot, including committed changes in the SQLite WAL."""
    with closing(read_database(source)) as db:
        destination.touch(exist_ok=False, mode=0o600)
        try:
            with closing(sqlite3.connect(destination)) as copy:
                db.backup(copy)
                copy.execute("PRAGMA journal_mode=DELETE")
            validate(destination)
        except Exception:
            destination.unlink(missing_ok=True)
            raise


def serve(pipe, path, port, lan, create):
    # A fresh process keeps Django's settings and connections tied to one database.
    os.environ["AUCTION_DATABASE"] = str(path)
    os.environ["DJANGO_SETTINGS_MODULE"] = "clerk_site.settings"
    os.environ["DJANGO_SECRET_KEY"] = secrets.token_urlsafe(50)
    try:
        from django.core.management import call_command
        from django.core.wsgi import get_wsgi_application
        from django.db import connection
        from django.db.migrations.executor import MigrationExecutor
        from waitress import create_server, wasyncore

        app = get_wsgi_application()
        with FileLock(str(path) + ".lock", timeout=0):
            if create:
                path.touch(exist_ok=False, mode=0o600)
            else:
                applied = validate(path)
                loader = MigrationExecutor(connection).loader
                known = {name for app_name, name in loader.disk_migrations if app_name == "clerk"}
                if applied - known:
                    raise ValueError("This database needs a newer version of Auction Clerk.")
                if applied != known:
                    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
                    save_copy(path, path.with_name(f"{path.stem}-before-upgrade-{stamp}.sqlite3"))
            try:
                call_command("migrate", interactive=False, verbosity=0)
            finally:
                connection.close()
            try:
                server = create_server(app, host="0.0.0.0" if lan else "127.0.0.1",
                                       port=port, expose_tracebacks=False)
            except OSError as error:
                raise RuntimeError(f"Cannot use port {port}. Choose another port, such as {port+1}.") from error
            try:
                pipe.send(("ready", int(server.effective_port)))
                while not pipe.poll():
                    wasyncore.loop(timeout=0.2, count=1, map=server._map)
                try:
                    pipe.recv()
                except (EOFError, OSError):
                    pass  # Launcher was closed.
            finally:
                server.task_dispatcher.shutdown(timeout=30)
                wasyncore.close_all(map=server._map)
    except Timeout:
        pipe.send(("error", "This database is already open in another Auction Clerk server."))
    except Exception as error:
        pipe.send(("error", str(error)))
    finally:
        pipe.close()


def launch(path, port, lan, create=False):
    from multiprocessing import get_context

    context = get_context("spawn")
    parent, child = context.Pipe()
    process = context.Process(target=serve, args=(child, Path(path), port, lan, create))
    process.start()
    child.close()
    return process, parent
