"""Unit tests for the Hunter V2 publication validator."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from validate_hunter_v2_publication import DEFAULT_SCHEMA, validate_publication  # noqa: E402


BASE_SOURCE = "3c9f7e370cc8e0af66e0e7acd387be59ad81bc0ef234f5fd6c509d9e989d198d"
BASE_EX5 = "c7d08f383125c5b5679d7c74c9e26571056ae39c2b34b962e63eda86811bfbe0"
HASH_A = "a" * 64
HASH_B = "b" * 64
HASH_C = "c" * 64
HASH_D = "d" * 64


def valid_payload() -> dict:
    return {
        "schema_version": 1,
        "publication_id": "HV2_TEST_PUBLICATION",
        "generated_at": "2026-12-21T12:00:00Z",
        "dataset_status": "published",
        "publisher": {"name": "Hunter V2 Publisher", "version": "0.1.0"},
        "baseline_contract": {
            "version": "V170-R0143",
            "source_sha256": BASE_SOURCE,
            "ex5_sha256": BASE_EX5,
            "hash_algorithm": "SHA-256",
            "tester_model": "Every tick based on real ticks",
        },
        "results": [
            {
                "candidate_id": "HV2_TEST_001",
                "campaign_id": "CAMPAIGN_TEST_001",
                "approval": {
                    "status": "APPROVED",
                    "approval_id": "HUMAN-APPROVAL-001",
                    "approved_at": "2026-12-21T12:00:00Z",
                    "approval_method": "HUMAN",
                },
                "engine_mode": "V170_COMPAT",
                "ea_source": {
                    "version": "HunterV2-test",
                    "source_sha256": HASH_A,
                    "ex5_sha256": HASH_B,
                    "baseline_source_sha256": BASE_SOURCE,
                    "baseline_ex5_sha256": BASE_EX5,
                },
                "asset": "XAUUSD",
                "timeframe": "M15",
                "profile": "C1500",
                "test_period": {
                    "start_date": "2026-01-01",
                    "end_date": "2026-02-28",
                    "partition": "OOS",
                },
                "test_environment": {
                    "broker": "HantecMarketsMU-MT5",
                    "mt5_build": "6380",
                    "initial_capital": 10000,
                    "currency": "USD",
                    "execution_model": "Every tick based on real ticks",
                    "real_tick_coverage_pct": 100,
                },
                "configuration_summary": {
                    "risk_mode": "R1",
                    "entry_trigger": "COND2",
                    "target_width_multiple": 1.5,
                    "stop_offset_points": 150,
                    "session": "native-session",
                    "filters": [],
                    "reversal_mode": "native",
                },
                "metrics": {
                    "net_profit_usd": 1000.0,
                    "profit_factor": 1.5,
                    "recovery_factor": 1.1,
                    "daily_win_rate_pct": 60.0,
                    "max_daily_drawdown_pct": 2.0,
                    "max_equity_drawdown_pct": 5.0,
                    "closed_operations": 10,
                    "traded_days": 10,
                    "positive_days": 6,
                },
                "monthly_results": [
                    {
                        "year": 2026,
                        "month": 1,
                        "net_profit_usd": 500.0,
                        "traded_days": 5,
                        "positive_days": 3,
                        "daily_win_rate_pct": 60.0,
                    },
                    {
                        "year": 2026,
                        "month": 2,
                        "net_profit_usd": 500.0,
                        "traded_days": 5,
                        "positive_days": 3,
                        "daily_win_rate_pct": 60.0,
                    },
                ],
                "evidence": {
                    "configuration_sha256": HASH_A,
                    "tester_report_sha256": HASH_B,
                    "deals_sha256": HASH_C,
                    "tick_manifest_sha256": HASH_D,
                    "operation_events_sha256": HASH_A,
                    "reconciliation_report_sha256": HASH_B,
                    "compatibility_report_sha256": HASH_C,
                    "instrumentation_neutrality_report_sha256": HASH_D,
                    "reconciliation_status": "PASS",
                },
            }
        ],
    }


class HunterV2PublicationValidatorTests(unittest.TestCase):
    def validate(self, payload: dict) -> list[str]:
        with tempfile.TemporaryDirectory() as temp_dir:
            data_file = Path(temp_dir) / "publication.json"
            data_file.write_text(
                json.dumps(payload, ensure_ascii=False),
                encoding="utf-8",
            )
            return validate_publication(data_file, DEFAULT_SCHEMA)

    def test_valid_oos_publication_passes(self):
        self.assertEqual(self.validate(valid_payload()), [])

    def test_daily_win_rate_must_match_day_counts(self):
        payload = valid_payload()
        payload["results"][0]["metrics"]["daily_win_rate_pct"] = 70.0
        errors = self.validate(payload)
        self.assertTrue(any("daily_win_rate_pct" in error for error in errors))

    def test_monthly_totals_must_match_candidate_totals(self):
        payload = valid_payload()
        payload["results"][0]["monthly_results"][1]["net_profit_usd"] = 400.0
        errors = self.validate(payload)
        self.assertTrue(any("soma mensal do lucro" in error for error in errors))

    def test_duplicate_candidate_id_is_rejected(self):
        payload = valid_payload()
        payload["results"].append(copy.deepcopy(payload["results"][0]))
        errors = self.validate(payload)
        self.assertTrue(any("candidate_id duplicado" in error for error in errors))

    def test_end_date_cannot_precede_start_date(self):
        payload = valid_payload()
        payload["results"][0]["test_period"]["end_date"] = "2025-12-31"
        errors = self.validate(payload)
        self.assertTrue(any("end_date anterior" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
