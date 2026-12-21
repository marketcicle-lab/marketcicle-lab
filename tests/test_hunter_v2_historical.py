import copy
import json
import unittest
from pathlib import Path

from tools.validate_hunter_v2_historical import validate_payload

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "schema" / "hunter-v2-historical.schema.json").read_text(encoding="utf-8"))
EMPTY = json.loads((ROOT / "data" / "hunter-v2" / "historical-results.json").read_text(encoding="utf-8"))


def sample_result():
    h = "a" * 64
    return {
        "candidate_id": "CANDIDATE_001",
        "campaign_id": "HIST_5Y_001",
        "classification": "HISTORICAL_NOT_OOS",
        "asset": "XAUUSD",
        "timeframe": "M15",
        "profile": "FROZEN_PROFILE",
        "period": {"start_date": "2022-01-01", "end_date": "2026-12-21", "coverage_classification": "HISTORICAL_MAX_AVAILABLE"},
        "execution": {"broker": "Hantec", "mt5_build": "6380", "execution_model": "Every tick based on real ticks", "tick_coverage_pct": 100},
        "metrics": {
            "net_profit_usd": 100.0, "profit_factor": 1.4, "recovery_factor": 1.1,
            "daily_win_rate_pct": 60.0, "max_daily_drawdown_pct": 1.0,
            "max_equity_drawdown_pct": 2.0, "closed_operations": 10,
            "traded_days": 5, "positive_days": 3
        },
        "monthly_results": [{
            "year": 2026, "month": 12, "net_profit_usd": 100.0,
            "closed_operations": 10, "traded_days": 5, "positive_days": 3
        }],
        "evidence": {
            "ea_source_sha256": h, "ea_ex5_sha256": h, "inputs_sha256": h,
            "tester_report_sha256": h, "deals_sha256": h, "data_manifest_sha256": h,
            "reconciliation_status": "PASS"
        }
    }


class HistoricalDatasetTests(unittest.TestCase):
    def test_empty_waiting_manifest_is_valid(self):
        self.assertEqual(validate_payload(EMPTY, SCHEMA), [])

    def test_one_historical_result_is_valid(self):
        payload = copy.deepcopy(EMPTY)
        payload["dataset_status"] = "partial_historical_results"
        payload["results"] = [sample_result()]
        payload["published_results_count"] = 1
        self.assertEqual(validate_payload(payload, SCHEMA), [])

    def test_duplicate_candidate_is_rejected(self):
        payload = copy.deepcopy(EMPTY)
        payload["dataset_status"] = "partial_historical_results"
        payload["results"] = [sample_result(), sample_result()]
        payload["published_results_count"] = 2
        self.assertTrue(any("duplicado" in e for e in validate_payload(payload, SCHEMA)))

    def test_oos_record_is_rejected(self):
        payload = copy.deepcopy(EMPTY)
        payload["dataset_status"] = "partial_historical_results"
        item = sample_result()
        item["partition"] = "OOS"
        payload["results"] = [item]
        payload["published_results_count"] = 1
        self.assertTrue(validate_payload(payload, SCHEMA))

    def test_wrong_result_count_is_rejected(self):
        payload = copy.deepcopy(EMPTY)
        payload["published_results_count"] = 1
        self.assertTrue(any("não confere" in e for e in validate_payload(payload, SCHEMA)))

    def test_monthly_profit_mismatch_is_rejected(self):
        payload = copy.deepcopy(EMPTY)
        item = sample_result()
        item["metrics"]["net_profit_usd"] = 150.0
        payload["results"] = [item]
        payload["published_results_count"] = 1
        payload["dataset_status"] = "partial_historical_results"
        self.assertTrue(any("net_profit_usd" in e for e in validate_payload(payload, SCHEMA)))

    def test_oos_classification_is_rejected(self):
        payload = copy.deepcopy(EMPTY)
        payload["classification"] = "OOS"
        self.assertTrue(validate_payload(payload, SCHEMA))


if __name__ == "__main__":
    unittest.main()
