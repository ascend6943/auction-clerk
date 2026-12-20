# Auction Clerk — User Guide

Auction Clerk is a small web app for recording a small family sale on a local
network. It is intended for modest family auctions on a trusted LAN, not for
commercial auction houses or public internet use. It keeps each sale event
separate, with its own bidders, pre-loaded lots, sales ledger, checkout sheets,
and exports.

There is **no login screen** and no sample data. Use it only on a trusted LAN.
Data is saved in the app's database as you work; stopping the server does not
delete it.

## Quick start for the desktop edition

1. On **one computer**, download the installer for your system from the
   [GitHub releases page](https://github.com/ascend6943/auction-clerk/releases/latest).
   You can bring the file on a USB drive. No internet connection or Python
   installation is needed to run it.
2. **Windows 10/11 (64-bit):** double-click **AuctionClerk-Setup-x64.exe** and
   follow the prompts, or run **AuctionClerk.exe** directly without installing.
   **Ubuntu/Debian (64-bit Intel/AMD):** open **AuctionClerk-Server-amd64.deb**
   with your software installer. For other compatible Linux desktops, open the
   AppImage's Properties, allow it to run as a program, then double-click it.
3. Launch **Auction Clerk Server**. Wait for **Server running**, then click
   **Open Auction Clerk**. The first run creates an empty database. Keep the
   server window open until everyone is finished. Closing it stops service.
4. On other computers, phones or tablets, connect to the same trusted network.
   Type the **Other devices** address into a browser's address bar, including
   `http://` and the port. If more than one address appears, use the address
   for the network you share. Allow firewall access on private networks only.
   No installation is needed on those devices.
5. For this computer only, click **Stop server**, uncheck **Share on trusted
   network**, and click **Start server**. You can change the port while stopped.
   If the port is busy, stop the older server or use a different port such as 8001.

Click **Help** on any page to open these guides offline in a new tab.

## Open or move your auction records

- **Use existing records:** Stop the old server. In Auction Clerk Server, click
  **Stop server → Open database** and choose the existing `db.sqlite3` or a saved
  `.sqlite3` copy. The launcher starts the server with that file and remembers it.
  It edits that file in place. Confirm the correct events appear before clerking.
- **Transfer or back up:** Finish entering sales, then click **Save a copy**.
  Choose a new filename on a USB drive or in a backup folder. This saves **all**
  events, lots, bidders, and sales together. It does not switch the active file.
  Stop the old server before moving to the new machine. Copy the saved file to a
  writable local folder there (such as Documents), then use **Open database**.
  Keep the original until you verify the totals. Copies do not synchronize.
- **New database** creates a separate empty file. To add just one event, use
  **New sale event** instead. CSV, XLSX and PDF exports are not database backups.

## Opening the app

On the computer running the app:

```text
http://localhost:8000
```

From another device on the same LAN:

```text
http://<computer-ip>:8000
```

If you do not know the computer's LAN address, ask the person who started the
server. On Linux, `hostname -I` shows it. The address is assigned by DHCP and
can change.

## The main screens

After you open an event, the row of pills across the top gives you:

| Pill | Purpose |
| --- | --- |
| **Workspace** | Record sales, add bidders, and check totals. |
| **Sales history** | Review sales newest first and correct records. |
| **Bidders** | Review bidder details, lot counts, and totals. |
| **Pre-load lots** | Enter item descriptions and lot numbers before the sale. |
| **Checkout sheets** | Find or print buyer checkout sheets. |

Use **Sale events** at the top right to edit or delete an event, download
spreadsheets, or open a printable PDF report.

## 1. Create or open a sale event

From the **Sale events** list:

- Click **+ New sale event** to create one.
- Enter a title, sale date, optional location, and optional notes.
- Click **Save sale**.

Each event is independent. Bidder numbers, lot numbers, and totals start fresh
for each event.

From the same list you can **Edit** an event or **Delete** it. Deleting an event
asks for confirmation and removes that event's recorded sales, bidders, and
pre-loaded lots. Other events are unaffected.

## 2. Before the sale: pre-load lots

Use **Pre-load lots → Add an item** to enter items ahead of time.

| Field | What to enter |
| --- | --- |
| **Lot #** | Optional. Leave blank to assign the next available number. |
| **Description** | The item description. |
| **Quantity** | Defaults to 1. Must be at least 1. |
| **Notes** | Optional. |

The **Pre-loaded items** table shows each item as **Available** or **Sold**.

- An item becomes **Sold** when a sale with that lot number is recorded.
- You can **Edit** a pre-loaded lot. Once it is sold, its number is locked so the
  sale record stays linked, but the description, quantity, and notes can change.
- You can **Delete** an unsold lot. A sold lot cannot be deleted until its sale
  is changed or deleted.

Pre-loading is optional. You can still type an item description directly while
recording a sale.

## 3. Add bidders

On the **Workspace**, use **Add a bidder**.

| Field | What to enter |
| --- | --- |
| **Bidder #** | Optional. Leave blank to assign the next number. |
| **Name** | Optional; can be filled in later. |
| **Phone** | Optional. |
| **Notes** | Optional. |

Bidder numbers start at **1** for each event. Reusing a number already registered
for that event is rejected. Names can be left blank if you only know the bidder
number at the time.

The **Bidders** table shows each bidder's number, name, phone, number of lots, and
total. Use **Edit** to fill in missing details later. **Delete** is available only
when that bidder has no recorded sales; reassign or delete the sales first.

## 4. Record a sale

On the **Workspace**, use **Record a sale**.

Tab moves from **Lot # → Description → Amount → Bidder → Record sale → Lot #**.
Click Quantity or sale Notes to change them. To register a buyer, click **Bidder #**
in **Add a bidder**. Tab moves through Name, Phone, Notes and Add bidder, then
returns to Lot #. Press Enter on either button to save; Tab alone does not save.

| Field | What to enter |
| --- | --- |
| **Lot #** | Type a pre-loaded lot number, or leave blank. |
| **Description** | Filled from the pre-loaded lot, or type it yourself. |
| **Amount** | Unit price for this sale. |
| **Quantity** | Starts at 1 or the pre-loaded quantity. Tab skips it; click to change it. |
| **Bidder** | Type a bidder number or name, or leave blank. |
| **Notes** | Optional. |

### Using a pre-loaded lot

Type the lot number in **Lot #**. The browser suggests pre-loaded numbers, and
the description and quantity fill in automatically. Enter the **amount** and
**buyer** at the time of the sale.

Leave **Lot #** blank and type a description for a new item. Its number will be
one higher than the largest recorded or pre-loaded number for the event.
For example, if lots 1–10 are reserved, your first manual item is lot 11.

### Choosing the buyer

The **Bidder** field accepts:

- `7` or `#7`
- A full name, such as `Ann Smith`
- Part of a name, such as `ann`
- The full suggestion text, such as `#7 - Ann Smith`

Check the highlighted suggestion and press **Tab** to accept it and move to Notes.
Use the arrow keys to change the selection or **Esc** to dismiss the suggestions.
If names are similar, check the bidder number before accepting.
Leaving the field blank records the lot as **Unassigned**; you can edit it later.

### Totals and corrections

- The ledger's **Total** is `Amount × Qty`.
- A lot number already used in this sale is rejected. Edit or delete the existing
  sale before reusing the number.
- Click **Record sale** to save immediately. There is no separate Save button on
  this form.
- Use **Edit** or **Delete** in **Sales history** to correct a sale.

## 5. Checkout sheets

Open **Checkout sheets** from the event navigation.

### One buyer

In **Find one buyer**, type a bidder number or name. Press **Tab** to accept
the highlighted suggestion, then **Enter** to open the sheet. Select
**Back to checkout sheets** to look up the next buyer.

### All buyers

Click **Print all** to print one sheet per bidder who has recorded lots. Bidders
with no sales are not printed.

A checkout sheet shows:

- Event title and sale date
- Bidder number, name, and phone
- Each lot, description, quantity, unit price, and line total
- **Total due**
- Bidder notes, if any

The print button uses your browser's print dialog. Navigation and buttons are
hidden when printing. Payment method is intentionally not shown or recorded here;
it is decided separately at the time the sheet is used.

## 6. Exports

Open **Sale events** and choose **Export CSV**, **Export XLSX**, or **PDF report**
beside the event. The PDF opens in a new tab for printing or saving. It includes
all recorded lots and buyers, bidder totals, and any unsold pre-loaded lots.
Unassigned sales count toward total sales but not toward any bidder's total.

Downloaded filenames are based on the event title and sale date, with unsafe
characters replaced by underscores.

### CSV columns

```text
Lot, Description, Amount, Bidder #, Bidder Name, Quantity, Total, Notes
```

### XLSX sheets

| Sheet | Contents |
| --- | --- |
| `Sales` | Recorded sales with bidder numbers. |
| `Sales with names` | Recorded sales with bidder names. |
| `Bidders` | Bidder numbers, contact details, notes, and totals. |
| `Lots` | Pre-loaded lots and their Sold/Available status. |
| `<number>` | One invoice-style sheet per bidder. |

Text that looks like a spreadsheet formula is exported as literal text so it is
not evaluated when the file is opened.

## 7. Typical workflow

### Before the sale

1. Create the sale event.
2. Pre-load the item list and lot numbers.
3. Register bidders as they receive numbers. Names and phone numbers can be added
   later.

### During the sale

1. Type the lot number in **Record a sale**.
2. Confirm the description and quantity.
3. Enter the winning amount and bidder.
4. Click **Record sale**.

### After the sale

1. Fill in any missing bidder names or phone numbers.
2. Open **Checkout sheets** and print one sheet per buyer.
3. Download CSV or XLSX records for your files.
4. Make a backup of the database if you want to keep a restore point.

## 8. Important rules and gotchas

- Everything is **per event**. A bidder number from one event does not exist in
  another event.
- Deletes ask for confirmation and cannot be undone from the app. Keep database
  backups if the data matters.
- You cannot delete a bidder or pre-loaded lot that still has recorded sales.
  Change or delete the sale first.
- Deleting a sale makes its pre-loaded lot **Available** again.
- Closing the browser, stopping the server, or restarting the computer does not
  delete data. Only deleting or replacing the database file does.
- This app has no user accounts. Do not expose it to the public internet.

## 9. Common user issues

| Symptom | What to do |
| --- | --- |
| The page will not open from another device | Confirm the server is running, use the right LAN address, and check the firewall/port. |
| "No bidder found" | Register the bidder for this event, or check the number/name spelling. |
| "Several bidders match" | Use the bidder number, such as `#7`. |
| "Lot # is already used" | Edit or delete the existing sale with that lot number. |
| Lot details did not fill in | Make sure the lot is pre-loaded for this event and the number matches exactly. You can still type the description and quantity manually. |
| A bidder cannot be deleted | Reassign or delete that bidder's recorded sales first. |
| A checkout sheet is missing | Only bidders with recorded sales are shown. |
| Dates look one day off | The app stores dates in UTC; check the computer/region and the configuration if this happens near midnight. |
