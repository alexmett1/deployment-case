import sqlite3
import unittest

import make_test_set
import run_baseline
from common import ROOT, load_assumptions
from load_data import SCHEMA

ROWS = [
    (1, "s", "b", "a", "Incident", "Technical Support", "high", "en", "", ""),
    (2, "s", "bb", "a", "Request", "Technical Support", "low", "en", "", ""),
    (3, "s", "bbb", "a", "Request", "Billing and Payments", "medium", "de", "", ""),
]


class SqlTests(unittest.TestCase):
    def setUp(self):
        self.con = sqlite3.connect(":memory:")
        self.con.executescript(SCHEMA)
        self.con.executemany("INSERT INTO tickets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", ROWS)

    def test_every_query_runs(self):
        for path in sorted((ROOT / "sql").glob("*.sql")):
            with self.subTest(query=path.name):
                headers, rows = run_baseline.run_query(self.con, path.read_text(encoding="utf-8"))
                self.assertTrue(headers)
                self.assertTrue(rows)

    def test_volume_by_queue(self):
        sql = (ROOT / "sql" / "01_volume_by_queue.sql").read_text(encoding="utf-8")
        _, rows = run_baseline.run_query(self.con, sql)
        self.assertEqual(rows[0], ("Technical Support", 2, 66.7))

    def test_markdown_table(self):
        md = run_baseline.to_markdown(["a", "b"], [("x", 1200)])
        self.assertIn("| x | 1,200 |", md)


class SampleTests(unittest.TestCase):
    def test_draw_is_repeatable(self):
        ids = list(range(1, 1000))
        self.assertEqual(make_test_set.draw(ids, 10), make_test_set.draw(list(reversed(ids)), 10))
        self.assertEqual(len(set(make_test_set.draw(ids, 10))), 10)


class AssumptionTests(unittest.TestCase):
    def test_assumptions_file_parses(self):
        a = load_assumptions()
        self.assertIn("hourly_cost_usd", a)
        self.assertIn("target_auto_route_accuracy", a)


if __name__ == "__main__":
    unittest.main()
