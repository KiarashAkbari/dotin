"""``scripts/cost_per_thousand.py``: the capacity table per 1,000 orders, prices left as symbols."""

from __future__ import annotations

import importlib.util
import json
import unittest

import helpers

SCRIPT = helpers.STAGE_ROOT / "scripts" / "cost_per_thousand.py"
EVIDENCE = helpers.STAGE_ROOT / "docs" / "evidence" / "cost-per-1000.json"
MODEL_RUN = helpers.STAGE_ROOT / "docs" / "evidence" / "model-run.json"


def load_script():
    spec = importlib.util.spec_from_file_location("cost_per_thousand", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class CostPerThousandTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = load_script()

    def test_a_row_is_scaled_and_the_parts_add_up(self) -> None:
        row = {"share": 0.1, "reviewed": 200, "caught": 50, "extra": 150}
        out = self.mod.per_thousand(row, orders=2000, negatives=220)
        self.assertAlmostEqual(out["contacts"], 100.0)
        self.assertAlmostEqual(out["caught"], 25.0)
        self.assertAlmostEqual(out["wasted_contacts"], 75.0)
        self.assertAlmostEqual(out["missed"], 85.0)
        self.assertAlmostEqual(out["caught"] + out["missed"], out["negatives"])
        self.assertAlmostEqual(out["contacts_per_catch"], 4.0)
        self.assertAlmostEqual(out["random_expected_caught"], 11.0)

    def test_impossible_inputs_are_refused(self) -> None:
        with self.assertRaises(ValueError):
            self.mod.per_thousand({"share": 0.1, "reviewed": 1, "caught": 5, "extra": 0}, 10, 4)
        with self.assertRaises(ValueError):
            self.mod.per_thousand({"share": 0.1, "reviewed": 1, "caught": 0, "extra": 1}, 0, 0)

    def test_no_catch_means_no_ratio(self) -> None:
        out = self.mod.per_thousand({"share": 0.1, "reviewed": 3, "caught": 0, "extra": 3}, 30, 2)
        self.assertIsNone(out["contacts_per_catch"])

    def test_the_script_names_no_price(self) -> None:
        text = self.mod.render(self.mod.restate(json.loads(MODEL_RUN.read_text(encoding="utf-8"))))
        self.assertIn("C_contact", text)
        self.assertIn("C_miss", text)
        self.assertNotRegex(text, r"(?i)\b(usd|brl|r\$|\$|toman|rial)\b")

    def test_an_interval_across_zero_is_said_out_loud(self) -> None:
        run = json.loads(MODEL_RUN.read_text(encoding="utf-8"))
        run["model_vs_rule_recall_delta_ci95"] = {"low": -0.01, "high": 0.02}
        self.assertIn("not established", self.mod.render(self.mod.restate(run)))
        run["model_vs_rule_recall_delta_ci95"] = {"low": 0.01, "high": 0.02}
        self.assertNotIn("not established", self.mod.render(self.mod.restate(run)))

    def test_the_committed_witness_is_what_the_script_makes_of_model_run(self) -> None:
        expected = self.mod.restate(json.loads(MODEL_RUN.read_text(encoding="utf-8")))
        committed = json.loads(EVIDENCE.read_text(encoding="utf-8"))
        self.assertEqual(committed, json.loads(json.dumps(expected)))


if __name__ == "__main__":
    unittest.main()
