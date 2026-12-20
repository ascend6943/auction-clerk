# Auction Clerk

A small Django app for clerking a small family sale on a local network. It is
built for one or a few modest family auctions, not for commercial auction houses
or public internet use. It replaces a manual clerking spreadsheet: a sales
ledger, numbered bidders, per-bidder checkout sheets, and spreadsheet exports.

## Download and run offline

Get the [latest release](https://github.com/ascend6943/auction-clerk/releases/latest).
Choose **AuctionClerk-Setup-x64.exe** for Windows, **AuctionClerk-Server-amd64.deb**
for Ubuntu/Debian, or the portable Windows EXE or Linux AppImage. Each package
includes the server, Python, app dependencies and manuals. No pip or internet
connection is required on the auction computer.

Launch **Auction Clerk Server**, then click **Open Auction Clerk**. Other devices
use the displayed LAN address in their browsers. Use **Save a copy** to transfer
all records. Stop the server to **Open database**. See the
[User Guide](USER_GUIDE.md) for setup, transfer and printing instructions.

## Screenshot

![Auction Clerk workspace for a test family sale](docs/auction-clerk-workspace.png)

## Features

- Manage events, export spreadsheets and print a PDF report from **Sale events**.
- Optionally pre-load lots to reserve their numbers. Type a reserved number to fill in its item and quantity, or leave the number blank for a new item.
- Review sales newest first in **Sales history**. See each buyer's lots and totals in **Bidders**.
- Quick entry of lots: enter the amount and buyer at sale time.
- Type a bidder number or name and press Tab to accept the highlighted suggestion.
- Bidders are numbered from 1 within each event; names/phones can be added later.
- Live totals for the sale, each bidder, and unassigned lots.
- Printable checkout sheets: find one buyer by number/name, or print all at once.
- CSV and `.xlsx` export. The workbook mirrors the original spreadsheet:
  `Sales`, `Sales with names`, `Bidders`, `Lots`, and one numbered sheet per bidder.

## Documentation

- `USER_GUIDE.md` — day-to-day instructions for clerks.
- `TECHNICAL_MANUAL.md` — installation, port binding, file layout, configuration,
  backups, and troubleshooting.

## Running from source

From this directory:

```bash
../.venv/bin/python3 -m pip install -r requirements.txt
../.venv/bin/python3 manage.py migrate
../.venv/bin/python3 manage.py runserver 0.0.0.0:8000
```

Then open http://localhost:8000 on this machine, or
http://<this-machine-ip>:8000 from another device on the LAN.

Database: `db.sqlite3` in this directory. It is preserved across restarts. Back
it up before making changes. Only to intentionally start over, delete it and run:

```bash
../.venv/bin/python3 manage.py migrate
```

Dependencies are installed in the sibling `.venv` (Django, openpyxl and ReportLab).
When settings are first loaded, the app generates a private `.secret_key` file
in this directory; keep it out of source control and back it up with the
database if you want sessions to survive a reinstall. Set `DJANGO_SECRET_KEY`
to override it.

## Tests

Run `../.venv/bin/python3 manage.py test clerk` from this directory. Django
uses a separate test database; the live sale records are not changed.
