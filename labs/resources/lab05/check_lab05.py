#!/usr/bin/env python3
"""Validate the Lab 5 attack surface register (05-attack-surface/).

Run from the repository root. Standard library only. Deterministic.

  python labs/resources/lab05/check_lab05.py
  python labs/resources/lab05/check_lab05.py path/to/05-attack-surface
  python labs/resources/lab05/check_lab05.py --pack labs/work/northstar-security-pack

Checks attack_surface_register.csv (header, every observation once, SY0-801 2.4
categories that fit the evidence, exposure, risk arithmetic, owners, actions)
and surface_summary.md (top five consistent with the register, patterns and
links to the Lab 4 threat profile). Failures name the observation and the
problem without giving the expected value. Exit code 0 = PASS, 1 = FAIL.
"""
import argparse
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PACK = os.path.join("labs", "work", "northstar-security-pack")
FOLDER = "05-attack-surface"
LAB = 5
COLUMNS = ["obs_id", "asset", "category", "exposure", "likelihood", "impact", "risk", "owner", "action"]
CATEGORIES = {"unsupported-product", "unpatched-system", "obsolete-system", "unmanaged-system", "ports-and-services",
              "race-condition", "malicious-update", "hardcoded-secrets", "unsafe-exception-handling", "os-based",
              "virtualization", "zero-day", "cryptographic", "unmanaged-stale-credentials", "rogue-device",
              "shadow-it", "wireless-low-powered", "llm", "identity-provider", "mobile-device", "misconfiguration",
              "public-repository", "public-object-storage"}
# Categories that fit each observation's evidence (more than one where the evidence supports both).
FIT = {"OBS-01": {"unsupported-product"}, "OBS-02": {"unpatched-system"}, "OBS-03": {"obsolete-system"},
       "OBS-04": {"unmanaged-system"}, "OBS-05": {"ports-and-services", "misconfiguration"},
       "OBS-06": {"race-condition"}, "OBS-07": {"malicious-update"}, "OBS-08": {"hardcoded-secrets"},
       "OBS-09": {"unsafe-exception-handling"}, "OBS-10": {"os-based"}, "OBS-11": {"virtualization"},
       "OBS-12": {"zero-day"}, "OBS-13": {"cryptographic"}, "OBS-14": {"unmanaged-stale-credentials"},
       "OBS-15": {"rogue-device"}, "OBS-16": {"shadow-it"}, "OBS-17": {"wireless-low-powered"},
       "OBS-18": {"llm"}, "OBS-19": {"identity-provider", "misconfiguration"}, "OBS-20": {"mobile-device"},
       "OBS-21": {"misconfiguration"}, "OBS-22": {"public-repository", "hardcoded-secrets"},
       "OBS-23": {"public-object-storage", "misconfiguration"}}
EXPOSURES = {"internet", "internal", "third-party", "physical", "wireless"}
EXPOSURE_FIT = {"OBS-09": {"internet"}, "OBS-12": {"internet"}, "OBS-22": {"internet"}, "OBS-23": {"internet"},
                "OBS-17": {"wireless"}}
OWNERS = {"hannah lee", "vikram nair", "jason tan", "farah aziz", "daniel wong", "kumar selvam",
          "mei ling goh", "rachel ong", "ahmad ismail", "siti rahman", "owner_to_confirm"}
SUMMARY_SECTIONS = ["## Top five exposures", "## Patterns", "## Links to the threat profile"]


def norm(v):
    return re.sub(r"[\s_/]+", "-", (v or "").strip().lower()).strip("-")


def words(s):
    return len(re.findall(r"[A-Za-z]{2,}", s or ""))


def section(text, heading):
    if heading not in text:
        return ""
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def main():
    ap = argparse.ArgumentParser(description="Validate the Lab 5 attack surface register.")
    ap.add_argument("folder", nargs="?", help=f"lab folder (default: <pack>/{FOLDER})")
    ap.add_argument("--pack", default=DEFAULT_PACK, help="pack folder (default: %(default)s)")
    args = ap.parse_args()
    folder = args.folder or os.path.join(args.pack, FOLDER)
    results = []

    def check(name, ok, why=""):
        results.append((name, bool(ok), why))

    with open(os.path.join(HERE, "discovery_export.json"), encoding="utf-8") as fh:
        obs_ids = [o["id"] for o in json.load(fh)["observations"]]

    reg = os.path.join(folder, "attack_surface_register.csv")
    rows, header = [], []
    if os.path.isfile(reg):
        with open(reg, encoding="utf-8-sig", newline="") as fh:
            reader = csv.reader(fh)
            header = [h.strip() for h in next(reader, [])]
            rows = [dict(zip(header, [c.strip() for c in r])) for r in reader if any(c.strip() for c in r)]
    check("attack_surface_register.csv exists", os.path.isfile(reg), f"not found in {folder} - run surface_scan.py init")
    check("register header matches the template", header == COLUMNS, "restore: " + ",".join(COLUMNS))

    ids = [r.get("obs_id", "") for r in rows]
    missing = [o for o in obs_ids if o not in ids]
    extra = sorted({i for i in ids if i not in obs_ids})
    check(f"all {len(obs_ids)} observations present", rows and not missing, ", ".join(missing[:6]))
    check("no duplicate or unknown observation IDs", rows and len(ids) == len(set(ids)) and not extra,
          ", ".join(extra[:6]) or "duplicate obs_id")

    blank = [r["obs_id"] for r in rows if any(not r.get(c) for c in COLUMNS)]
    check("no blank cells", rows and not blank, ", ".join(blank[:6]))

    bad_vocab = [r["obs_id"] for r in rows if norm(r.get("category")) not in CATEGORIES]
    check("category uses the SY0-801 2.4 values", rows and not bad_vocab, ", ".join(bad_vocab[:6]))
    misfit = [r["obs_id"] for r in rows if r.get("obs_id") in FIT and norm(r.get("category")) in CATEGORIES
              and norm(r.get("category")) not in FIT[r["obs_id"]]]
    check("category fits the evidence for every observation", rows and not misfit,
          "re-read the evidence for: " + ", ".join(misfit))
    cats = {norm(r.get("category")) for r in rows} & CATEGORIES
    check("at least 20 different categories used", len(cats) >= 20, f"{len(cats)} found")

    bad_exp = [r["obs_id"] for r in rows if norm(r.get("exposure")) not in EXPOSURES]
    check("exposure uses the allowed values", rows and not bad_exp, ", ".join(bad_exp[:6]))
    exp_misfit = [r["obs_id"] for r in rows if r.get("obs_id") in EXPOSURE_FIT
                  and norm(r.get("exposure")) in EXPOSURES and norm(r.get("exposure")) not in EXPOSURE_FIT[r["obs_id"]]]
    check("exposure fits the evidence where the evidence states it", rows and not exp_misfit, ", ".join(exp_misfit))

    arith, risks = [], {}
    for r in rows:
        try:
            lk, im, rs = int(r.get("likelihood")), int(r.get("impact")), int(r.get("risk"))
            if not (1 <= lk <= 5 and 1 <= im <= 5) or rs != lk * im:
                arith.append(r["obs_id"])
            risks[r["obs_id"]] = rs
        except (TypeError, ValueError):
            arith.append(r.get("obs_id", "?"))
    check("likelihood and impact are 1-5 and risk = likelihood x impact", rows and not arith, ", ".join(arith[:6]))
    spread = len(set(risks.values()))
    check("risk scores are differentiated (at least 5 distinct values)", spread >= 5, f"{spread} distinct")

    bad_owner = [r["obs_id"] for r in rows if (r.get("owner") or "").strip().lower() not in OWNERS]
    check("owner is a named role-holder from the brief or OWNER_TO_CONFIRM", rows and not bad_owner,
          ", ".join(bad_owner[:6]))
    thin = [r["obs_id"] for r in rows if words(r.get("action")) < 5]
    check("every action is a specific step of 5+ words", rows and not thin, ", ".join(thin[:6]))

    # --- summary
    sp = os.path.join(folder, "surface_summary.md")
    text = open(sp, encoding="utf-8").read() if os.path.isfile(sp) else ""
    check("surface_summary.md exists", os.path.isfile(sp), "run surface_scan.py init")
    for h in SUMMARY_SECTIONS:
        check(f"summary section '{h[3:]}' present", h in text, "restore the heading")
    check("summary has no TODO placeholders", text and "TODO" not in text, f"{text.count('TODO')} TODO(s) left")
    top = [ln for ln in section(text, "## Top five exposures").splitlines() if re.match(r"\s*[1-5]\. ", ln)]
    cited = [re.findall(r"OBS-\d\d", t) for t in top]
    check("top five: five numbered items, each citing an observation", len(top) >= 5 and all(cited),
          f"{len(top)} item(s)")
    ranked = sorted(risks.values(), reverse=True)
    fifth = ranked[4] if len(ranked) >= 5 else None
    check("top five are the highest-risk rows in your register",
          fifth is not None and len(top) >= 5 and all(c and risks.get(c[0], -1) >= fifth for c in cited),
          "run surface_scan.py stats and follow your own ranking")
    check("patterns section has at least 60 words", words(section(text, "## Patterns")) >= 60,
          f"{words(section(text, '## Patterns'))} words")
    links = re.findall(r"\b[AVS]-\d\d\b", section(text, "## Links to the threat profile"))
    check("links cite at least two Lab 4 actor, vector or scenario IDs", len(set(links)) >= 2,
          f"{len(set(links))} found")

    readme = os.path.join(os.path.dirname(os.path.abspath(folder)), "README.md")
    if os.path.isfile(readme) and "<!-- INDEX:START -->" in open(readme, encoding="utf-8").read():
        idx = open(readme, encoding="utf-8").read()
        check(f"pack README index has a row for Lab {LAB}",
              re.search(rf"^\|\s*{LAB}\s*\|\s*{FOLDER}\s*\|", idx, re.M), "run pack_index.py add")

    fails = 0
    for name, ok, why in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok or not why else f"  -> {why}"))
        fails += 0 if ok else 1
    print(f"RESULT: {'PASS' if fails == 0 else 'FAIL'} - {fails} failure(s) in {len(results)} checks")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
