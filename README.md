# Jeremy OS

A native Windows desktop application (Python + CustomTkinter + SQLite) built to organize
Jeremy's entire life: engineering projects, tasks, finance, vehicles, property, knowledge
base, calendar, inbox, notes, documents, and reports — one connected system.

## Architecture

- **MVC + Repository Pattern**: `app/models` (SQLAlchemy ORM) → `app/repositories`
  (all DB access) → `app/services` (business logic) → `app/views` (CustomTkinter UI).
- **Automatic schema migrations**: `app/core/db/migrations.py` tracks a `schema_version`
  table and applies pending migrations on every launch, with a backup taken first.
- **Automatic backups**: `app/core/db/backup.py` takes a rolling backup every 12 hours
  and before every migration, pruning old backups automatically (keeps the last 30).
- **Single source of truth config**: `app/config.py` defines all filesystem paths and the
  dark theme design tokens used everywhere in the UI.

## Setup (Windows) — one click

1. Double-click **`Start_JeremyOS.bat`**.
2. First run: it creates a virtual environment, installs everything in
   `requirements.txt`, then launches the app. Every run after that just launches it.
3. To publish to GitHub: create an empty repo on github.com, then double-click
   **`Push_To_GitHub.bat`** and paste the repo URL when asked.

## Setup (macOS / Linux) — one command

```bash
./start_jeremy_os.sh
```

## Manual setup (any OS, if you prefer doing it by hand)

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
source .venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
python main.py
```

On first launch, Jeremy OS will automatically:
1. Create the `data/` folder structure (database, backups, vault, logs, exports).
2. Create the SQLite database and every table.
3. Apply baseline schema migrations (indexes).
4. Log a startup entry to the in-app Activity Log.

## Current sprint status

**Shipped this sprint (fully functional, real CRUD, wired to SQLite):**
- Dashboard (live KPIs: open tasks, due today, overdue, active projects; due-this-week list; recent activity feed)
- Projects (create/edit/delete, status, priority, progress %, category, due dates)
- Tasks (create/edit/delete/complete, domain + priority filters, search, overdue detection)
- Finance (accounts, calculated balances, net worth, income/expense tracking, monthly summary, transaction log)
- Vehicles (fleet management, maintenance history per vehicle, mileage tracking, cost logging)
- Property (portfolio value/equity/cash-flow KPIs, per-property expense tracking)
- Core infrastructure: DB engine, migration engine, backup manager, activity log, settings store

**Schema live, UI scheduled for next sprint:**
Engineering, Knowledge Base, Calendar, Inbox, Notes, AI Assistant, Document Vault,
Reports, Settings. Clicking these in the sidebar shows an honest status screen (not
fake data) describing what's ready at the data layer.

## Packaging to a Windows .exe

```bash
pip install pyinstaller
pyinstaller --noconfirm --windowed --name "JeremyOS" main.py
```

The resulting executable will be in `dist/JeremyOS/`.

## Project layout

```
app/
  config.py              # paths + theme tokens
  bootstrap.py            # startup sequence (logging, backup, migrations)
  core/db/                # engine, base model, migrations, backups
  models/                 # SQLAlchemy ORM models (one file per domain)
  repositories/            # data access layer (Repository Pattern)
  services/                # business logic layer
  views/                   # CustomTkinter screens
    components/            # reusable UI widgets (sidebar, cards, dialogs, badges)
  utils/                   # logging setup
main.py                    # entry point
requirements.txt
```
