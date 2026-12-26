import json
import unittest
from contextlib import chdir, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from main import ExpenseTracker


class FilterTests(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        self.enterContext(chdir(folder))
        self.output = self.enterContext(redirect_stdout(StringIO()))
        self.tracker = ExpenseTracker()

    def test_existing_categories_and_combined_filters(self):
        self.tracker.data = [
            dict(id=1, description="Lunch", category="FoOd", date="2026-03-17", expense=9.5),
            dict(id=2, description="Cake", category="food", date="2026-04-01", expense=2),
            dict(id=3, description="Bus", category="travel", date="2026-03-01", expense=5),
        ]
        self.tracker.display_expenses(month=3, category="Food")
        self.assertIn("Lunch", self.output.getvalue())
        self.assertNotIn("Cake", self.output.getvalue())
        self.assertNotIn("Bus", self.output.getvalue())
        self.assertEqual(self.tracker.summary_expense(3, "FOOD"), 9.5)
        self.assertEqual(self.tracker.summary_expense(category="FOOD"), 11.5)
        self.assertEqual(self.tracker.summary_expense(month=3), 14.5)
        self.assertEqual(self.tracker.summary_expense(), 16.5)

    def test_update_survives_reload(self):
        self.tracker.add_expense("Bus", 2, "Travel")
        self.tracker.update_expense(1, category="Work")
        self.assertEqual(json.loads(Path("data.json").read_text())[0]["category"], "work")
        self.assertEqual(ExpenseTracker().summary_expense(category="WORK"), 2)

    def test_empty_and_invalid_filters(self):
        self.tracker.display_expenses(category="Travel")
        self.assertIn("No matching expenses", self.output.getvalue())
        self.assertEqual(self.tracker.summary_expense(), 0)
        self.assertIsNone(self.tracker.summary_expense(month=13))
