#!/usr/bin/env python3
"""Validate the public Hunter V2 full research archive without ranking by P/L or DD."""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path
from datetime import datetime
from jsonschema import Draft202012Validator, FormatChecker

HEX64 = re.compile(r"^[a-fA-F0-9]{64}$")
HASH_KEYS = ("tester_report_sha256","deals_sha256","journal_sha256","events_sha256",
             "reconciliation_sha256","set_sha256","config_sha256","tick_manifest_sha256","global_dd_behavior_proof_sha256")

def hash_ok(value):
    return isinstance(value, str) and bool(HEX64.fullmatch(value))

def technical_eligible(run):
    evidence = run.get("evidence") or {}
    hashes = evidence.get("hashes") or {}
    ticks = run.get("ticks") or {}
    ea = run.get("ea") or {}
    cfg = run.get("configuration") or {}
    return all([
        run.get("execution_status") in ("COMPLETED", "VALIDATED"),
        run.get("data_class") == "REAL",
        run.get("is_fixture") is False,
        run.get("timeframe") == "M5",
        run.get("tester_model") == 4,
        ticks.get("real_tick_coverage_pct") == 100,
        hash_ok(ticks.get("manifest_sha256")),
        evidence.get("reconciliation_status") == "PASS",
        (run.get("risk_controls") or {}).get("individual_stops_active") is True,
        (run.get("risk_controls") or {}).get("daily_loss_limit_pct") is not None,
        (run.get("risk_controls") or {}).get("max_consecutive_stops") is not None,
        hash_ok(ea.get("source_sha256")),
        hash_ok(ea.get("ex5_sha256")),
        hash_ok(cfg.get("config_sha256")),
        all(hash_ok(hashes.get(k)) for k in HASH_KEYS),
    ])

def research_eligible(run):
    return technical_eligible(run) and (run.get("risk_controls") or {}).get("global_dd_mode") == "DISABLED_MONITOR_ONLY"

def validate(data, schema):
    errors = [e.message for e in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(data)]
    runs = data.get("runs", [])
    ids = [r.get("run_id") for r in runs]
    if len(ids) != len(set(ids)):
        errors.append("run_id duplicado no arquivo de pesquisa")
    for run in runs:
        tid = run.get("run_id", "<sem run_id>")
        if run.get("is_fixture") is not False or run.get("data_class") != "REAL":
            errors.append(f"{tid}: fixture/dado não real não pode entrar no arquivo público")
        if run.get("timeframe") != "M5":
            errors.append(f"{tid}: timeframe efetivo precisa ser M5")
        calc_tech = technical_eligible(run)
        calc_research = research_eligible(run)
        if run.get("technical_eligible") != calc_tech:
            errors.append(f"{tid}: technical_eligible não corresponde às evidências")
        if run.get("research_eligible") != calc_research:
            errors.append(f"{tid}: research_eligible não corresponde ao protocolo sem bloqueio global")
        if calc_research and (run.get("metrics") or {}).get("net_profit_usd") is None:
            errors.append(f"{tid}: resultado financeiro ausente em run elegível")
    counts = data.get("counts", {})
    expected = {
        "total_runs": len(runs),
        "validated_runs": sum(r.get("execution_status") == "VALIDATED" for r in runs),
        "invalid_runs": sum(r.get("execution_status") == "INVALID" for r in runs),
        "failed_runs": sum(r.get("execution_status") == "FAILED" for r in runs),
        "interrupted_runs": sum(r.get("execution_status") == "INTERRUPTED" for r in runs),
        "research_eligible_runs": sum(research_eligible(r) for r in runs),
    }
    if counts != expected:
        errors.append(f"contadores divergentes: esperado {expected}, recebido {counts}")
    return errors

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--file", type=Path, default=Path("data/hunter-v2/research-archive.json"))
    p.add_argument("--schema", type=Path, default=Path("schema/hunter-v2-research-archive.schema.json"))
    a = p.parse_args()
    try:
        data = json.loads(a.file.read_text(encoding="utf-8"))
        schema = json.loads(a.schema.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"ERRO: {exc}", file=sys.stderr); return 2
    errors = validate(data, schema)
    if errors:
        print("RESEARCH ARCHIVE REPROVADO"); print("\n".join("- " + x for x in errors)); return 1
    print(f"OK: {len(data['runs'])} runs recebidos; {data['counts']['research_eligible_runs']} elegíveis para shortlist OOS. Sem corte financeiro ou de DD.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
