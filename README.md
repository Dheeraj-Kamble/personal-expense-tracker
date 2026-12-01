# Personal Expense Tracker

A responsive expense management dashboard built with Flask, SQLite, and vanilla JavaScript. Add and categorize purchases, filter by month, review spending analytics, and remove entries. Data remains in a local SQLite database between runs.

## Features

- Record expenses with a description, amount, category, date, and optional note.
- Browse and delete expenses for a selected month.
- View monthly spend, transaction count, average transaction, and change from the previous month.
- Explore category breakdowns and daily spending in the dashboard charts.
- Read monthly totals from a small JSON endpoint at `/api/summary?month=YYYY-MM`.
- Store amounts as integer cents in SQLite to avoid floating point storage errors.
- Use a responsive, accessible interface on desktop and mobile.

## Requirements

- Python 3.10 or newer
- pip

## Run locally

```bash
python -m venv .venv
```

Activate the environment, then install the dependency and start Flask:

```bash
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux: source .venv/bin/activate

python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. The SQLite database (`expenses.db`) is created automatically on first launch. Set `EXPENSE_TRACKER_DB` to use a different database path. For deployment, set a strong `SECRET_KEY`; set `FLASK_DEBUG=1` only for local development.

## Verify

```bash
python -m unittest discover -s tests -v
```

## Project structure

```text
app.py                 Flask routes, validation, and SQLite access
templates/index.html   Dashboard and expense form
static/styles.css      Responsive visual design
static/app.js          Chart rendering and interface interactions
tests/test_app.py      Isolated database and route tests
```

## Resume entry

**Personal Expense Tracker | Flask, Python, SQLite, JavaScript, HTML/CSS**

- Built a responsive expense tracking web app with categorized transaction entry, monthly filtering, and persistent SQLite storage.
- Implemented monthly financial summaries, category and daily spending visualizations, and a JSON summary endpoint.
- Added input validation, parameterized database queries, indexed date lookups, and automated route tests.
