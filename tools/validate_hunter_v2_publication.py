#!/usr/bin/env python3
"""Validate the public Hunter V2 publication file against its JSON Schema."""

from __future__ import annotations

import argparse
import json
import sys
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


def validate_publication(data_path: Path, schema_path: Path) -> list[str]:
    schema = load_json(schema_path)
    payload = load_json(data_path)

    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = [
        f"{'/'.join(str(part) for part in error.absolute_path) or '<root>'}: {error.message}"
        for error in validator.iter_errors(payload)
    ]

    results = payload.get("results", []) if isinstance(payload, dict) else []
    candidate_ids = [item.get("candidate_id") for item in results if isinstance(item, dict)]
    if len(candidate_ids) != len(set(candidate_ids)):
        errors.append("candidate_id duplicado na publicação")

    for index, item in enumerate(results):
        if not isinstance(item, dict):
            continue
        metrics = item.get("metrics", {})
        if isinstance(metrics, dict):
            traded = metrics.get("traded_days")
            positive = metrics.get("positive_days")
            if isinstance(traded, int) and isinstance(positive, int) and positive > traded:
                errors.append(f"results[{index}]: positive_days não pode exceder traded_days")

        monthly = item.get("monthly_results", [])
        seen_months = set()
        for month_item in monthly:
            if not isinstance(month_item, dict):
                continue
            key = (month_item.get("year"), month_item.get("month"))
            if key in seen_months:
                errors.append(f"results[{index}]: mês duplicado {key[0]}-{key[1]}")
            seen_months.add(key)
            if month_item.get("positive_days", 0) > month_item.get("traded_days", 0):
                errors.append(f"results[{index}]: positive_days mensal excede traded_days em {key[0]}-{key[1]}")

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
