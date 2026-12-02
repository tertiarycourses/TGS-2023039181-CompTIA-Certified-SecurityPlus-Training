#!/usr/bin/env python3
"""CVSS v3.1 base score calculator for Lab 4 (standard library only, offline).

Run from the repository root:

  python labs/resources/lab04/cvss_calc.py "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"
  python labs/resources/lab04/cvss_calc.py --advisories

Decodes each metric into plain words, calculates the base score with the
FIRST CVSS v3.1 equations and prints the qualitative severity band.
--advisories decodes every vector in labs/resources/lab04/advisories.json.
The check_lab04.py checker imports base_score() and severity() from here.
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

METRICS = {
    "AV": ("Attack vector", {"N": ("Network", 0.85), "A": ("Adjacent", 0.62), "L": ("Local", 0.55), "P": ("Physical", 0.2)}),
    "AC": ("Attack complexity", {"L": ("Low", 0.77), "H": ("High", 0.44)}),
    "PR": ("Privileges required", {"N": ("None", 0.85), "L": ("Low", 0.62), "H": ("High", 0.27)}),
    "UI": ("User interaction", {"N": ("None", 0.85), "R": ("Required", 0.62)}),
    "S": ("Scope", {"U": ("Unchanged", None), "C": ("Changed", None)}),
    "C": ("Confidentiality impact", {"H": ("High", 0.56), "L": ("Low", 0.22), "N": ("None", 0.0)}),
    "I": ("Integrity impact", {"H": ("High", 0.56), "L": ("Low", 0.22), "N": ("None", 0.0)}),
    "A": ("Availability impact", {"H": ("High", 0.56), "L": ("Low", 0.22), "N": ("None", 0.0)}),
}
ORDER = ["AV", "AC", "PR", "UI", "S", "C", "I", "A"]


def parse(vector):
    """Return {metric: value} for a CVSS:3.1 base vector, or raise ValueError."""
    parts = vector.strip().split("/")
    if not parts or parts[0] not in ("CVSS:3.1", "CVSS:3.0"):
        raise ValueError("vector must start with CVSS:3.1/")
    out = {}
    for part in parts[1:]:
        if ":" not in part:
            raise ValueError(f"bad metric '{part}'")
        key, val = part.split(":", 1)
        if key not in METRICS or val not in METRICS[key][1]:
            raise ValueError(f"unknown metric or value '{part}'")
        out[key] = val
    missing = [k for k in ORDER if k not in out]
    if missing:
        raise ValueError("missing base metric(s): " + ", ".join(missing))
    return out


def roundup(x):
    """CVSS v3.1 Roundup: smallest one-decimal number >= x (floating-point safe)."""
    i = int(round(x * 100000))
    if i % 10000 == 0:
        return i / 100000.0
    return (math.floor(i / 10000) + 1) / 10.0


def base_score(vector):
    m = parse(vector)
    changed = m["S"] == "C"
    av = METRICS["AV"][1][m["AV"]][1]
    ac = METRICS["AC"][1][m["AC"]][1]
    pr = {"N": 0.85, "L": 0.68 if changed else 0.62, "H": 0.5 if changed else 0.27}[m["PR"]]
    ui = METRICS["UI"][1][m["UI"]][1]
    c, i, a = (METRICS[k][1][m[k]][1] for k in ("C", "I", "A"))
    iss = 1 - (1 - c) * (1 - i) * (1 - a)
    impact = 7.52 * (iss - 0.029) - 3.25 * (iss - 0.02) ** 15 if changed else 6.42 * iss
    exploitability = 8.22 * av * ac * pr * ui
    if impact <= 0:
        return 0.0
    if changed:
        return roundup(min(1.08 * (impact + exploitability), 10))
    return roundup(min(impact + exploitability, 10))


def severity(score):
    if score == 0:
        return "none"
    if score < 4.0:
        return "low"
    if score < 7.0:
        return "medium"
    if score < 9.0:
        return "high"
    return "critical"


def describe(vector):
    m = parse(vector)
    lines = [f"Vector : {vector}"]
    for k in ORDER:
        name, values = METRICS[k]
        lines.append(f"  {k:<2} {name:<24} {values[m[k]][0]}")
    s = base_score(vector)
    lines.append(f"Base score: {s:.1f}   Severity: {severity(s)}")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="Decode a CVSS v3.1 vector and calculate its base score.")
    ap.add_argument("vector", nargs="?", help='e.g. "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"')
    ap.add_argument("--advisories", action="store_true", help="decode every vector in advisories.json")
    args = ap.parse_args()
    if args.advisories:
        with open(os.path.join(HERE, "advisories.json"), encoding="utf-8") as fh:
            data = json.load(fh)
        for adv in data["advisories"]:
            print(f"{adv['id']}  {adv['cve']}  {adv['product']}")
            print(describe(adv["cvss_vector"]))
            print()
        return 0
    if not args.vector:
        ap.error("give a vector string or --advisories")
    try:
        print(describe(args.vector))
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
