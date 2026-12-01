"""Add fictional expenses for a local dashboard preview (only to an empty DB)."""

import sqlite3
from calendar import monthrange
from datetime import date, timedelta

from app import DATABASE, init_db


def previous_month_day(day: date) -> date:
    first_of_month = day.replace(day=1)
    last_month = first_of_month - timedelta(days=1)
    return last_month.replace(day=min(day.day, monthrange(last_month.year, last_month.month)[1]))


def seed_demo_data() -> int:
    init_db()
    today = date.today()
    prior = previous_month_day(today)
    samples = [
        ("Coffee & breakfast", 48500, "Food", today.replace(day=max(1, today.day - 1)).isoformat(), "Morning coffee and breakfast"),
        ("Weekly groceries", 126900, "Food", today.replace(day=max(1, today.day - 3)).isoformat(), "Fresh produce and pantry staples"),
        ("Metro card", 32000, "Travel", today.replace(day=max(1, today.day - 5)).isoformat(), "Commute top-up"),
        ("Notebook and pens", 67500, "Shopping", today.replace(day=max(1, today.day - 7)).isoformat(), "Supplies for the week"),
        ("Electricity bill", 184500, "Bills", today.replace(day=max(1, today.day - 9)).isoformat(), "Monthly utility bill"),
        ("Lunch with friends", 89000, "Food", today.replace(day=max(1, today.day - 11)).isoformat(), "Weekend lunch"),
        ("Pharmacy", 43500, "Health", today.replace(day=max(1, today.day - 13)).isoformat(), "Everyday essentials"),
        ("Movie night", 72000, "Entertainment", today.replace(day=max(1, today.day - 15)).isoformat(), "Two cinema tickets"),
        ("Fuel", 95000, "Travel", prior.replace(day=max(1, prior.day - 4)).isoformat(), "Monthly commute"),
        ("Dinner", 156000, "Food", prior.replace(day=max(1, prior.day - 8)).isoformat(), "Dinner with friends"),
        ("Home supplies", 112500, "Shopping", prior.replace(day=max(1, prior.day - 12)).isoformat(), "Household essentials"),
    ]
    with sqlite3.connect(DATABASE) as db:
        if db.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]:
            return 0
        db.executemany(
            "INSERT INTO expenses (title, amount_cents, category, spent_on, notes) VALUES (?, ?, ?, ?, ?)",
            samples,
        )
    return len(samples)


if __name__ == "__main__":
    count = seed_demo_data()
    print(f"Added {count} fictional demo expenses." if count else "Database is not empty; no demo data added.")
