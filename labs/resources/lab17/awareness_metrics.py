#!/usr/bin/env python3
"""Compute Northstar security awareness metrics and personnel behaviour risk scores.

SYNTHETIC course material. Standard library only. Deterministic. Run from the repository root:

  python labs/resources/lab17/awareness_metrics.py
      Reads phishing_simulation_results.csv and training_completion.csv beside this script,
      prints a managerial report per department and writes awareness_metrics.csv into
      labs/work/northstar-security-pack/17-awareness-capstone/.

  python labs/resources/lab17/awareness_metrics.py init
      Creates 17-awareness-capstone/ in the pack and copies awareness_programme_template.md
      into it as awareness_programme.md. Never overwrites an existing file.

  python labs/resources/lab17/awareness_metrics.py --out <folder>
      Writes awareness_metrics.csv into another folder.

Behaviour risk score per department (0-100, higher = riskier), using the latest campaign:
  0.4 x credential-entry rate + 0.3 x click rate + 0.2 x (100 - report rate)
  + 0.1 x (100 - refresher completion rate)
Scores are per department, never per named person, so the report can be shared with managers.
"""
import argparse
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACK = "labs/work/northstar-security-pack"
DEFAULT_OUT = Path(PACK) / "17-awareness-capstone"
COLUMNS = ["department", "headcount", "click_rate_pct", "credential_rate_pct", "report_rate_pct",
           "click_change_pts", "refresher_completion_pct", "behaviour_risk_score", "priority"]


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


def pct(part, whole):
    return round(100.0 * int(part) / int(whole), 1) if int(whole) else 0.0


def compute(sim_path=HERE / "phishing_simulation_results.csv", training_path=HERE / "training_completion.csv"):
    sims = load(sim_path)
    training = {r["department"]: r for r in load(training_path)}
    rows = []
    for dept in dict.fromkeys(r["department"] for r in sims):
        camps = sorted((r for r in sims if r["department"] == dept), key=lambda r: r["campaign"])
        first, last = camps[0], camps[-1]
        click = pct(last["clicked"], last["emails_sent"])
        cred = pct(last["credentials_entered"], last["emails_sent"])
        report = pct(last["reported"], last["emails_sent"])
        change = round(click - pct(first["clicked"], first["emails_sent"]), 1)
        t = training[dept]
        completion = pct(t["annual_refresher_complete"], t["headcount"])
        score = round(0.4 * cred + 0.3 * click + 0.2 * (100 - report) + 0.1 * (100 - completion), 1)
        rows.append({"department": dept, "headcount": last["emails_sent"], "click_rate_pct": click,
                     "credential_rate_pct": cred, "report_rate_pct": report, "click_change_pts": change,
                     "refresher_completion_pct": completion, "behaviour_risk_score": score})
    rows.sort(key=lambda r: -r["behaviour_risk_score"])
    for i, r in enumerate(rows):
        r["priority"] = "targeted-first" if i == 0 else ("targeted" if r["behaviour_risk_score"] >= 30 else "ongoing")
    return rows


def main():
    ap = argparse.ArgumentParser(description="Awareness metrics and behaviour risk scores (synthetic).")
    ap.add_argument("command", nargs="?", choices=["report", "init"], default="report",
                    help="report (default) or init")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="folder to write awareness_metrics.csv into")
    a = ap.parse_args()
    if a.command == "init":
        return init_folder(PACK, "17-awareness-capstone", [("awareness_programme_template.md", "awareness_programme.md")])
    rows = compute()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "awareness_metrics.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print("Managerial report - latest phishing simulation and training completion (synthetic)\n")
    print(f"{'department':26} {'staff':>5} {'click%':>7} {'cred%':>6} {'report%':>8} {'click chg':>9} {'refresh%':>9} {'risk':>6}  priority")
    for r in rows:
        print(f"{r['department']:26} {r['headcount']:>5} {r['click_rate_pct']:>7} {r['credential_rate_pct']:>6} "
              f"{r['report_rate_pct']:>8} {r['click_change_pts']:>9} {r['refresher_completion_pct']:>9} "
              f"{r['behaviour_risk_score']:>6}  {r['priority']}")
    staff = sum(int(r["headcount"]) for r in rows)
    print(f"\nStaff covered: {staff}. Highest behaviour risk score: {rows[0]['department']}.")
    print(f"Wrote {out / 'awareness_metrics.csv'}")


if __name__ == "__main__":
    sys.exit(main())
