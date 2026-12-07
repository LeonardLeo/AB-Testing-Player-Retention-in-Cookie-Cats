import unittest
from pathlib import Path
from retention import analyse, load_players
from experiment_report import payload, render
from scipy.stats import binomtest

class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.players = load_players(Path(__file__).with_name("cookie_cats.csv"))
        cls.metrics = analyse(cls.players)
        cls.data = payload(cls.metrics, cls.players)
    def test_allocation_scenarios(self):
        values = self.data["allocation_sensitivity"]
        self.assertEqual(len(values), 21)
        for v in values:
            self.assertAlmostEqual(v["p"], binomtest(45489, 90189, v["share"]).pvalue)
    def test_aggregate_only(self):
        self.assertNotIn("userid", render(self.data))
        self.assertNotIn("__PAYLOAD__", render(self.data))
        self.assertEqual(self.data["players"], 90189)
    def test_escape(self):
        self.assertIn(r"\u003c/script>", render({"test": "</script>"}))

    def test_rounds_distribution(self):
        for group, rows in self.data["rounds"].items():
            self.assertEqual(rows[0]["share"], 1)
            self.assertTrue(all(a["share"] >= b["share"] for a, b in zip(rows, rows[1:])))
            n = self.metrics["allocation"][group]
            self.assertAlmostEqual(rows[1]["share"], 1 - self.metrics["engagement"][group]["zero_rounds"] / n)
