import copy
import json
import unittest
from pathlib import Path

from validation.corporate_actions import coverage_summary, fundamental_as_of, replay

FIXTURE = json.loads((Path(__file__).parents[1] / "fixtures" / "corporate-actions-001" / "cases.json").read_text())


class CorporateActionTests(unittest.TestCase):
    def case(self, index):
        return copy.deepcopy(FIXTURE["cases"][index])

    def test_cash_acquisition(self):
        case = self.case(0)
        self.assertEqual(replay(case), case["expected"])

    def test_stock_acquisition(self):
        case = self.case(1)
        self.assertEqual(replay(case), case["expected"])

    def test_bankruptcy(self):
        case = self.case(2)
        self.assertEqual(replay(case), case["expected"])

    def test_ticker_reuse(self):
        case = self.case(3)
        self.assertEqual(replay(case), case["expected"])

    def test_nonzero_bankruptcy_recovery(self):
        case = self.case(2)
        case["events"][1]["cash_per_share_cents"] = 125
        self.assertEqual(replay(case)[-1], {"cash_cents": 1250, "positions": {}, "equity_cents": 1250})

    def test_unknown_bankruptcy_recovery_is_not_assumed_zero(self):
        case = self.case(2)
        del case["events"][1]["cash_per_share_cents"]
        with self.assertRaises(ValueError):
            replay(case)

    def test_duplicate_exit_fails_closed(self):
        case = self.case(0)
        case["events"].append(case["events"][1])
        with self.assertRaises(ValueError):
            replay(case)

    def test_retired_mark_fails_closed(self):
        case = self.case(3)
        case["events"].append({"id": "M3", "type": "mark", "security_id": "SYN-OLD", "price_cents": 5000})
        with self.assertRaises(ValueError):
            replay(case)

    def test_no_ticker_as_security_id(self):
        case = self.case(3)
        case["initial"]["positions"] = {"REUSE": 10}
        with self.assertRaises(ValueError):
            replay(case)

    def test_fractional_conversion_requires_terms(self):
        case = self.case(1)
        case["events"][-1]["ratio_denominator"] = 3
        with self.assertRaises(ValueError):
            replay(case)

    def test_no_implicit_replacement_price(self):
        case = self.case(1)
        del case["events"][1]
        with self.assertRaises(ValueError):
            replay(case)

    def test_preexisting_successor_holding_is_preserved(self):
        case = self.case(1)
        case["initial"]["positions"]["SYN-SUCCESSOR"] = 4
        case["initial"]["marks_cents"] = {"SYN-SUCCESSOR": 2600}
        self.assertEqual(replay(case)[-1], {
            "cash_cents": 0, "positions": {"SYN-SUCCESSOR": 24}, "equity_cents": 62400
        })

    def test_incomplete_initial_marking_fails(self):
        case = self.case(1)
        case["initial"]["positions"]["SYN-SUCCESSOR"] = 4
        with self.assertRaises(ValueError):
            replay(case)

    def test_point_in_time(self):
        fixture = FIXTURE["point_in_time"]
        for item in fixture["expected"]:
            with self.subTest(cutoff=item["cutoff"]):
                self.assertEqual(fundamental_as_of(fixture["revisions"], "SYN-CASH", "EPS_CENTS", "2025-Q4", item["cutoff"]), item["value"])

    def test_revision_conflict_rejected(self):
        revisions = copy.deepcopy(FIXTURE["point_in_time"]["revisions"])
        revisions.append(dict(revisions[0], value=999))
        with self.assertRaises(ValueError):
            fundamental_as_of(revisions, "SYN-CASH", "EPS_CENTS", "2025-Q4", "2026-03-02T00:00:00Z")

    def test_coverage_gap_not_hidden(self):
        a = {"year": 2025, "exchange": "SYN-X", "security_id": "SYN-A", "currently_inactive": False}
        b = dict(a, security_id="SYN-B", currently_inactive=True)
        result = coverage_summary([a], [a, b])[0]
        self.assertEqual(result["coverage_fraction"], (1, 2))
        self.assertEqual(result["missing_ids"], ["SYN-B"])
        self.assertEqual(result["inactive_reference"], 1)
        self.assertEqual(result["inactive_observed"], 0)

    def test_unknown_reference_is_not_full_coverage(self):
        a = {"year": 2025, "exchange": "SYN-X", "security_id": "SYN-A", "currently_inactive": False}
        self.assertIsNone(coverage_summary([a], [])[0]["coverage_fraction"])

    def test_coverage_status_conflict_and_duplicate(self):
        a = {"year": 2025, "exchange": "SYN-X", "security_id": "SYN-A", "currently_inactive": False}
        self.assertEqual(coverage_summary([a], [dict(a, currently_inactive=True)])[0]["status_conflicts"], ["SYN-A"])
        with self.assertRaises(ValueError):
            coverage_summary([a, a], [a])


if __name__ == "__main__":
    unittest.main()
