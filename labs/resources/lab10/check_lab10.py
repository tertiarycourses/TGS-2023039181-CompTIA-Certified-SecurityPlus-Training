#!/usr/bin/env python3
"""Validate the Lab 10 data protection and resilience folder (10-data-protection-resilience).

Run from the repository root. Standard library only. Deterministic. Fictional data.

  python labs/resources/lab10/check_lab10.py --init
      Creates labs/work/northstar-security-pack/10-data-protection-resilience/ with
      working copies of data_classification.csv and recovery_plan.md from the templates.
      Never overwrites an existing file.

  python labs/resources/lab10/check_lab10.py [FOLDER]
      Validates FOLDER/data_classification.csv and FOLDER/recovery_plan.md
      (default FOLDER: labs/work/northstar-security-pack/10-data-protection-resilience).

Checks the classification register (vocabularies, roles, retention and the facts the
brief and data_inventory.csv state), then the recovery plan: RTO/RPO against
business_impact.csv, the backup strategy, every gap from backup_report.py, the restore
test plan, site and redundancy choices and recovery metrics. Each failure is named
without revealing the expected value. Exit code 0 = PASS, 1 = FAIL.
"""
import argparse
import csv
import os
import re
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from backup_report import analyse, read  # noqa: E402

DEFAULT = os.path.join("labs", "work", "northstar-security-pack", "10-data-protection-resilience")
CLASS, PLAN = "data_classification.csv", "recovery_plan.md"
COLS = ["dataset_id", "dataset", "data_type", "classification", "critical", "states", "protection_methods",
        "owner", "custodian", "compliance", "retention", "disposal"]
LABELS = ["Public", "Sensitive", "Confidential", "Restricted"]
STATES = {"at-rest", "in-transit", "in-use"}
METHODS = {"encryption", "hashing", "tokenization", "masking", "filtering", "deidentification", "obfuscation",
           "data-transpose"}
COMPLIANCE = {"standards", "personal-information", "health", "financial", "child-minor", "intellectual-property",
              "legal", "none"}
ROLES = ["CISO", "CIO", "IT Infrastructure Manager", "Security Operations Lead", "E-commerce Product Owner",
         "Warehouse Operations Manager", "Data Protection Officer", "DPO", "Head of Procurement",
         "Head of Internal Audit", "HR Director", "OWNER_TO_CONFIRM"]
PEOPLE = ["Hannah Lee", "Vikram Nair", "Jason Tan", "Farah Aziz", "Daniel Wong", "Kumar Selvam", "Mei Ling Goh",
          "Rachel Ong", "Ahmad Ismail", "Siti Rahman"]
PLAN_SECTIONS = ["## Recovery targets", "## Backup strategy", "## Gap findings", "## Restore test plan",
                 "## Site and redundancy", "## Metrics and capacity"]
TARGET_COLS = ["service_id", "service", "tier", "rto_hours", "rpo_hours", "justification"]
TEST_COLS = ["test_id", "system", "test_type", "frequency", "success_criteria", "owner"]
TEST_TYPES = {"restoration", "failover", "simulation", "parallel-processing"}


def items(value):
    return [v.strip() for v in value.split(";") if v.strip()]


def words(text):
    return len(re.findall(r"[A-Za-z][A-Za-z'-]+", text))


def section(text, heading):
    if heading not in text:
        return ""
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def md_table(body, cols):
    header = "| " + " | ".join(cols) + " |"
    rows = []
    for ln in body.splitlines():
        s = ln.strip()
        if not s.startswith("|") or s == header:
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if set(cells[0]) <= set("-: "):
            continue
        rows.append(dict(zip(cols, cells + [""] * (len(cols) - len(cells)))))
    return header in body, rows


def number(value):
    try:
        return float(value)
    except ValueError:
        return None


def cmd_init(folder):
    os.makedirs(folder, exist_ok=True)
    for src, dst in (("data_classification_template.csv", CLASS), ("recovery_plan_template.md", PLAN)):
        target = os.path.join(folder, dst)
        if os.path.exists(target):
            print(f"No changes  : {os.path.normpath(target)} already exists (nothing overwritten).")
        else:
            shutil.copyfile(os.path.join(HERE, src), target)
            print(f"CREATED     : {os.path.normpath(target)}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Validate the Lab 10 classification register and recovery plan.")
    ap.add_argument("folder", nargs="?", default=DEFAULT, help="lab folder (default: %(default)s)")
    ap.add_argument("--init", action="store_true", help="create the folder and working copies from the templates")
    args = ap.parse_args()
    if args.init:
        return cmd_init(args.folder)

    results = []

    def check(name, ok, why=""):
        results.append((name, bool(ok), why))

    # ------------------------------------------------------------ classification register
    cpath = os.path.join(args.folder, CLASS)
    have_c = os.path.exists(cpath)
    header, rows = [], []
    if have_c:
        with open(cpath, encoding="utf-8-sig", newline="") as fh:
            raw = [r for r in csv.reader(fh) if any(c.strip() for c in r)]
        if raw:
            header = [c.strip() for c in raw[0]]
            rows = [dict(zip(COLS, [c.strip() for c in r] + [""] * (len(COLS) - len(r)))) for r in raw[1:]]
    inv_ids = [r["dataset_id"] for r in read("data_inventory.csv")]
    ds = {r["dataset_id"]: r for r in rows}
    check(f"{CLASS} exists", have_c, "run check_lab10.py --init, or check the folder path")
    check("register header has the 12 columns in order", header == COLS, "copy the header from the template")
    missing = [i for i in inv_ids if i not in ds]
    check(f"all {len(inv_ids)} data sets present (DS-01 to DS-{len(inv_ids):02d})", have_c and not missing
          and len(rows) == len(inv_ids), f"{len(missing)} missing, {len(rows)} row(s)")
    blank = [r["dataset_id"] for r in rows if any(not r[c] or "TODO" in r[c] for c in COLS)]
    check("no blank cells or TODO text in the register", have_c and not blank, ", ".join(blank[:4]))

    def vocab(name, test):
        bad = [r["dataset_id"] for r in rows if not test(r)]
        check(name, rows and not bad, ", ".join(bad[:4]))

    vocab("data_type is structured or unstructured", lambda r: r["data_type"] in ("structured", "unstructured"))
    vocab("classification uses Northstar's labels (Public | Sensitive | Confidential | Restricted)",
          lambda r: r["classification"] in LABELS)
    vocab("critical is yes or no", lambda r: r["critical"] in ("yes", "no"))
    vocab("states use at-rest, in-transit, in-use", lambda r: items(r["states"]) and set(items(r["states"])) <= STATES)
    vocab("protection_methods use the eight SY0-801 methods",
          lambda r: items(r["protection_methods"]) and set(items(r["protection_methods"])) <= METHODS)
    vocab("compliance uses the allowed categories ('none' alone)",
          lambda r: items(r["compliance"]) and set(items(r["compliance"])) <= COMPLIANCE
          and ("none" not in items(r["compliance"]) or items(r["compliance"]) == ["none"]))
    vocab("owner is a role title from the brief or OWNER_TO_CONFIRM",
          lambda r: any(role.lower() in r["owner"].lower() for role in ROLES))
    vocab("owner and custodian are different", lambda r: r["owner"] and r["owner"].lower() != r["custodian"].lower())
    vocab("retention states a period (a number) or 'until ...'",
          lambda r: re.search(r"\d|\buntil\b", r["retention"], re.I) is not None)
    vocab("disposal names a method in 2+ words", lambda r: words(r["disposal"]) >= 2)

    def fact(name, dsid, test):
        r = ds.get(dsid)
        check(name, r is not None and test(r), "re-read data_inventory.csv and classification_scheme.md")

    def has(r, col, *vals):
        return all(v in items(r[col]) for v in vals)

    fact("DS-01 cardholder tokens: label, tokenization and payment compliance", "DS-01",
         lambda r: r["classification"] == "Restricted" and has(r, "protection_methods", "tokenization")
         and has(r, "compliance", "standards", "financial"))
    fact("DS-02 customer accounts: label, encryption and personal and minor data", "DS-02",
         lambda r: r["classification"] in ("Confidential", "Restricted") and has(r, "protection_methods", "encryption")
         and has(r, "compliance", "personal-information", "child-minor"))
    fact("DS-02 customer accounts: availability criticality recorded", "DS-02", lambda r: r["critical"] == "yes")
    fact("DS-03 employee records: label, methods and all three compliance types", "DS-03",
         lambda r: r["classification"] == "Restricted" and has(r, "protection_methods", "encryption", "masking")
         and has(r, "compliance", "personal-information", "financial", "health"))
    fact("DS-04 supplier and pricing data: label and IP compliance", "DS-04",
         lambda r: r["classification"] in ("Confidential", "Restricted") and has(r, "compliance", "intellectual-property"))
    fact("DS-05 CCTV: data type, personal data and the brief's retention", "DS-05",
         lambda r: r["data_type"] == "unstructured" and has(r, "compliance", "personal-information")
         and re.search(r"\b30\b", r["retention"]) is not None)
    fact("DS-06 backups: inherited label and criticality", "DS-06",
         lambda r: r["classification"] == "Restricted" and r["critical"] == "yes" and has(r, "protection_methods", "encryption"))
    fact("DS-07 product catalogue: label", "DS-07", lambda r: r["classification"] == "Public")
    fact("DS-08 StarHelp chats: data type, method before sharing and personal data", "DS-08",
         lambda r: r["data_type"] == "unstructured" and has(r, "protection_methods", "filtering")
         and has(r, "compliance", "personal-information"))
    fact("DS-09 contracts and legal files: compliance and legal hold retention", "DS-09",
         lambda r: has(r, "compliance", "legal") and re.search(r"hold", r["retention"], re.I) is not None)
    vocab("every Confidential or Restricted data set is encrypted",
          lambda r: r["classification"] not in ("Confidential", "Restricted") or "encryption" in items(r["protection_methods"]))
    vocab("every data set records the at-rest state", lambda r: "at-rest" in items(r["states"]))

    # ------------------------------------------------------------ recovery plan
    ppath = os.path.join(args.folder, PLAN)
    have_p = os.path.exists(ppath)
    text = open(ppath, encoding="utf-8").read() if have_p else ""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)  # template guidance is not your answer
    check(f"{PLAN} exists", have_p, "run check_lab10.py --init")
    for h in PLAN_SECTIONS:
        check(f"plan section '{h[3:]}' present", h in text, "restore the heading from the template")
    check("no TODO placeholders remain in the plan", have_p and "TODO" not in text,
          f"{text.count('TODO')} TODO(s) left" if have_p else "file missing")

    services = {s["service_id"]: s for s in read("business_impact.csv")}
    ok_hdr, targets = md_table(section(text, "## Recovery targets"), TARGET_COLS)
    tgt = {t["service_id"]: t for t in targets}
    check("recovery targets header row intact", ok_hdr, "copy the header row back from the template")
    missing = [s for s in services if s not in tgt]
    check(f"recovery targets cover all {len(services)} services", have_p and not missing, f"{len(missing)} missing")
    nonnum = [t["service_id"] for t in targets if number(t["rto_hours"]) is None or number(t["rpo_hours"]) is None]
    check("rto_hours and rpo_hours are numbers", targets and not nonnum, ", ".join(nonnum[:4]))
    bad_rto = [s for s, t in tgt.items() if s in services and (number(t["rto_hours"]) is None or not
               (0 < number(t["rto_hours"]) < float(services[s]["max_tolerable_downtime_h"])))]
    check("every RTO is above zero and shorter than the maximum tolerable downtime", targets and not bad_rto,
          ", ".join(bad_rto[:4]))
    bad_rpo = [s for s, t in tgt.items() if s in services and (number(t["rpo_hours"]) is None or not
               (0 <= number(t["rpo_hours"]) <= float(services[s]["max_tolerable_data_loss_h"])))]
    check("every RPO is within the maximum tolerable data loss", targets and not bad_rpo, ", ".join(bad_rpo[:4]))
    check("tier is 1, 2 or 3", targets and all(t["tier"] in ("1", "2", "3") for t in targets), "use 1, 2 or 3")
    short_mtd = [s for s, v in services.items() if float(v["max_tolerable_downtime_h"]) <= 4]
    check("services that tolerate 4 hours or less of downtime are tier 1",
          targets and all(tgt.get(s, {}).get("tier") == "1" for s in short_mtd), "compare tiers with business_impact.csv")
    check("every target has a justification of 5+ words", targets and all(words(t["justification"]) >= 5 for t in targets),
          "explain each target")

    bs = section(text, "## Backup strategy")
    for label, pattern in [("the 3-2-1 rule", r"3-2-1"), ("immutability", r"immutab"), ("retention", r"retention"),
                           ("backup scope", r"\bscope\b"), ("an offsite copy", r"off-?site|air[- ]?gap|offline")]:
        check(f"backup strategy covers {label}", re.search(pattern, bs, re.I) is not None, "add it")
    check("backup strategy has 60+ words", words(bs) >= 60, f"{words(bs)} words")

    _, gaps = analyse()
    gids = {g["id"] for g in gaps}
    gsec = section(text, "## Gap findings")
    gb = {}
    for ln in gsec.splitlines():
        if re.match(r"\s*[-*] ", ln):
            for gid in re.findall(r"\bBG-\d\d\b", ln):
                gb.setdefault(gid, []).append(ln)
    miss = sorted(gids - set(gb))
    check(f"all {len(gids)} gap IDs from backup_report.py addressed as bullets", have_p and not miss,
          f"{len(miss)} gap ID(s) not addressed")
    unknown = sorted(set(re.findall(r"\bBG-\d\d\b", gsec)) - gids)
    check("gap findings cite only real gap IDs", not unknown, ", ".join(unknown))
    names = ROLES + PEOPLE
    no_owner = sorted(g for g in gids & set(gb) if not any(n.lower() in " ".join(gb[g]).lower() for n in names))
    check("every gap bullet names an owner from the brief or OWNER_TO_CONFIRM", gb and not no_owner and not miss,
          ", ".join(no_owner))

    ok_thdr, tests = md_table(section(text, "## Restore test plan"), TEST_COLS)
    check("restore test plan header row intact", ok_thdr, "copy the header row back from the template")
    check("restore test plan has at least 5 tests", len(tests) >= 5, f"{len(tests)} test(s)")
    check("every test_type is restoration, failover, simulation or parallel-processing",
          tests and all(t["test_type"] in TEST_TYPES for t in tests), "use the allowed test types")
    restored = {t["system"] for t in tests if t["test_type"] == "restoration"}
    check("restoration tests cover ERPDB01 and the customer database (db-starrewards)",
          any("ERPDB01" in s for s in restored) and any("db-starrewards" in s for s in restored),
          "add the missing restoration test")
    types = {t["test_type"] for t in tests}
    check("plan includes failover, simulation and parallel-processing tests",
          {"failover", "simulation", "parallel-processing"} <= types, "add the missing test type")
    check("every success criterion is measurable (contains a number)",
          tests and all(re.search(r"\d", t["success_criteria"]) for t in tests), "add a time, count or target")
    check("every test has an owner", tests and all(t["owner"] for t in tests), "name an owner")

    sr = section(text, "## Site and redundancy")
    for label, pattern in [("a recovery site type", r"\b(?:hot|warm|cold) site"), ("a UPS", r"\bUPS\b|uninterruptible"),
                           ("a generator", r"generator"), ("load balancing or autoscaling", r"load balanc|autoscal")]:
        check(f"site and redundancy covers {label}", re.search(pattern, sr, re.I) is not None, "add it")
    check("site and redundancy has 60+ words", words(sr) >= 60, f"{words(sr)} words")
    mc = section(text, "## Metrics and capacity")
    for label, pattern in [("MTTR", r"\bMTTR\b"), ("MTBF", r"\bMTBF\b"), ("capacity planning", r"[Cc]apacity")]:
        check(f"metrics section covers {label}", re.search(pattern, mc) is not None, "add it")
    check("metrics section has 40+ words", words(mc) >= 40, f"{words(mc)} words")

    fails = 0
    for name, ok, why in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok or not why else f"  -> {why}"))
        fails += 0 if ok else 1
    print(f"RESULT: {'PASS' if fails == 0 else 'FAIL'} - {fails} failure(s) in {len(results)} checks")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
