#!/usr/bin/env python3
"""Compare vendor service-level reports with the SLOs in each contract.

SYNTHETIC course material. Standard library only. Deterministic. Read-only except init.
Run from the repository root:

  python labs/resources/lab16/sla_monitor.py
  python labs/resources/lab16/sla_monitor.py init
      (init creates 16-third-party-compliance/ in the pack and copies the vendor registry,
      compliance map, vendor assessment and rules of engagement templates into it; it never
      overwrites an existing file)

Reads labs/resources/lab16/vendor_contracts.csv (the SLO in each SLA) and
labs/resources/lab16/sla_report.csv (monthly delivered service) and prints, per
vendor, every month's result and an overall status: MET, BREACHED or NO SLA.
"""
import argparse
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACK = "labs/work/northstar-security-pack"


def init_folder(pack, folder, copies):
    """Create the lab folder in the pack and copy templates without overwriting learner work."""
    import shutil
    pack = Path(pack)
    if not pack.is_dir():
        sys.exit("ERROR: pack not found. Run Lab 1 step 1 first: python labs/resources/lab01/pack_index.py init")
    target = pack / folder
    target.mkdir(exist_ok=True)
    for src, dst in copies:
        out = target / dst
        if out.exists():
            print(f"KEPT        : {out} (already exists - nothing overwritten)")
        else:
            shutil.copyfile(HERE / src, out)
            print(f"CREATED     : {out}")
    return 0


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def main():
    ap = argparse.ArgumentParser(description="Service-level monitoring for Northstar vendors (synthetic).")
    ap.add_argument("command", nargs="?", choices=["report", "init"], default="report",
                    help="report (default) or init")
    ap.add_argument("--contracts", default=str(HERE / "vendor_contracts.csv"))
    ap.add_argument("--report", default=str(HERE / "sla_report.csv"))
    a = ap.parse_args()
    if a.command == "init":
        return init_folder(PACK, "16-third-party-compliance", [
            ("vendor_registry_template.csv", "vendor_registry.csv"), ("compliance_map_template.csv", "compliance_map.csv"),
            ("vendor_assessment_template.md", "vendor_assessment.md"), ("roe_template.md", "rules_of_engagement.md")])
    contracts = load(a.contracts)
    report = load(a.report)
    print("Service-level monitoring - Northstar vendors (synthetic data)\n")
    for c in contracts:
        vendor = c["vendor"]
        if not c["slo_metric"]:
            print(f"{vendor}: NO SLA - no service-level objective in the contract, so delivery cannot be measured\n")
            continue
        target, direction = float(c["slo_target"]), c["slo_direction"]
        rows = [r for r in report if r["vendor"] == vendor and r["metric"] == c["slo_metric"]]
        breaches = []
        print(f"{vendor}: SLO {c['slo_metric']} {'>=' if direction == 'min' else '<='} {c['slo_target']}")
        for r in sorted(rows, key=lambda x: x["month"]):
            value = float(r["value"])
            ok = value >= target if direction == "min" else value <= target
            if not ok:
                breaches.append(r["month"])
            print(f"   {r['month']}  {r['value']:>7}  {'met' if ok else 'BREACH'}")
        if not rows:
            status = "NOT REPORTED - the SLA exists but no delivery data was received"
        elif breaches:
            status = f"BREACHED in {len(breaches)} of {len(rows)} months ({', '.join(breaches)})"
        else:
            status = f"MET in all {len(rows)} months"
        print(f"   => {status}\n")


if __name__ == "__main__":
    sys.exit(main())
