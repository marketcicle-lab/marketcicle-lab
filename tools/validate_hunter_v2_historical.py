#!/usr/bin/env python3
"""Validate the separate Hunter V2 historical-results dataset."""

from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import date
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / "data" / "hunter-v2" / "historical-results.json"
DEFAULT_SCHEMA = ROOT / "schema" / "hunter-v2-historical.schema.json"


def load_json(path: Path):
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except FileNotFoundError as exc:
        raise ValueError(f"Arquivo não encontrado: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON inválido em {path}: {exc}") from exc


def validate_payload(payload: dict, schema: dict) -> list[str]:
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = [
        f"{'/'.join(str(part) for part in error.absolute_path) or '<root>'}: {error.message}"
        for error in validator.iter_errors(payload)
    ]
    if not isinstance(payload, dict):
        return errors
    results = payload.get("results", [])
    if not isinstance(results, list):
        return errors
    if payload.get("published_results_count") != len(results):
        errors.append("published_results_count não confere com results")
    ids = [item.get("candidate_id") for item in results if isinstance(item, dict)]
    if len(ids) != len(set(ids)):
        errors.append("candidate_id duplicado no conjunto histórico")
    if payload.get("dataset_status") == "awaiting_historical_results" and results:
        errors.append("dataset aguardando resultados não pode conter registros")
    requested = payload.get("requested_period", {})
    try:
        requested_start = date.fromisoformat(requested["start_date"])
        requested_end = date.fromisoformat(requested["end_date"])
        if requested_end < requested_start:
            errors.append("requested_period.end_date anterior a start_date")
    except (KeyError, TypeError, ValueError):
        pass
    for index, item in enumerate(results):
        if not isinstance(item, dict):
            continue
        prefix = f"results[{index}]"
        period = item.get("period", {})
        try:
            start = date.fromisoformat(period["start_date"])
            end = date.fromisoformat(period["end_date"])
            if end < start:
                errors.append(f"{prefix}: end_date anterior a start_date")
        except (KeyError, TypeError, ValueError):
            pass
        metrics = item.get("metrics", {})
        monthly = item.get("monthly_results", [])
        if not isinstance(metrics, dict) or not isinstance(monthly, list):
            continue
        seen = set()
        profit = 0.0
        operations = 0
        traded_days = 0
        positive_days = 0
        for month_index, month in enumerate(monthly):
            if not isinstance(month, dict):
                continue
            key = (month.get("year"), month.get("month"))
            if key in seen:
                errors.append(f"{prefix}: mês duplicado {key[0]}-{key[1]}")
            seen.add(key)
            profit += float(month.get("net_profit_usd", 0))
            operations += int(month.get("closed_operations", 0))
            traded_days += int(month.get("traded_days", 0))
            positive_days += int(month.get("positive_days", 0))
            if month.get("positive_days", 0) > month.get("traded_days", 0):
                errors.append(f"{prefix}.monthly_results[{month_index}]: positive_days excede traded_days")
        for field, actual in (
            ("net_profit_usd", profit),
            ("closed_operations", operations),
            ("traded_days", traded_days),
            ("positive_days", positive_days),
        ):
            expected = metrics.get(field)
            if isinstance(expected, (int, float)) and not math.isclose(float(expected), float(actual), abs_tol=0.011):
                errors.append(f"{prefix}: soma mensal de {field} ({actual}) difere do total ({expected})")
        if metrics.get("positive_days", 0) > metrics.get("traded_days", 0):
            errors.append(f"{prefix}: positive_days excede traded_days")
        if metrics.get("traded_days", 0) > 0:
            expected_rate = 100.0 * metrics.get("positive_days", 0) / metrics.get("traded_days", 1)
            if not math.isclose(float(metrics.get("daily_win_rate_pct", -1)), expected_rate, abs_tol=0.02):
                errors.append(f"{prefix}: daily_win_rate_pct não confere com positive_days/traded_days")
    return errors


def validate_files(data_path: Path = DEFAULT_DATA, schema_path: Path = DEFAULT_SCHEMA) -> list[str]:
    return validate_payload(load_json(data_path), load_json(schema_path))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    args = parser.parse_args()
    try:
        errors = validate_files(args.file, args.schema)
    except ValueError as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2
    if errors:
        print("DADOS HISTÓRICOS HUNTER V2 REPROVADOS:")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"OK: {args.file} está conforme o contrato histórico Hunter V2 (não OOS).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
