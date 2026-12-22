"""Unit tests for the compressed Hunter V2 historical v3 manifest."""

from __future__ import annotations

import base64
import copy
import gzip
import json
import unittest
from pathlib import Path

from tools.validate_hunter_v2_historical import validate


ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads(
    (ROOT / "schema" / "hunter-v2-historical.schema.json").read_text(encoding="utf-8")
)
MANIFEST = json.loads(
    (ROOT / "data" / "hunter-v2" / "historical-results.json").read_text(encoding="utf-8")
)


def decode_payload(envelope: dict) -> dict:
    compressed = base64.b64decode(envelope["payload_base64"], validate=True)
    return json.loads(gzip.decompress(compressed).decode("utf-8"))


def encode_payload(envelope: dict, payload: dict) -> dict:
    result = copy.deepcopy(envelope)
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    result["payload_base64"] = base64.b64encode(gzip.compress(raw, mtime=0)).decode("ascii")
    return result


class HistoricalV3ManifestTests(unittest.TestCase):
    def setUp(self) -> None:
        self.payload = decode_payload(MANIFEST)

    def validate_payload(self, payload: dict) -> list[str]:
        return validate(encode_payload(MANIFEST, payload), SCHEMA)

    def test_current_v3_manifest_passes(self):
        self.assertEqual(validate(MANIFEST, SCHEMA), [])

    def test_manifest_contains_expected_partial_historical_dataset(self):
        self.assertEqual(MANIFEST["schema_version"], 3)
        self.assertEqual(MANIFEST["dataset_id"], "HV2_HISTORICAL_75")
        self.assertEqual(MANIFEST["content_encoding"], "gzip+base64")
        self.assertEqual(self.payload["classification"], "HISTORICAL_NOT_OOS")
        self.assertEqual(self.payload["published_results_count"], 11)
        self.assertEqual(len(self.payload["candidates"]), 11)
        self.assertEqual(len(self.payload["months"]), 406)
        self.assertEqual(len(self.payload["years"]), 37)

    def test_duplicate_candidate_id_is_rejected(self):
        self.payload["candidates"][1][0] = self.payload["candidates"][0][0]
        errors = self.validate_payload(self.payload)
        self.assertTrue(any("11 candidatos únicos" in error for error in errors))

    def test_monthly_profit_mismatch_is_rejected(self):
        self.payload["months"][0][3] = float(self.payload["months"][0][3]) + 1.0
        errors = self.validate_payload(self.payload)
        self.assertTrue(any("soma mensal" in error or "soma mensal de net" in error for error in errors))

    def test_monthly_to_yearly_mismatch_is_rejected(self):
        self.payload["years"][0][5] = float(self.payload["years"][0][5]) + 1.0
        errors = self.validate_payload(self.payload)
        self.assertTrue(any("soma mensal de net" in error for error in errors))

    def test_annual_profit_factor_is_recomputed_from_gross_values(self):
        self.payload["years"][0][8] = float(self.payload["years"][0][8]) + 0.5
        errors = self.validate_payload(self.payload)
        self.assertTrue(any("PF anual" in error for error in errors))

    def test_non_historical_classification_is_rejected(self):
        self.payload["classification"] = "OOS"
        errors = self.validate_payload(self.payload)
        self.assertTrue(any("classificação incorreta" in error for error in errors))

    def test_reconciliation_failure_is_rejected(self):
        self.payload["candidates"][0][29] = "PENDING"
        errors = self.validate_payload(self.payload)
        self.assertTrue(any("reconciliação falhou" in error for error in errors))

    def test_result_state_counts_are_reconciled(self):
        self.payload["counts"]["blocked"] = 40
        errors = self.validate_payload(self.payload)
        self.assertTrue(any("Contagens de estados divergentes" in error for error in errors))

    def test_corrupted_gzip_payload_is_rejected(self):
        envelope = copy.deepcopy(MANIFEST)
        envelope["payload_base64"] = base64.b64encode(b"x" * 128).decode("ascii")
        errors = validate(envelope, SCHEMA)
        self.assertTrue(any("payload gzip/base64 inválido" in error for error in errors))

    def test_non_v3_envelope_is_rejected(self):
        envelope = copy.deepcopy(MANIFEST)
        envelope["schema_version"] = 2
        errors = validate(envelope, SCHEMA)
        self.assertTrue(errors)


if __name__ == "__main__":
    unittest.main()
