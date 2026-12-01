"""Personal Expense Tracker: a small Flask and SQLite budgeting application."""

from __future__ import annotations

import os
import sqlite3
from datetime import date, datetime
from pathlib import Path

from flask import Flask, abort, flash, g, jsonify, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
DATABASE = Path(os.environ.get("EXPENSE_TRACKER_DB", BASE_DIR / "expenses.db"))
CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Health", "Entertainment", "Other"]

app = Flask(__name__)
app.config.update(SECRET_KEY=os.environ.get("SECRET_KEY", "local-development-key-change-me"))


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_error: BaseException | None = None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DATABASE)
    try:
        db.execute("""CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL CHECK(length(title) BETWEEN 1 AND 100),
            amount_cents INTEGER NOT NULL CHECK(amount_cents > 0),
            category TEXT NOT NULL,
            spent_on TEXT NOT NULL,
            notes TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        db.execute("CREATE INDEX IF NOT EXISTS idx_expenses_spent_on ON expenses(spent_on)")
        db.commit()
    finally:
        db.close()


init_db()


@app.template_filter("datetimeformat")
def datetimeformat(value: str) -> str:
    return datetime.strptime(value, "%Y-%m-%d").strftime("%b %d, %Y")


def current_month() -> str:
    return date.today().strftime("%Y-%m")


@app.get("/")
def dashboard():
    month = request.args.get("month", current_month())
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        month = current_month()
    db = get_db()
    expenses = db.execute(
        "SELECT * FROM expenses WHERE substr(spent_on, 1, 7) = ? ORDER BY spent_on DESC, id DESC", (month,)
    ).fetchall()
    total = sum(row["amount_cents"] for row in expenses)
    count = len(expenses)
    average = round(total / count) if count else 0
    category_rows = db.execute(
        "SELECT category, SUM(amount_cents) AS total FROM expenses "
        "WHERE substr(spent_on, 1, 7) = ? GROUP BY category ORDER BY total DESC", (month,)
    ).fetchall()
    categories = [{"name": row["category"], "total": row["total"],
                   "share": round(row["total"] * 100 / total) if total else 0}
                  for row in category_rows]
    day_rows = [dict(row) for row in db.execute(
        "SELECT substr(spent_on, 9, 2) AS day, SUM(amount_cents) AS total FROM expenses "
        "WHERE substr(spent_on, 1, 7) = ? GROUP BY day ORDER BY day", (month,)
    ).fetchall()]
    month_date = datetime.strptime(month, "%Y-%m")
    previous_month = (month_date.replace(day=1) - __import__("datetime").timedelta(days=1)).strftime("%Y-%m")
    previous_total = db.execute(
        "SELECT COALESCE(SUM(amount_cents), 0) FROM expenses WHERE substr(spent_on, 1, 7) = ?",
        (previous_month,),
    ).fetchone()[0]
    delta = round((total - previous_total) * 100 / previous_total) if previous_total else None
    return render_template("index.html", expenses=expenses, month=month, total=total, count=count,
                           average=average, categories=categories, day_rows=day_rows,
                           delta=delta, category_names=CATEGORIES, today=date.today().isoformat())


@app.post("/expenses")
def add_expense():
    title = request.form.get("title", "").strip()
    amount = request.form.get("amount", "").strip()
    category = request.form.get("category", "")
    spent_on = request.form.get("spent_on", "")
    notes = request.form.get("notes", "").strip()[:300]
    try:
        amount_cents = round(float(amount) * 100)
        parsed_date = datetime.strptime(spent_on, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        flash("Enter a valid amount and date.", "error")
        return redirect(url_for("dashboard"))
    if not title or len(title) > 100 or amount_cents <= 0 or category not in CATEGORIES:
        flash("Check the description, amount, and category, then try again.", "error")
        return redirect(url_for("dashboard"))
    get_db().execute(
        "INSERT INTO expenses (title, amount_cents, category, spent_on, notes) VALUES (?, ?, ?, ?, ?)",
        (title, amount_cents, category, parsed_date.isoformat(), notes),
    )
    get_db().commit()
    flash("Expense added successfully.", "success")
    return redirect(url_for("dashboard", month=parsed_date.strftime("%Y-%m")))


@app.post("/expenses/<int:expense_id>/delete")
def delete_expense(expense_id: int):
    cursor = get_db().execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    get_db().commit()
    if cursor.rowcount == 0:
        abort(404)
    flash("Expense deleted.", "success")
    return redirect(request.referrer or url_for("dashboard"))


@app.get("/api/summary")
def summary_api():
    month = request.args.get("month", current_month())
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        return jsonify(error="month must use YYYY-MM format"), 400
    db = get_db()
    total, count = db.execute(
        "SELECT COALESCE(SUM(amount_cents), 0), COUNT(*) FROM expenses WHERE substr(spent_on, 1, 7) = ?",
        (month,),
    ).fetchone()
    by_category = db.execute(
        "SELECT category, SUM(amount_cents) AS total FROM expenses WHERE substr(spent_on, 1, 7) = ? "
        "GROUP BY category ORDER BY total DESC", (month,),
    ).fetchall()
    return jsonify(month=month, total_cents=total, expense_count=count,
                   categories=[{"name": row["category"], "total_cents": row["total"]} for row in by_category])


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
