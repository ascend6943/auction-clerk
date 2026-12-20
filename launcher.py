"""Auction Clerk desktop server manager."""
import multiprocessing

if __name__ == "__main__":
    multiprocessing.freeze_support()

import json
import os
import subprocess
import sys
import tempfile
import time
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from urllib.request import urlopen

if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")

from server import addresses, launch, save_copy, validate


def open_url(url):
    if sys.platform == "win32":
        os.startfile(url)
    else:
        env = os.environ.copy()
        env["LD_LIBRARY_PATH"] = env.get("LD_LIBRARY_PATH_ORIG", "")
        subprocess.Popen(["xdg-open", url], env=env)


class Manager:
    process = None
    closing = False
    ready = False
    stop_deadline = None

    def __init__(self, root, folder):
        self.root = root
        self.config = folder / "settings.json"
        saved = {}
        if self.config.exists():
            saved = json.loads(self.config.read_text(encoding="utf-8"))
        self.path = Path(saved.get("database", folder / "Auction Clerk.sqlite3"))
        self.port = tk.StringVar(value=str(saved.get("port", 8000)))
        self.lan = tk.BooleanVar(value=saved.get("lan", True))
        root.title("Auction Clerk Server")
        root.protocol("WM_DELETE_WINDOW", self.quit)
        root.columnconfigure(0, weight=1)
        root.minsize(610, 470)
        tk.Label(root, text="Auction Clerk    /    Server", bg="#14293f", fg="white",
                 font=("Arial", 17, "bold"), anchor="w", padx=24, pady=16).grid(sticky="ew")
        body = ttk.Frame(root, padding=22)
        body.grid(sticky="nsew")
        body.columnconfigure(0, weight=1)
        self.status = ttk.Label(body, font=("Arial", 14, "bold"))
        self.status.grid(sticky="w")
        controls = ttk.Frame(body)
        controls.grid(sticky="ew", pady=12)
        self.toggle = ttk.Button(controls, command=self.toggle_server)
        self.toggle.pack(side="left")
        self.network = ttk.Checkbutton(controls, text="Share on trusted network", variable=self.lan)
        self.network.pack(side="left", padx=16)
        ttk.Label(controls, text="Port").pack(side="left")
        self.entry = ttk.Entry(controls, width=7, textvariable=self.port)
        self.entry.pack(side="left", padx=6)
        self.links = tk.Text(body, height=6, width=63, padx=10, pady=8, wrap="word",
                             font=("Arial", 11), relief="flat", bg="white")
        self.links.grid(sticky="ew")
        self.open_app = ttk.Button(body, text="Open Auction Clerk", command=lambda: open_url(self.url))
        self.open_app.grid(sticky="w", pady=10)
        ttk.Separator(body).grid(sticky="ew", pady=6)
        ttk.Label(body, text="Database", font=("Arial", 11, "bold")).grid(sticky="w")
        self.filename = ttk.Label(body, wraplength=550)
        self.filename.grid(sticky="w", pady=6)
        files = ttk.Frame(body)
        files.grid(sticky="ew")
        self.load = ttk.Button(files, text="Open database…", command=self.choose)
        self.new = ttk.Button(files, text="New database…", command=lambda: self.choose(True))
        self.copy = ttk.Button(files, text="Save a copy…", command=self.backup)
        for button in (self.load, self.new, self.copy):
            button.pack(side="left", padx=(0, 6))
        ttk.Label(body, text="Changes save automatically. Stop the server to switch databases.\n"
                  "Anyone on a shared network who can reach the server can edit sales.",
                  foreground="#475569").grid(sticky="w", pady=10)
        self.help = ttk.Button(body, text="Help & manuals", command=lambda: open_url(self.url + "/help/"))
        self.help.grid(sticky="w")
        self.state("Stopped")
        self.start(create=not saved and not self.path.exists())

    def state(self, label, details="", busy=False):
        self.status.configure(text=label, foreground="#256b45" if self.ready else "#14293f")
        self.filename.configure(text=str(self.path))
        self.links.configure(state="normal")
        self.links.delete("1.0", "end")
        self.links.insert("end", details)
        self.links.configure(state="disabled")
        self.toggle.configure(text="Stop server" if self.ready else "Start server",
                              state="disabled" if busy else "normal")
        for widget in (self.network, self.entry, self.load, self.new):
            widget.configure(state="disabled" if busy or self.ready else "normal")
        for widget in (self.help, self.open_app):
            widget.configure(state="normal" if self.ready else "disabled")
        self.copy.configure(state="normal" if not busy and self.path.is_file() else "disabled")

    def start(self, create=False):
        try:
            port = int(self.port.get())
            if not 1024 <= port <= 65535:
                raise ValueError
        except ValueError:
            self.state("Stopped", "Enter a port from 1024 to 65535.")
            return
        if not create and not self.path.is_file():
            self.state("Database not found", "Choose Open database to locate your file, or New database to start fresh.")
            return
        self.state("Starting…", busy=True)
        self.process, self.pipe = launch(self.path, port, self.lan.get(), create)
        self.error = ""
        self.root.after(150, self.monitor)

    def monitor(self):
        # Windows can raise BrokenPipeError in poll() itself after the worker
        # exits. During shutdown only the process handle matters.
        if self.stop_deadline is None:
            try:
                kind, value = self.pipe.recv() if self.pipe.poll() else (None, None)
            except (EOFError, OSError):
                kind = None
            if kind == "error":
                self.error = value
            elif kind == "ready" and not self.closing:
                self.ready = True
                self.url = f"http://127.0.0.1:{value}"
                info = f"This computer:  {self.url}\n"
                if self.lan.get():
                    urls = addresses(value)
                    info += "Other devices on the same network:\n" + (
                        "\n".join(urls) or "Connect to Wi-Fi or Ethernet and restart the server.")
                else:
                    info += "Network sharing is off."
                self.state("Server running", info)
                try:
                    pending = self.config.with_suffix(".tmp")
                    pending.write_text(json.dumps({"database": str(self.path), "port": value,
                                                   "lan": self.lan.get()}), encoding="utf-8")
                    pending.replace(self.config)
                except OSError as error:
                    messagebox.showwarning("Could not remember settings", str(error))
        if self.process.is_alive():
            if self.stop_deadline is not None and time.monotonic() >= self.stop_deadline:
                # Allow Waitress its full 30-second grace period before escalation.
                self.stop_deadline = time.monotonic() + 5
                self.error = "Server did not respond and was forced to stop. Check the last sale before continuing."
                try:
                    self.process.kill()
                except OSError as error:
                    self.state("Could not stop server", str(error), busy=True)
            self.root.after(300, self.monitor)
            return
        self.process.join()
        self.process.close()
        self.pipe.close()
        self.process = None
        self.stop_deadline = None
        if self.closing:
            self.root.destroy()
            return
        if self.ready:
            self.error = "The server exited unexpectedly. Start it again."
        self.ready = False
        self.state("Stopped", self.error or "Click Start server to resume.")

    def toggle_server(self):
        if self.process is None:
            self.start()
        elif self.stop_deadline is None:
            self.ready = False
            self.stop_deadline = time.monotonic() + 35
            self.state("Stopping…", "Waiting for the server to finish active requests.", busy=True)
            try:
                self.pipe.send("stop")
            except OSError:
                pass

    def quit(self):
        if self.process is None:
            self.root.destroy()
        elif not self.closing:
            self.closing = True
            self.toggle_server()

    def choose(self, new=False):
        dialog = filedialog.asksaveasfilename if new else filedialog.askopenfilename
        name = dialog(title="New database (choose a new name)" if new else "Open Auction Clerk database",
                      defaultextension=".sqlite3", filetypes=[("Auction Clerk", "*.sqlite3"), ("All files", "*")])
        if not name:
            return
        path = Path(name).resolve()
        try:
            if new and path.exists():
                raise ValueError("Choose a new filename. Existing databases are never overwritten.")
            if not new:
                validate(path)
        except Exception as error:
            messagebox.showerror("Cannot open database", str(error))
            return
        self.path = path
        self.start(create=new)

    def backup(self):
        name = filedialog.asksaveasfilename(title="Save a copy under a new name",
                 initialfile=datetime.now().strftime("Auction-%Y-%m-%d-%H%M%S.sqlite3"),
                 defaultextension=".sqlite3", filetypes=[("Auction Clerk", "*.sqlite3")])
        if name:
            try:
                save_copy(self.path, Path(name))
            except FileExistsError:
                messagebox.showerror("Already exists", "Choose a different filename to keep your original safe.")
            except Exception as error:
                messagebox.showerror("Could not save copy", str(error))
            else:
                messagebox.showinfo("Copy saved", f"Saved all events to:\n{name}\n\nYou are still using the original.")


def test_launcher(folder):
    """Drive the actual Tk callbacks, including stop/restart on the same port."""
    import socket

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    (folder / "settings.json").write_text(json.dumps({
        "database": str(folder / "Transfer.sqlite3"), "port": port, "lan": False,
    }), encoding="utf-8")
    root = tk.Tk()
    root.withdraw()
    manager = Manager(root, folder)

    def wait_for(condition):
        deadline = time.monotonic() + 15
        while not condition():
            if time.monotonic() > deadline:
                raise RuntimeError("Launcher state transition timed out")
            root.update()
            time.sleep(0.02)

    try:
        for _ in range(2):
            wait_for(lambda: manager.ready)
            with urlopen(manager.url, timeout=5) as page:
                assert b"Demo" in page.read()
            manager.toggle.invoke()
            wait_for(lambda: manager.process is None)
            assert not manager.error and manager.status.cget("text") == "Stopped"
            manager.toggle.invoke()
        wait_for(lambda: manager.ready)
        manager.quit()
        wait_for(lambda: manager.process is None)
    finally:
        if manager.process is not None:
            manager.process.kill()
            manager.process.join(5)


def smoke_test():
    """Exercise the frozen application with disposable files and no network sharing."""
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "Test auction.sqlite3"
        for create in (True, False):
            process, pipe = launch(path, 0, False, create)
            try:
                assert pipe.poll(60), "Startup timed out"
                kind, value = pipe.recv()
                assert kind == "ready", value
                for route, expected in [("/", b"Sale events"), ("/help/", b"User Guide"),
                                        ("/help/technical/", b"Technical Manual")]:
                    with urlopen(f"http://127.0.0.1:{value}{route}", timeout=10) as page:
                        assert expected in page.read()
                if create:
                    import sqlite3
                    with sqlite3.connect(path) as db:
                        db.execute("INSERT INTO clerk_event(title,sale_date,location,notes,created_at) "
                                   "VALUES('Demo','2026-01-01','','',CURRENT_TIMESTAMP)")
                    db.close()
                    with urlopen(f"http://127.0.0.1:{value}/events/1/report.pdf") as pdf:
                        assert pdf.read().startswith(b"%PDF")
                    copy = Path(temp) / "Transfer.sqlite3"
                    save_copy(path, copy)
                    path = copy
                else:
                    with urlopen(f"http://127.0.0.1:{value}/") as page:
                        assert b"Demo" in page.read()
                pipe.send("stop")
            finally:
                pipe.close()
                process.join(15)
                if process.is_alive():
                    process.terminate()
                    raise RuntimeError("Server did not stop")
            assert process.exitcode == 0
        if sys.platform == "win32" or os.environ.get("DISPLAY"):
            test_launcher(Path(temp))


if __name__ == "__main__":
    if "--smoke-test" in sys.argv:
        smoke_test()
    else:
        root = tk.Tk()
        folder = Path(os.environ.get("LOCALAPPDATA") or os.environ.get("XDG_DATA_HOME")
                      or Path.home() / ".local/share") / "AuctionClerk"
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        Manager(root, folder)
        root.mainloop()
