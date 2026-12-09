import unittest

import evaluate


class MetricTests(unittest.TestCase):
    def test_accuracy(self):
        self.assertEqual(evaluate.accuracy([("a", "a"), ("a", "b")]), 0.5)
        self.assertIsNone(evaluate.accuracy([]))

    def test_confusion_counts_missing_as_none(self):
        m = evaluate.confusion([("x", "x"), ("x", "y"), ("y", None)], ["x", "y"])
        self.assertEqual(m["x"], {"x": 1, "y": 1, "none": 0})
        self.assertEqual(m["y"], {"x": 0, "y": 0, "none": 1})

    def test_wilson_interval_contains_estimate(self):
        lo, hi = evaluate.wilson_interval(45, 50)
        self.assertLess(lo, 0.9)
        self.assertGreater(hi, 0.9)
        self.assertIsNone(evaluate.wilson_interval(0, 0))


class ThresholdTests(unittest.TestCase):
    ITEMS = [(0.99, True), (0.95, True), (0.9, True), (0.8, False), (0.6, True)]

    def test_sweep_coverage_and_accuracy(self):
        sweep = {r["threshold"]: r for r in evaluate.threshold_sweep(self.ITEMS, [0.5, 0.85, 1.0])}
        self.assertEqual(sweep[0.5]["coverage"], 1.0)
        self.assertEqual(sweep[0.5]["auto_accuracy"], 0.8)
        self.assertEqual(sweep[0.85]["auto_count"], 3)
        self.assertEqual(sweep[0.85]["auto_accuracy"], 1.0)
        self.assertIsNone(sweep[1.0]["auto_accuracy"])

    def test_pick_lowest_threshold_meeting_target(self):
        sweep = evaluate.threshold_sweep(self.ITEMS, [0.5, 0.85, 0.95])
        self.assertEqual(evaluate.pick_threshold(sweep, 0.95)["threshold"], 0.85)
        self.assertEqual(evaluate.pick_threshold(sweep, 0.8)["threshold"], 0.5)

    def test_pick_none_when_target_unreachable(self):
        sweep = evaluate.threshold_sweep([(0.9, False)], [0.5])
        self.assertIsNone(evaluate.pick_threshold(sweep, 0.95))


class CostTests(unittest.TestCase):
    def test_cost_per_1000(self):
        preds = [{"input_tokens": 500, "output_tokens": 2}, {"input_tokens": 300, "output_tokens": 2}]
        r = evaluate.cost_per_1000(preds, price_in=1.0, price_out=4.0)
        self.assertEqual(r["mean_input_tokens"], 400)
        self.assertAlmostEqual(r["cost_per_1000_usd"], 1000 * (400 * 1.0 + 2 * 4.0) / 1e6)

    def test_cost_without_prices(self):
        r = evaluate.cost_per_1000([{"input_tokens": 1, "output_tokens": 1}], None, None)
        self.assertIsNone(r["cost_per_1000_usd"])


class EvaluateTests(unittest.TestCase):
    def test_end_to_end_on_tiny_fixture(self):
        labels = {1: ("Technical Support", "high"), 2: ("Billing and Payments", "low")}
        preds = {
            1: {"category": "Technical Support", "urgency": "high", "confidence": 0.97, "latency_ms": 300},
            2: {"category": "Billing and Payments", "urgency": "medium", "confidence": 0.6, "latency_ms": 500},
        }
        r = evaluate.evaluate(labels, preds, {"target_auto_route_accuracy": 0.95})
        self.assertEqual(r["category_accuracy"], 1.0)
        self.assertEqual(r["urgency_accuracy"], 0.5)
        self.assertEqual(r["both_accuracy"], 0.5)
        self.assertEqual(r["chosen"]["threshold"], 0.7)
        self.assertEqual(r["chosen"]["coverage"], 0.5)
        self.assertIn("Category accuracy: 100.0%", evaluate.to_markdown(r, "human"))


if __name__ == "__main__":
    unittest.main()
