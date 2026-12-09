import unittest

import economics

# Round test inputs chosen to make the arithmetic easy to check. They are not assumptions about any team.
INPUTS = {
    "hourly_cost_usd": 60.0,
    "triage_minutes_per_ticket": 2.0,
    "review_minutes_per_flagged_ticket": 1.0,
    "maintenance_hours_per_month": 10.0,
}


class ComputeTests(unittest.TestCase):
    def test_costs_and_break_even(self):
        r = economics.compute(INPUTS, coverage=0.5, model_cost_per_1000=1.0)
        self.assertAlmostEqual(r["manual_cost_per_1000"], 2000.0)  # 1000 tickets x 2 min x $1/min
        self.assertAlmostEqual(r["review_cost_per_1000"], 500.0)  # 500 flagged x 1 min x $1/min
        self.assertAlmostEqual(r["ai_cost_per_1000"], 501.0)
        self.assertAlmostEqual(r["fixed_monthly_cost"], 600.0)
        self.assertEqual(r["break_even_tickets_per_month"], 401)  # ceil(600 / 1.499)

    def test_no_break_even_when_no_saving(self):
        inputs = dict(INPUTS, triage_minutes_per_ticket=0.5)
        r = economics.compute(inputs, coverage=0.0, model_cost_per_1000=5.0)
        self.assertIsNone(r["break_even_tickets_per_month"])
        self.assertIn("never saves money", economics.to_markdown(inputs, 0.0, r, "scenario"))

    def test_rejects_bad_coverage(self):
        with self.assertRaises(ValueError):
            economics.compute(INPUTS, coverage=1.5, model_cost_per_1000=1.0)


if __name__ == "__main__":
    unittest.main()
