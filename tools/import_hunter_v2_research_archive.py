#!/usr/bin/env python3
"""Merge every real Hunter/MT5 run into the public research archive.

No profit, PF, win-rate or drawdown threshold is used to accept an archive row.
Only fixture records are excluded. Technical eligibility is calculated separately.
"""
from __future__ import annotations
import argparse, copy, hashlib, json, re, sys
from datetime import datetime, timezone
from pathlib import Path

HASH_KEYS = ("tester_report_sha256","deals_sha256","journal_sha256","events_sha256",
             "reconciliation_sha256","set_sha256","config_sha256","tick_manifest_sha256","global_dd_behavior_proof_sha256")
HEX64 = re.compile(r"^[a-fA-F0-9]{64}$")

def valid_hash(v):
    return isinstance(v, str) and bool(HEX64.fullmatch(v))

def technical_eligible(r):
    e=r.get("evidence") or {}; h=e.get("hashes") or {}
    ea=r.get("ea") or {}; cfg=r.get("configuration") or {}; ticks=r.get("ticks") or {}
    return all([
        r.get("execution_status") in ("COMPLETED","VALIDATED"),
        r.get("data_class")=="REAL", r.get("is_fixture") is False,
        r.get("timeframe")=="M5", r.get("tester_model")==4,
        ticks.get("real_tick_coverage_pct")==100, valid_hash(ticks.get("manifest_sha256")),
        e.get("reconciliation_status")=="PASS",
        (r.get("risk_controls") or {}).get("individual_stops_active") is True,
        (r.get("risk_controls") or {}).get("daily_loss_limit_pct") is not None,
        (r.get("risk_controls") or {}).get("max_consecutive_stops") is not None,
        valid_hash(ea.get("source_sha256")), valid_hash(ea.get("ex5_sha256")),
        valid_hash(cfg.get("config_sha256")),
        all(valid_hash(h.get(k)) for k in HASH_KEYS),
        valid_hash((r.get("risk_controls") or {}).get("global_dd_behavior_proof_sha256")),
        (r.get("risk_controls") or {}).get("global_dd_behavior_proof_sha256") == h.get("global_dd_behavior_proof_sha256"),
    ])

def research_eligible(r):
    return technical_eligible(r) and (r.get("risk_controls") or {}).get("global_dd_mode")=="DISABLED_MONITOR_ONLY"

def clean_run(r):
    # The public contract is an explicit allowlist; local paths, raw logs, accounts,
    # secrets, complete .set contents and raw deals/ticks are never copied.
    keys=("run_id","campaign_id","candidate_id","candidate_label","execution_status",
          "data_class","is_fixture","asset","timeframe","broker","server",
          "mt5_build","tester_model","period_start","period_end_exclusive","ea","configuration",
          "risk_controls","ticks","metrics","drawdown_marks","annual_results","monthly_results","evidence")
    out={k:copy.deepcopy(r.get(k)) for k in keys}
    for optional in ("failure_reason","record_sha256"):
        if optional in r:
            out[optional]=copy.deepcopy(r.get(optional))
    # Expose only an M5 label. The original local candidate ID is resolved by
    # source_run_ids during OOS handoff and is never copied to the public archive.
    source_id = str(r.get("candidate_id") or r.get("run_id") or "unknown")
    public_label = str(r.get("candidate_label") or "")
    if not public_label.startswith("M5"):
        public_label = "M5_" + hashlib.sha256(source_id.encode("utf-8")).hexdigest()[:12]
    out["candidate_id"] = public_label
    out["candidate_label"] = public_label
    out.pop("origin_timeframe", None)
    out["technical_eligible"]=technical_eligible(out)
    out["research_eligible"]=research_eligible(out)
    out["selection_status"]="UNREVIEWED"
    return out

def counts(runs):
    return {
      "total_runs":len(runs),
      "validated_runs":sum(r.get("execution_status")=="VALIDATED" for r in runs),
      "invalid_runs":sum(r.get("execution_status")=="INVALID" for r in runs),
      "failed_runs":sum(r.get("execution_status")=="FAILED" for r in runs),
      "interrupted_runs":sum(r.get("execution_status")=="INTERRUPTED" for r in runs),
      "research_eligible_runs":sum(research_eligible(r) for r in runs),
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",type=Path,required=True,help="Export JSON from the local Marketcicle runner")
    p.add_argument("--archive",type=Path,default=Path("data/hunter-v2/research-archive.json"))
    a=p.parse_args()
    try:
      source=json.loads(a.input.read_text(encoding="utf-8"))
      archive=json.loads(a.archive.read_text(encoding="utf-8"))
    except Exception as exc:
      print(f"ERRO ao ler JSON: {exc}",file=sys.stderr); return 2
    if source.get("schema_version")!=1 or source.get("dataset_id")!="HV2_RESEARCH_IMPORT" or not isinstance(source.get("runs"),list):
      print("ERRO: formato esperado HV2_RESEARCH_IMPORT/schema_version=1",file=sys.stderr); return 2
    existing={r["run_id"]:r for r in archive.get("runs",[])}
    imported=0; duplicates=0; fixtures=0
    for raw in source["runs"]:
      if raw.get("data_class")=="FIXTURE" or raw.get("is_fixture") is True or raw.get("dry_run") is True:
        fixtures+=1; continue
      if raw.get("data_class")!="REAL" or raw.get("is_fixture") is not False:
        print(f"ERRO: {raw.get('run_id','<sem ID>')}: classificação REAL/is_fixture=false obrigatória",file=sys.stderr); return 2
      if raw.get("timeframe")!="M5" or raw.get("tester_model")!=4:
        print(f"ERRO: {raw.get('run_id','<sem ID>')}: esperado M5 / Model 4",file=sys.stderr); return 2
      clean=clean_run(raw)
      rid=clean.get("run_id")
      if not rid:
        print("ERRO: run sem run_id",file=sys.stderr); return 2
      if rid in existing:
        if json.dumps(existing[rid],sort_keys=True,separators=(",",":")) != json.dumps(clean,sort_keys=True,separators=(",",":")):
          print(f"CONFLITO: {rid} já existe com conteúdo diferente; nenhum arquivo foi gravado.",file=sys.stderr); return 3
        duplicates+=1; continue
      existing[rid]=clean; imported+=1
    archive["runs"]=sorted(existing.values(),key=lambda r:(r.get("campaign_id",""),r.get("candidate_id",""),r.get("period_start") or "",r.get("run_id","")))
    archive["campaigns"]=source.get("campaigns",archive.get("campaigns",[]))
    archive["generated_at"]=datetime.now(timezone.utc).isoformat().replace("+00:00","Z")
    archive["counts"]=counts(archive["runs"])
    archive["fixtures_excluded"]=int(archive.get("fixtures_excluded",0))+fixtures
    a.archive.write_text(json.dumps(archive,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"IMPORT_OK: {imported} novos; {duplicates} duplicados idênticos; {fixtures} fixtures descartados.")
    print(f"ARQUIVO: {archive} | total={len(archive['runs'])} | elegíveis para shortlist OOS={archive['counts']['research_eligible_runs']}")
    print("Nenhum run foi filtrado por lucro, PF, acerto ou drawdown.")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
