#!/usr/bin/env python3
"""Validate Hunter V2 public publication schema and cross-field integrity."""

from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import date
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / "data" / "hunter-v2" / "publication.json"
DEFAULT_SCHEMA = ROOT / "schema" / "hunter-v2-publication.schema.json"


def load_json(path: Path):
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except FileNotFoundError as exc:
        raise ValueError(f"Arquivo não encontrado: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON inválido em {path}: {exc}") from exc


def _date(value: str, label: str, errors: list[str]):
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        errors.append(f"{label}: data inválida")
        return None


def _validate_result(item: dict, index: int, errors: list[str]) -> None:
    prefix = f"results[{index}]"
    metrics = item.get("metrics", {})
    period = item.get("test_period", {})
    start = _date(period.get("start_date"), f"{prefix}.test_period.start_date", errors)
    end = _date(period.get("end_date"), f"{prefix}.test_period.end_date", errors)
    if start and end and end < start:
        errors.append(f"{prefix}: end_date anterior a start_date")

    if isinstance(metrics, dict):
        traded = metrics.get("traded_days")
        positive = metrics.get("positive_days")
        rate = metrics.get("daily_win_rate_pct")
        if isinstance(traded, int) and isinstance(positive, int):
            if positive > traded:
                errors.append(f"{prefix}: positive_days não pode exceder traded_days")
            if traded > 0 and isinstance(rate, (int, float)):
                expected = (positive / traded) * 100.0
                if not math.isclose(float(rate), expected, abs_tol=0.02):
                    errors.append(
                        f"{prefix}: daily_win_rate_pct ({rate}) não confere com "
                        f"positive_days/traded_days ({expected:.2f})"
                    )

    monthly = item.get("monthly_results", [])
    seen_months = set()
    monthly_profit = 0.0
    monthly_traded = 0
    monthly_positive = 0
    for month_index, month_item in enumerate(monthly):
        if not isinstance(month_item, dict):
            continue
        year = month_item.get("year")
        month = month_item.get("month")
        key = (year, month)
        if key in seen_months:
            errors.append(f"{prefix}: mês duplicado {year}-{month}")
        seen_months.add(key)

        traded_days = month_item.get("traded_days", 0)
        positive_days = month_item.get("positive_days", 0)
        if isinstance(traded_days, int) and isinstance(positive_days, int):
            if positive_days > traded_days:
                errors.append(
                    f"{prefix}.monthly_results[{month_index}]: "
                    "positive_days excede traded_days"
                )
            monthly_traded += traded_days
            monthly_positive += positive_days

        profit = month_item.get("net_profit_usd")
        if isinstance(profit, (int, float)):
            monthly_profit += float(profit)

        monthly_rate = month_item.get("daily_win_rate_pct")
        if (
            monthly_rate is not None
            and isinstance(traded_days, int)
            and isinstance(positive_days, int)
            and traded_days > 0
        ):
            expected = (positive_days / traded_days) * 100.0
            if not math.isclose(float(monthly_rate), expected, abs_tol=0.02):
                errors.append(
                    f"{prefix}.monthly_results[{month_index}]: "
                    f"daily_win_rate_pct ({monthly_rate}) não confere com "
                    f"positive_days/traded_days ({expected:.2f})"
                )

    # Monthly summaries must reconcile to the candidate-level totals.
    if monthly and isinstance(metrics, dict):
        if monthly_traded != metrics.get("traded_days"):
            errors.append(
                f"{prefix}: soma mensal de traded_days ({monthly_traded}) "
                f"difere do total ({metrics.get('traded_days')})"
            )
        if monthly_positive != metrics.get("positive_days"):
            errors.append(
                f"{prefix}: soma mensal de positive_days ({monthly_positive}) "
                f"difere do total ({metrics.get('positive_days')})"
            )
        total_profit = metrics.get("net_profit_usd")
        if isinstance(total_profit, (int, float)) and not math.isclose(
            monthly_profit, float(total_profit), abs_tol=0.011
        ):
            errors.append(
                f"{prefix}: soma mensal do lucro ({monthly_profit:.2f}) "
                f"difere do total ({float(total_profit):.2f})"
            )


def validate_publication(data_path: Path, schema_path: Path) -> list[str]:
    schema = load_json(schema_path)
    payload = load_json(data_path)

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

    candidate_ids = [
        item.get("candidate_id") for item in results if isinstance(item, dict)
    ]
    if len(candidate_ids) != len(set(candidate_ids)):
        errors.append("candidate_id duplicado na publicação")

    for index, item in enumerate(results):
        if isinstance(item, dict):
            _validate_result(item, index, errors)

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    args = parser.parse_args()

    try:
        errors = validate_publication(args.file, args.schema)
    except ValueError as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2

    if errors:
        print("PUBLICAÇÃO HUNTER V2 REPROVADA:")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"OK: {args.file} está conforme o contrato Hunter V2.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
