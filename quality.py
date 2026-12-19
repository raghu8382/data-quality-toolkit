"""Declarative CSV checks with stable, row-level diagnostics."""
import argparse
import json
import math
from pathlib import Path
import pandas as pd

def audit(frame, schema):
    rules = schema["columns"]
    missing = sorted(set(rules) - set(frame.columns))
    issues = [{"row": None, "column": name, "rule": "missing_column"} for name in missing]
    if frame.empty:
        issues.append({"row": None, "column": None, "rule": "empty_dataset"})
    for col, rule in rules.items():
        if col in missing:
            continue
        seen = set()
        for pos, raw in enumerate(frame[col], start=2):
            value = str(raw).strip()
            if not value:
                if rule.get("required"):
                    issues.append({"row": pos, "column": col, "rule": "required"})
                continue
            failures = []
            if rule.get("unique"):
                if value in seen: failures.append("unique")
                seen.add(value)
            kind = rule.get("type", "string")
            if kind in ("number", "integer"):
                try:
                    number = float(value)
                    if not math.isfinite(number) or (kind == "integer" and not number.is_integer()):
                        raise ValueError
                    if "min" in rule and number < rule["min"]: failures.append("min")
                    if "max" in rule and number > rule["max"]: failures.append("max")
                except ValueError:
                    failures.append(kind)
            elif kind == "date":
                if pd.isna(pd.to_datetime(value, format=rule.get("format", "%Y-%m-%d"), errors="coerce")):
                    failures.append("date")
            if "allowed" in rule and value not in rule["allowed"]: failures.append("allowed")
            issues.extend({"row":pos,"column":col,"rule":f} for f in failures)
    invalid = len({i["row"] for i in issues if i["row"] is not None})
    return {"rows":len(frame), "invalid_rows":invalid, "valid":not issues, "issues":issues}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv"); p.add_argument("schema"); p.add_argument("--output")
    args=p.parse_args()
    frame=pd.read_csv(args.csv,dtype=str,keep_default_na=False)
    result=audit(frame,json.loads(Path(args.schema).read_text()))
    report=json.dumps(result,indent=2)
    if args.output: Path(args.output).write_text(report+"\n")
    print(report)
    return 0 if result["valid"] else 1

if __name__=="__main__":
    raise SystemExit(main())
