import os
import tempfile
import unittest
from pathlib import Path

import app as expense_app


class ExpenseTrackerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        expense_app.DATABASE = Path(self.temp_dir.name) / "test.db"
        expense_app.init_db()
        expense_app.app.config.update(TESTING=True, SECRET_KEY="test")
        self.client = expense_app.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def add_expense(self, **overrides):
        data = {"title": "Lunch", "amount": "12.50", "category": "Food",
                "spent_on": "2026-12-01", "notes": "Team lunch"}
        data.update(overrides)
        return self.client.post("/expenses", data=data, follow_redirects=True)

    def test_dashboard_renders_empty_state(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Your spending story starts here", response.data)

    def test_add_persists_and_summarizes_expense(self):
        response = self.add_expense()
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Lunch", response.data)
        api = self.client.get("/api/summary?month=2026-12")
        self.assertEqual(api.status_code, 200)
        self.assertEqual(api.json["total_cents"], 1250)
        self.assertEqual(api.json["expense_count"], 1)
        self.assertEqual(api.json["categories"][0]["name"], "Food")

    def test_rejects_invalid_amount_and_category(self):
        self.add_expense(amount="-5", category="Invalid")
        api = self.client.get("/api/summary?month=2026-12")
        self.assertEqual(api.json["total_cents"], 0)

    def test_delete_removes_expense(self):
        self.add_expense()
        with expense_app.app.app_context():
            row = expense_app.get_db().execute("SELECT id FROM expenses").fetchone()
            expense_id = row["id"]
        response = self.client.post(f"/expenses/{expense_id}/delete", follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Nothing to see", response.data)
        self.assertEqual(self.client.get("/api/summary?month=2026-12").json["total_cents"], 0)

    def test_rejects_invalid_api_month(self):
        self.assertEqual(self.client.get("/api/summary?month=December").status_code, 400)


if __name__ == "__main__":
    unittest.main()
