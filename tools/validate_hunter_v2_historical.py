#!/usr/bin/env python3
"""Validate the compressed Hunter V2 historical publication manifest."""
import argparse, base64, gzip, json, math, sys
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

def validate(data, schema):
    errors=[e.message for e in Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(data)]
    if errors: return errors
    try:
        raw=gzip.decompress(base64.b64decode(data["payload_base64"],validate=True))
        payload=json.loads(raw.decode("utf-8"))
    except Exception as exc: return [f"payload gzip/base64 inválido: {exc.__class__.__name__}"]
    if payload.get("schema_version")!=3 or payload.get("classification")!="HISTORICAL_NOT_OOS":
        return ["payload interno incompatível ou classificação incorreta"]
    candidates=payload["candidates"]; months=payload["months"]; years=payload["years"]
    ids=[c[0] for c in candidates]
    if len(ids)!=11 or len(ids)!=len(set(ids)): errors.append("Esperados 11 candidatos únicos")
    if len(months)!=406: errors.append(f"Esperadas 406 linhas mensais; recebido {len(months)}")
    if len(years)!=37: errors.append(f"Esperadas 37 linhas anuais; recebido {len(years)}")
    mb={cid:[] for cid in ids}; yb={cid:[] for cid in ids}
    for row in months:
        if row[0] in mb: mb[row[0]].append(row)
        else: errors.append(f"Candidato mensal desconhecido: {row[0]}")
    for row in years:
        if row[0] in yb: yb[row[0]].append(row)
        else: errors.append(f"Candidato anual desconhecido: {row[0]}")
    close=lambda a,b: math.isclose(float(a),float(b),abs_tol=.011)
    for c in candidates:
        cid=c[0]; mm=mb[cid]; yy=yb[cid]
        for name,idx,val in [("net",3,c[10]),("traded days",4,c[19]),("positive days",5,c[20])]:
            if not close(sum(float(m[idx]) for m in mm),val): errors.append(f"{cid}: soma mensal de {name} difere do total")
        if not close(sum(int(y[9]) for y in yy),c[18]): errors.append(f"{cid}: soma anual de operações difere do total")
        for y in yy:
            ym=[m for m in mm if int(m[1])==int(y[1])]
            for name,mi,yi in [("net",3,5),("traded days",4,10),("positive days",5,11)]:
                if not close(sum(float(m[mi]) for m in ym),y[yi]): errors.append(f"{cid}/{y[1]}: soma mensal de {name} difere do anual")
            pf=(float(y[6])/abs(float(y[7]))) if float(y[7]) else 0
            if not close(pf,y[8]): errors.append(f"{cid}/{y[1]}: PF anual difere do bruto/loss")
        if c[29]!="PASS" or not close(c[30],0) or c[31] is not True: errors.append(f"{cid}: reconciliação falhou")
    if payload["counts"]!={"valid":11,"consistent":1,"unstable":2,"rejected_limits":8,"invalid":23,"blocked":41,
       "invalid_reasons":{"COVERAGE_OR_IDENTITY_INVALID":20,"DATASET_INCONSISTENT_TICK_COUNT":3},
       "blocked_reason":"ENVIRONMENT_TICK_CACHE_INCOMPATIBLE_NOT_COMPLETED"}:
        errors.append("Contagens de estados divergentes")
    return errors

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--file",type=Path,default=Path("data/hunter-v2/historical-results.json"))
    p.add_argument("--schema",type=Path,default=Path("schema/hunter-v2-historical.schema.json"))
    a=p.parse_args()
    try: data=json.loads(a.file.read_text(encoding="utf-8")); schema=json.loads(a.schema.read_text(encoding="utf-8"))
    except Exception as exc: print(f"ERRO: {exc}",file=sys.stderr); return 2
    errors=validate(data,schema)
    if errors:
        print("HISTORICAL DATASET REPROVADO"); print("\n".join("- "+e for e in errors)); return 1
    print("OK: envelope, 11 candidatos, 406 meses, 37 anos e reconciliação validada."); return 0
if __name__=="__main__": raise SystemExit(main())
