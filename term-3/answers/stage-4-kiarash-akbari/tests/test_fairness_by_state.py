"""``scripts/fairness_by_state.py``: one global quota, then counted per state."""

from __future__ import annotations

import importlib.util
import json
import unittest

import helpers
from capstone.capacity import capacity_table

SCRIPT = helpers.STAGE_ROOT / "scripts" / "fairness_by_state.py"
EVIDENCE = helpers.STAGE_ROOT / "docs" / "evidence" / "fairness-by-state.json"
MODEL_RUN = helpers.STAGE_ROOT / "docs" / "evidence" / "model-run.json"


def load_script():
    spec = importlib.util.spec_from_file_location("fairness_by_state", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def rows_two_states():
    # 20 labelled orders: SP holds the low scores, RJ the high ones; one unlabelled order on top.
    rows = []
    for index in range(10):
        rows.append((f"sp{index:02d}", "SP", index % 2 == 0, 0.1 + index / 100))
        rows.append((f"rj{index:02d}", "RJ", index % 2 == 0, 0.8 + index / 100))
    rows.append(("zz-unlabelled", "SP", None, 0.99))
    return rows


class FairnessByStateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = load_script()

    def test_the_quota_is_global_not_per_state(self) -> None:
        result = self.mod.breakdown(rows_two_states(), 0.2, min_negatives=1)
        by_state = {row["state"]: row for row in result["states"]}
        self.assertEqual(result["overall"]["flagged"], 4)
        self.assertEqual(by_state["RJ"]["flagged"], 4)
        self.assertEqual(by_state["SP"]["flagged"], 0)
        self.assertEqual(by_state["SP"]["flag_rate"], 0.0)

    def test_unlabelled_rows_take_no_slot(self) -> None:
        result = self.mod.breakdown(rows_two_states(), 0.2, min_negatives=1)
        self.assertEqual(result["overall"]["labelled"], 20)
        flagged = self.mod.select_flags(rows_two_states(), 0.2)
        self.assertNotIn("zz-unlabelled", [row["order_id"] for row in flagged])

    def test_overall_matches_the_capacity_table_the_report_uses(self) -> None:
        rows = rows_two_states()
        labelled = sorted((r for r in rows if r[2] is not None), key=lambda r: r[0])
        expected = capacity_table([bool(r[2]) for r in labelled], [r[3] for r in labelled], [0.2])[0]
        overall = self.mod.breakdown(rows, 0.2, min_negatives=1)["overall"]
        self.assertEqual(overall["caught"], expected["caught"])
        self.assertEqual(overall["flagged"], expected["reviewed"])
        self.assertEqual(overall["recall"], expected["caught_share"])

    def test_ties_break_by_order_id_whatever_the_input_order(self) -> None:
        rows = [("b", "SP", True, 0.5), ("a", "RJ", False, 0.5), ("c", "SP", False, 0.1)]
        forward = self.mod.select_flags(rows, 0.3)
        backward = self.mod.select_flags(list(reversed(rows)), 0.3)
        self.assertEqual(forward, backward)
        self.assertEqual([r["order_id"] for r in forward if r["flagged"]], ["a"])

    def test_a_state_without_negatives_has_no_recall(self) -> None:
        rows = [("a", "SP", True, 0.9), ("b", "AC", False, 0.8), ("c", "SP", False, 0.1)]
        result = self.mod.breakdown(rows, 0.5, min_negatives=1)
        ac = next(row for row in result["states"] if row["state"] == "AC")
        self.assertIsNone(ac["recall"])
        self.assertIsNone(ac["recall_ci95"])
        self.assertFalse(ac["interpretable"])

    def test_thin_states_are_marked_not_interpretable(self) -> None:
        result = self.mod.breakdown(rows_two_states(), 0.2, min_negatives=6)
        self.assertTrue(all(not row["interpretable"] for row in result["states"]))
        text = self.mod.render(result)
        self.assertIn("not interpretable (too few negatives)", text)
        self.assertIn("interpretable states: 0 of 2", text)

    def test_min_negatives_below_one_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            self.mod.breakdown(rows_two_states(), 0.2, min_negatives=0)

    def test_wilson_interval_is_known_values_and_bounded(self) -> None:
        low, high = self.mod.wilson(5, 10)
        self.assertAlmostEqual(low, 0.2366, places=3)
        self.assertAlmostEqual(high, 0.7634, places=3)
        self.assertEqual(self.mod.wilson(0, 4)[0], 0.0)
        self.assertEqual(self.mod.wilson(4, 4)[1], 1.0)
        self.assertIsNone(self.mod.wilson(0, 0))
        with self.assertRaises(ValueError):
            self.mod.wilson(5, 4)

    def test_states_are_listed_largest_first(self) -> None:
        rows = rows_two_states() + [("rj99", "RJ", False, 0.0)]
        result = self.mod.breakdown(rows, 0.2, min_negatives=1)
        self.assertEqual([row["state"] for row in result["states"]], ["RJ", "SP"])

    def test_the_committed_witness_reproduces_the_reported_operating_point(self) -> None:
        witness = json.loads(EVIDENCE.read_text(encoding="utf-8"))
        reported = json.loads(MODEL_RUN.read_text(encoding="utf-8"))
        point = reported["evaluation"][reported["chosen_model"]]["operating_point"]
        self.assertEqual(witness["model"], reported["chosen_model"])
        self.assertEqual(witness["overall"]["caught"], point["tp"])
        self.assertEqual(witness["overall"]["flagged"], point["reviewed"])
        self.assertEqual(witness["overall"]["recall"], point["recall"])
        self.assertEqual(sum(s["negatives"] for s in witness["states"]), point["tp"] + point["fn"])
        self.assertEqual(sum(s["flagged"] for s in witness["states"]), point["reviewed"])


if __name__ == "__main__":
    unittest.main()
