#!/usr/bin/env python3
"""Validate the Lab 8 architecture comparison (08-architecture-models).

Run from the repository root. Standard library only. Deterministic. Fictional data.

  python labs/resources/lab08/check_lab08.py --init
      Creates labs/work/northstar-security-pack/08-architecture-models/ and copies
      architecture_comparison_template.md into it as architecture_comparison.md.
      Never overwrites an existing file.

  python labs/resources/lab08/check_lab08.py [FOLDER]
      Validates FOLDER/architecture_comparison.md
      (default FOLDER: labs/work/northstar-security-pack/08-architecture-models).

Checks the sections, the architecture-model terms, the 15-row weighted comparison,
that the recommendation follows the weighted totals (or records a deviation),
the responsibility split, the OT segmentation decision and that every drift
finding from iac_drift.py is explained. Each failure is named without revealing
the expected content. Exit code 0 = PASS, 1 = FAIL.
"""
import argparse
import os
import re
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from iac_drift import find_drift  # noqa: E402
from score_options import HEADER, OPTIONS, section, table_rows, totals, as_score  # noqa: E402

DEFAULT = os.path.join("labs", "work", "northstar-security-pack", "08-architecture-models")
FILE = "architecture_comparison.md"
SECTIONS = ["## Workload and constraints", "## Architecture models", "## Weighted comparison",
            "## Recommendation", "## Responsibility", "## OT and segmentation", "## IaC drift findings"]
TECHNICAL = ["Availability", "Resilience", "Proprietary vs open source", "Usability", "Responsibility",
             "Compute", "Power requirements", "Ease of recovery"]
BUSINESS = ["Data sovereignty", "Data classification", "Cost", "Ownership", "Environmental requirements",
            "Scalability", "Risk"]
MODEL_TERMS = [("on-premises", r"on-?premises"), ("public cloud", r"\bpublic\b"), ("private cloud", r"\bprivate\b"),
               ("hybrid", r"\bhybrid\b"), ("community cloud", r"\bcommunity\b"), ("multicloud", r"multi-?cloud"),
               ("serverless", r"serverless"), ("microservices", r"micro-?services"),
               ("IaC", r"\bIaC\b|infrastructure as code")]
FIX_WORDS = r"redeploy|revert|re-?apply|remove|delete|enable|re-?enable|restore|import|close|update the template|terminate|block"
DRIFT_LINKS = {  # resource -> (what the bullet must connect it to, pattern)
    "bucket-backup": ("immutability", r"immutab"),
    "db-starrewards": ("data sovereignty", r"sovereign"),
    "sg-web": ("attack surface", r"attack surface"),
    "log-flow": ("logging or the SIEM", r"\blog|SIEM"),
    "vm-tmp-debug": ("being unmanaged", r"unmanaged|not in (?:any|the) template|outside (?:the )?(?:IaC|template)"),
}


def words(text):
    return len(re.findall(r"[A-Za-z][A-Za-z'-]+", text))


def cmd_init(folder):
    os.makedirs(folder, exist_ok=True)
    dst = os.path.join(folder, FILE)
    if os.path.exists(dst):
        print(f"No changes  : {os.path.normpath(dst)} already exists (nothing overwritten).")
    else:
        shutil.copyfile(os.path.join(HERE, "architecture_comparison_template.md"), dst)
        print(f"CREATED     : {os.path.normpath(dst)}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Validate the Lab 8 architecture comparison.")
    ap.add_argument("folder", nargs="?", default=DEFAULT, help="lab folder (default: %(default)s)")
    ap.add_argument("--init", action="store_true", help="create the folder and the working copy from the template")
    args = ap.parse_args()
    if args.init:
        return cmd_init(args.folder)

    path = os.path.join(args.folder, FILE)
    exists = os.path.exists(path)
    text = open(path, encoding="utf-8").read() if exists else ""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)  # template guidance is not your answer
    results = []

    def check(name, ok, why=""):
        results.append((name, bool(ok), why))

    check(f"{FILE} exists", exists, f"run check_lab08.py --init, or check the folder path {args.folder}")
    for h in SECTIONS:
        check(f"section '{h[3:]}' present", h in text, "restore the heading from the template")
    check("no TODO placeholders remain", exists and "TODO" not in text,
          f"{text.count('TODO')} TODO(s) left" if exists else "file missing")

    # Workload
    wl = section(text, "## Workload and constraints")
    check("workload section names LEGACY01 and has 40+ words", "LEGACY01" in wl and words(wl) >= 40,
          f"{words(wl)} words")

    # Architecture models
    am = section(text, "## Architecture models")
    missing_opts = [o for o in ("Option A", "Option B", "Option C") if o not in am]
    check("architecture models section covers all three options", not missing_opts, ", ".join(missing_opts))
    for label, pattern in MODEL_TERMS:
        check(f"architecture models section explains '{label}'", re.search(pattern, am, re.I) is not None,
              "add it where it applies")

    # Weighted comparison
    rows = table_rows(text)
    names = [r["consideration"] for r in rows]
    expected = TECHNICAL + BUSINESS
    check("weighted comparison header row intact", HEADER in text, "copy the header row back from the template")
    missing = [c for c in expected if names.count(c) != 1]
    check("all 15 SY0-801 considerations listed exactly once", not missing,
          f"{len(missing)} consideration(s) missing or duplicated")
    extra = [n for n in names if n not in expected]
    check("no unknown rows in the weighted comparison", not extra, ", ".join(extra[:3]))
    wrong_type = [r["consideration"] for r in rows if r["consideration"] in expected and
                  r["type"] != ("technical" if r["consideration"] in TECHNICAL else "business")]
    check("each consideration has the correct type (technical | business)", rows and not wrong_type,
          ", ".join(wrong_type[:3]))
    bad_w = [r["consideration"] for r in rows if as_score(r["weight"]) is None]
    check("every weight is a whole number 1-5", rows and not bad_w, ", ".join(bad_w[:3]))
    bad_s = [r["consideration"] for r in rows if any(as_score(r[o]) is None for o in OPTIONS)]
    check("every option score is a whole number 1-5", rows and not bad_s, ", ".join(bad_s[:3]))
    weak = [r["consideration"] for r in rows if words(r["rationale"]) < 3]
    check("every row has a rationale of 3+ words", rows and not weak, ", ".join(weak[:3]))
    distinct = {as_score(r["weight"]) for r in rows} - {None}
    check("weights prioritise (at least 3 different weight values)", len(distinct) >= 3,
          f"{len(distinct)} distinct weight value(s)")

    # Recommendation
    rec = section(text, "## Recommendation")
    m = re.search(r"Recommended option:\s*Option ([ABC])\b", rec)
    check("recommendation states 'Recommended option: Option A|B|C'", m is not None, "keep the line and name one option")
    t = totals(rows)
    best = max(t.values()) if rows else None
    leaders = [o for o in OPTIONS if t[o] == best] if rows else []
    chosen = f"option_{m.group(1).lower()}" if m else None
    dev = re.search(r"^Deviation:(.*)$", rec, re.M)
    follows = chosen is not None and (chosen in leaders or (dev is not None and words(dev.group(1)) >= 15))
    check("recommendation follows the highest weighted total or records a 15+ word Deviation", follows,
          "re-run score_options.py and compare")
    check("recommendation has 60+ words", words(rec) >= 60, f"{words(rec)} words")
    check("recommendation names the residual risk accepted", re.search(r"residual risk", rec, re.I) is not None,
          "say which risk remains")

    # Responsibility
    resp = section(text, "## Responsibility")
    check("responsibility section splits provider and Northstar duties in 40+ words",
          words(resp) >= 40 and re.search(r"provider", resp, re.I) and "Northstar" in resp, f"{words(resp)} words")

    # OT and segmentation
    ot = section(text, "## OT and segmentation")
    check("OT section has 60+ words", words(ot) >= 60, f"{words(ot)} words")
    for label, pattern in [("an air gap", r"air[- ]?gap"), ("physical segmentation", r"physical segmentation"),
                           ("logical segmentation", r"logical segmentation"), ("ConveyTech", r"ConveyTech"),
                           ("the PLCs", r"\bPLCs?\b")]:
        check(f"OT section considers {label}", re.search(pattern, ot, re.I) is not None, "add it to the comparison")
    check("OT section ends with a 'Decision:' line", re.search(r"^Decision:\s*\S.{20,}$", ot, re.M) is not None,
          "write one line that starts 'Decision:'")

    # IaC drift findings
    drift = find_drift()
    ids = {d["id"] for d in drift}
    dsec = section(text, "## IaC drift findings")
    bullets = {}
    for ln in dsec.splitlines():
        if re.match(r"\s*[-*] ", ln):
            for did in re.findall(r"\bDR-\d\d\b", ln):
                bullets.setdefault(did, []).append(ln)
    missing_ids = sorted(ids - set(bullets))
    check(f"all {len(ids)} drift IDs from iac_drift.py explained as bullets", not missing_ids,
          f"{len(missing_ids)} drift ID(s) not explained")
    unknown = sorted(set(re.findall(r"\bDR-\d\d\b", dsec)) - ids)
    check("drift section cites only real drift IDs", not unknown, ", ".join(unknown))
    no_fix = sorted(d for d in ids & set(bullets) if not re.search(FIX_WORDS, " ".join(bullets[d]), re.I))
    check("every drift bullet states a fix", not no_fix and not missing_ids, ", ".join(no_fix))
    for d in drift:
        label, pattern = DRIFT_LINKS.get(d["resource"], (None, None))
        if label is None:
            continue
        line = " ".join(bullets.get(d["id"], []))
        check(f"{d['id']} is explained in terms of {label}", re.search(pattern, line, re.I) is not None,
              "explain why this drift matters")

    fails = 0
    for name, ok, why in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok or not why else f"  -> {why}"))
        fails += 0 if ok else 1
    if rows:
        print("Weighted totals: " + ", ".join(f"{o.replace('option_', 'Option ').title()}={t[o]}" for o in OPTIONS))
    print(f"RESULT: {'PASS' if fails == 0 else 'FAIL'} - {fails} failure(s) in {len(results)} checks")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
