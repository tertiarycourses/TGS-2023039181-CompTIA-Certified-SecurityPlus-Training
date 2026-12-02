#!/usr/bin/env python3
"""Score the Lab 15 Northstar risk register and calculate SLE and ALE.

SYNTHETIC course material. Standard library only. Deterministic. Run from the repository root:

  python labs/resources/lab15/risk_calc.py init
      Creates 15-risk-management/ in the pack and copies grc_artifacts_template.csv,
      risk_register_template.csv and bia_template.md into it as grc_artifacts.csv,
      risk_register.csv and bia.md. Never overwrites an existing file.

  python labs/resources/lab15/risk_calc.py labs/work/northstar-security-pack/15-risk-management/risk_register.csv
      Prints every risk with inherent and residual scores, the appetite band, SLE and ALE,
      and flags rows that break the rules in risk_appetite.md. Changes nothing.

  python labs/resources/lab15/risk_calc.py <register> --write
      Also fills the calculated columns in place: inherent_score = likelihood x impact,
      residual_score = residual_likelihood x residual_impact, sle_sgd = asset_value_sgd x
      exposure_factor and ale_sgd = sle_sgd x aro. Rows whose quantitative cells are n/a
      stay qualitative. You still choose every likelihood, impact, EF and ARO yourself.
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


def num(value):
    try:
        return float(str(value).replace(",", "").strip())
    except ValueError:
        return None


def intval(value):
    v = num(value)
    return int(v) if v is not None and v == int(v) else None


def band(score):
    if score is None:
        return "?"
    if score <= 8:
        return "Low (within appetite)"
    if score <= 14:
        return "Medium (above appetite)"
    return "High (must treat)"


def fmt_money(v):
    return "n/a" if v is None else f"S${v:,.0f}"


def main():
    ap = argparse.ArgumentParser(description="Score the Lab 15 risk register (synthetic).")
    ap.add_argument("register", help="'init', or the path to risk_register.csv")
    ap.add_argument("--write", action="store_true", help="fill the calculated columns in place")
    a = ap.parse_args()
    if a.register == "init":
        return init_folder(PACK, "15-risk-management", [("grc_artifacts_template.csv", "grc_artifacts.csv"),
                           ("risk_register_template.csv", "risk_register.csv"), ("bia_template.md", "bia.md")])
    path = Path(a.register)
    if not path.is_file():
        sys.exit(f"ERROR: {path} not found. Copy labs/resources/lab15/risk_register_template.csv into your 15-risk-management folder first.")
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        header = reader.fieldnames or []
        rows = list(reader)
    flags = []
    for r in rows:
        rid = r.get("risk_id", "?")
        l, i = intval(r.get("likelihood")), intval(r.get("impact"))
        rl, ri = intval(r.get("residual_likelihood")), intval(r.get("residual_impact"))
        inherent = l * i if l and i else None
        residual = rl * ri if rl and ri else None
        if a.write:
            r["inherent_score"] = "" if inherent is None else str(inherent)
            r["residual_score"] = "" if residual is None else str(residual)
        av, ef, aro = num(r.get("asset_value_sgd", "")), num(r.get("exposure_factor", "")), num(r.get("aro", ""))
        sle = round(av * ef) if av is not None and ef is not None else None
        ale = round(sle * aro) if sle is not None and aro is not None else None
        if a.write and sle is not None:
            r["sle_sgd"] = str(sle)
            r["ale_sgd"] = "" if ale is None else str(ale)
        r["_inherent"], r["_residual"], r["_sle"], r["_ale"] = inherent, residual, sle, ale
        if inherent is None:
            flags.append(f"{rid}: likelihood and impact must be whole numbers 1-5")
        if residual is None:
            flags.append(f"{rid}: residual likelihood and impact must be whole numbers 1-5")
        if inherent and residual and residual > inherent:
            flags.append(f"{rid}: residual score is higher than inherent - treatment cannot increase risk")
        treat = r.get("treatment", "").strip().lower()
        if treat == "accept" and inherent and inherent > 8:
            flags.append(f"{rid}: accepted with an inherent score above 8 - outside the appetite statement")
        if treat == "accept" and inherent and residual and residual != inherent:
            flags.append(f"{rid}: an accepted risk keeps its inherent score as the residual score")
        if ef is not None and not 0 < ef <= 1:
            flags.append(f"{rid}: exposure_factor must be a fraction between 0 and 1")
    if a.write:
        with open(path, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=header, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        print(f"Updated calculated columns in {path}")
    print(f"\n{'risk_id':8} {'inh':>3} {'res':>3}  {'residual band':24} {'treatment':10} {'SLE':>14} {'ALE':>14}")
    for r in sorted(rows, key=lambda x: -(x["_residual"] or 0)):
        print(f"{r.get('risk_id',''):8} {str(r['_inherent'] or '?'):>3} {str(r['_residual'] or '?'):>3}  "
              f"{band(r['_residual']):24} {r.get('treatment',''):10} {fmt_money(r['_sle']):>14} {fmt_money(r['_ale']):>14}")
    total_ale = sum(r["_ale"] for r in rows if r["_ale"] is not None)
    print(f"\nTotal ALE of priced risks: {fmt_money(total_ale)}")
    print("\nHeat map (residual): likelihood down, impact across")
    grid = {}
    for r in rows:
        rl, ri = intval(r.get("residual_likelihood")), intval(r.get("residual_impact"))
        if rl and ri:
            grid.setdefault((rl, ri), []).append(r.get("risk_id", "?").replace("RISK-", "R"))
    for lk in range(5, 0, -1):
        cells = [",".join(grid.get((lk, im), [])) or "." for im in range(1, 6)]
        print(f"  L{lk} | " + " | ".join(f"{c:9}" for c in cells))
    print("        " + " | ".join(f"I{im:<8}" for im in range(1, 6)))
    print()
    for f in flags:
        print("FLAG: " + f)
    print(f"{len(flags)} flag(s).")


if __name__ == "__main__":
    main()
