# 🏠 EmlakCRM

A cross-platform desktop CRM for real estate agents. It manages listings and customers in one place, automatically matches customers with suitable listings using a weighted scoring engine, and imports listings straight from the browser with a companion Chrome extension.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![CustomTkinter](https://img.shields.io/badge/CustomTkinter-1f6feb?style=flat-square)
![Flask](https://img.shields.io/badge/Flask-000000?style=flat-square&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Chrome Extension](https://img.shields.io/badge/Chrome%20Extension-MV3-4285F4?style=flat-square&logo=googlechrome&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-555?style=flat-square)

<!-- Screenshots: add images to a docs/ folder and reference them here, e.g.
![Matches screen](docs/matches.png)
-->

## 🤖 Also available as an AI agent skill

The matching engine is published on the **Agensi** marketplace as a standalone AI agent skill:
**[Real Estate Client Listing Matcher](https://www.agensi.io/skills/real-estate-client-listing-matcher)**.
It matches buyers and renters to listings, scores each listing from 40 to 100 and explains every score. It works with English or Turkish data.

[![Agensi](https://img.shields.io/badge/Agensi-Real%20Estate%20Client%20Listing%20Matcher-00b894?style=for-the-badge)](https://www.agensi.io/skills/real-estate-client-listing-matcher)

## ✨ Features

### 🧠 Smart matching engine
- Compares active customers with every listing on startup and with one click.
- Skips customers who are completed, passive or have already paid a deposit.
- Filters by transaction type (sale / rent), property type and district, with a **±10% budget tolerance**.
- Scores each match from **40% to 100%** and shows a short explanation:

| Criterion | Max points |
|---|---|
| Budget fit | 35 |
| District and neighborhood | 25 |
| Room count | 15 |
| Floor preference (±1 floor tolerance) | 10 |
| Building age range | 10 |
| Size and amenities | 5 |

### 👥 Customer management
- Multiple neighborhoods, room types (from `1+0` to duplex), floor options and building age ranges per customer.
- Tracks loan eligibility, title deed type, elevator and parking requirements.
- Lifecycle statuses: `Active`, `Called`, `Appointment`, `Shown`, `Deposit`, `Passive`.

### 🗺️ Configurable regions
- Cities, districts and neighborhoods are defined in `config.py`, so the app can be adapted to any area.

### 🏢 Listing pool
- Stores gross / net m², floor and total floors, building age, title deed, loan eligibility, elevator, parking and the original listing link.
- Double-click a listing to open it in the browser.

### 🧩 Chrome extension + local API
- A Manifest V3 extension reads listing details from the open page and sends them to the desktop app.
- The app runs a small Flask API on `127.0.0.1:8765` that is reachable only from the local machine.

### 📅 Appointments & 💬 WhatsApp
- Schedule property viewings with date, time and notes.
- Generates an editable WhatsApp message for each match (customer name, match score, location, details, price, link) and opens it with `wa.me`.
- Sends appointment reminders the same way.

## 🏗️ Architecture

```
┌──────────────────┐   POST /api/ilan-ekle   ┌──────────────────┐
│ Chrome extension │ ──────────────────────▶ │ Flask API        │
│ (popup.js)       │     127.0.0.1:8765      │ (api_server.py)  │
└──────────────────┘                         └────────┬─────────┘
                                                      │
┌──────────────────┐                         ┌────────▼─────────┐
│ Desktop UI       │ ◀─────────────────────▶ │ SQLite database  │
│ (app.py)         │                         │ (database.py)    │
└──────────────────┘                         └──────────────────┘
```

| File | Role |
|---|---|
| `app.py` | Desktop UI (CustomTkinter) and screen navigation |
| `ui_components.py` | Reusable widgets: fast data grid, multi-select picker, WhatsApp draft window |
| `config.py` | Regions and neighborhoods, option lists, WhatsApp message template |
| `database.py` | SQLite layer (WAL mode, indexes) and matching engine |
| `api_server.py` | Local Flask API used by the extension |
| `chrome_eklentisi/` | Chrome extension (Manifest V3) |
| `baslat.sh` | Linux launcher |
| `baslat_windows.vbs` | Windows launcher (no console window) |
| `guncelle_windows.bat` | Windows update script (`git pull` + dependencies) |

## 🚀 Installation

**Requirements:** Python 3.10+ and Git.

```bash
git clone https://github.com/berat-okur/EmlakCRM.git
cd EmlakCRM
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 app.py
```

After the first setup you can start the app with `./baslat.sh` on Linux or by double-clicking `baslat_windows.vbs` on Windows.

### Chrome extension
1. Open `chrome://extensions` and turn on **Developer mode**.
2. Click **Load unpacked** and select the `chrome_eklentisi` folder.
3. Keep the desktop app running while you use the extension.

## 🔒 Security & Privacy

- The API listens only on `127.0.0.1`, so other devices on the network cannot reach it.
- The API does not send CORS headers. Only the extension can call it, not arbitrary websites.
- The database contains customer names and phone numbers. It is excluded with `.gitignore` and never committed.
