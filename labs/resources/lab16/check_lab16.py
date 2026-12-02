#!/usr/bin/env python3
"""Validate Lab 16 - vendor registry, vendor assessment, compliance map and rules of engagement.

SYNTHETIC course material. Standard library only. Deterministic. Read-only.
Run from the repository root:

  python labs/resources/lab16/check_lab16.py
  python labs/resources/lab16/check_lab16.py --pack labs/work/northstar-security-pack

Checks 16-third-party-compliance/vendor_registry.csv, vendor_assessment.md,
compliance_map.csv and rules_of_engagement.md, plus the Lab 16 row in README.md.
Each failure is named without giving away the value it expects.
Exit code 0 = PASS, 1 = FAIL.
"""
import argparse
import csv
import datetime
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = "16-third-party-compliance"
PEOPLE = {"Hannah Lee", "Vikram Nair", "Jason Tan", "Farah Aziz", "Daniel Wong", "Kumar Selvam",
          "Mei Ling Goh", "Rachel Ong", "Ahmad Ismail", "Siti Rahman", "OWNER_TO_CONFIRM"}
VENDORS = ["PayLink Asia", "ConveyTech Automation", "Lumen AI", "SwiftShip Couriers", "ManagedSOC Partners"]
REG_HEADER = ["vendor", "service", "business_owner", "data_access", "criticality", "agreements", "right_to_audit",
              "attestation", "sla_status", "data_role", "next_review"]
REG_VOCAB = {"criticality": {"critical", "high", "medium", "low"}, "right_to_audit": {"yes", "no", "unknown"},
             "sla_status": {"met", "breached", "no-sla"}, "data_role": {"processor", "controller", "not-applicable"}}
MAP_HEADER = ["obligation_id", "framework", "obligation", "northstar_control", "evidence_ref", "status", "owner", "gap_action"]
STATUSES = {"met", "partial", "not-met", "not-assessed"}
# Obligations the scenario brief shows cannot yet be fully met
NOT_MET_BY_BRIEF = ["PCI-02", "PCI-03", "PCI-05", "PCI-06", "SG-01", "SG-03"]
VA_HEADINGS = ["## Scope and access", "## Due diligence findings", "## Agreement gaps",
               "## Service-level monitoring", "## Rating and recommendation"]
ROE_HEADINGS = ["## Purpose and authorisation", "## Scope and targets", "## Out of scope and safety limits",
                "## Test type and approach", "## Timing and communication", "## Data handling and reporting"]
PACK_REF = re.compile(r"\b(0[1-9]|1[0-5])-[a-z0-9-]+/[\w.-]+")
RES_REF = re.compile(r"labs/resources/lab\d\d/[\w.-]+|scenario_brief")


class Checker:
    def __init__(self):
        self.n, self.failures = 0, []

    def check(self, ok, label):
        self.n += 1
        print(("PASS  " if ok else "FAIL  ") + label)
        if not ok:
            self.failures.append(label)
        return ok

    def warn(self, msg):
        print("WARN  " + msg)


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        r = csv.DictReader(fh)
        return r.fieldnames or [], [{k: (v or "").strip() for k, v in row.items() if k} for row in r]


def sections(text):
    out, current = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            current = line.strip()
            out[current] = []
        elif current:
            out[current].append(line)
    return {k: "\n".join(v) for k, v in out.items()}


def words(text):
    return len(re.findall(r"[A-Za-z0-9$%.,/-]+", re.sub(r"\(.*?\)", "", text))) if text else 0


def has(text, pattern):
    return re.search(pattern, text or "", re.I) is not None


def is_date(s):
    try:
        datetime.date.fromisoformat(s)
        return True
    except ValueError:
        return False


def split_set(v):
    return {x.strip().upper() for x in v.split(";") if x.strip()}


def check_registry(c, folder):
    path = folder / "vendor_registry.csv"
    if not c.check(path.is_file(), "vendor_registry.csv exists in 16-third-party-compliance"):
        return
    header, rows = read_csv(path)
    if not c.check(header == REG_HEADER, "vendor_registry.csv header matches the template"):
        return
    by = {r["vendor"]: r for r in rows}
    c.check(all(v in by for v in VENDORS), "all five vendors from the brief are registered")
    blanks = [f"{r['vendor']}.{k}" for r in rows for k in REG_HEADER if not r.get(k)]
    c.check(not blanks, "no blank cells in the registry" + (f" (first: {blanks[0]})" if blanks else ""))
    bad = [f"{r['vendor']}.{k}" for r in rows for k, vocab in REG_VOCAB.items() if r.get(k) not in vocab]
    c.check(not bad, "criticality, right_to_audit, sla_status and data_role use the allowed values" + (f" (check {bad[0]})" if bad else ""))
    c.check(all(r["business_owner"] in PEOPLE for r in rows), "every business_owner is a named person from the brief or OWNER_TO_CONFIRM")
    c.check(all(is_date(r["next_review"]) for r in rows), "next_review is a YYYY-MM-DD date for every vendor")
    contracts = {r["vendor"]: r for r in read_csv(HERE / "vendor_contracts.csv")[1]}
    mism = [v for v in VENDORS if v in by and split_set(by[v]["agreements"]) != split_set(contracts[v]["agreements"])]
    c.check(not mism, "agreements match the contract register for every vendor" + (f" (check {', '.join(mism)})" if mism else ""))
    audit_ok = all(v in by and by[v]["right_to_audit"] == contracts[v]["right_to_audit"] for v in VENDORS)
    c.check(audit_ok, "right_to_audit matches the contract register for every vendor")
    g = lambda v, k: by.get(v, {}).get(k, "")
    c.check(g("ConveyTech Automation", "sla_status") == "no-sla" and g("ConveyTech Automation", "criticality") in {"critical", "high"},
            "ConveyTech's SLA status and criticality reflect its contract and its access")
    c.check(g("ManagedSOC Partners", "sla_status") == "breached" and g("PayLink Asia", "sla_status") == "met"
            and g("Lumen AI", "sla_status") == "met" and g("SwiftShip Couriers", "sla_status") == "met",
            "sla_status agrees with the output of sla_monitor.py")
    c.check(g("Lumen AI", "data_role") == "processor" and g("SwiftShip Couriers", "data_role") == "processor",
            "data_role reflects who processes customer data on Northstar's instructions")


def check_assessment(c, folder, pack):
    path = folder / "vendor_assessment.md"
    if not c.check(path.is_file(), "vendor_assessment.md exists in 16-third-party-compliance"):
        return
    text = path.read_text(encoding="utf-8")
    sec = sections(text)
    for h in VA_HEADINGS:
        c.check(h in sec and words(sec[h]) >= 40, f"vendor_assessment.md section '{h[3:]}' is present with at least 40 words")
    dd = sec.get("## Due diligence findings", "")
    c.check(has(dd, r"shared") and has(dd, r"\bMFA\b|multi-factor"), "due diligence findings cover the questionnaire's credential and MFA answers")
    ag = sec.get("## Agreement gaps", "")
    c.check(has(ag, r"right to audit|right-to-audit") and has(ag, r"\bSLA\b") and has(ag, r"breach notif|notification"),
            "agreement gaps cover audit rights, service levels and breach notification")
    c.check(has(sec.get("## Service-level monitoring", ""), r"no SLA|not measured|cannot be measured"),
            "service-level monitoring states what the contract allows Northstar to measure")
    rr = sec.get("## Rating and recommendation", "")
    m = re.search(r"Overall rating:\s*\**\s*(Critical|High|Medium|Low)\b", rr)
    c.check(m is not None and m.group(1) in {"Critical", "High"}, "the overall rating is consistent with the findings")
    c.check(has(rr, r"named|individual"), "the recommendation says how vendor access must change")
    c.check("14-incident-response" in text, "the assessment cites the Lab 14 incident evidence folder")
    if not (pack / "14-incident-response").is_dir():
        c.warn("14-incident-response/ is not in the pack - record it as a gap or rebuild Lab 14")


def check_map(c, folder, pack):
    path = folder / "compliance_map.csv"
    if not c.check(path.is_file(), "compliance_map.csv exists in 16-third-party-compliance"):
        return
    header, rows = read_csv(path)
    if not c.check(header == MAP_HEADER, "compliance_map.csv header matches the template"):
        return
    obligations = {r["obligation_id"]: r for r in read_csv(HERE / "obligations.csv")[1]}
    by = {r["obligation_id"]: r for r in rows}
    c.check(all(o in by for o in obligations), "every obligation in obligations.csv is mapped")
    c.check(all(by[o]["framework"] == obligations[o]["framework"] for o in obligations if o in by), "framework matches obligations.csv")
    c.check(all(r["status"] in STATUSES for r in rows), "status uses met | partial | not-met | not-assessed")
    c.check(all(r["owner"] in PEOPLE for r in rows), "every owner is a named person from the brief or OWNER_TO_CONFIRM")
    c.check(all(len(r["northstar_control"]) >= 10 for r in rows), "every obligation names the Northstar control (or its absence)")
    c.check(all(r["evidence_ref"] for r in rows if r["status"] == "met"), "every row marked met cites evidence")
    c.check(all(len(r["gap_action"]) >= 15 for r in rows if r["status"] in {"partial", "not-met", "not-assessed"}),
            "every partial, not-met or not-assessed row has a gap action")
    for oid in NOT_MET_BY_BRIEF:
        c.check(by.get(oid, {}).get("status") in {"partial", "not-met", "not-assessed"}, f"{oid}: status is supported by the scenario brief")
    refs = [r for r in rows if PACK_REF.search(r["evidence_ref"]) or RES_REF.search(r["evidence_ref"])]
    c.check(len(refs) >= 5, "at least five rows cite evidence as a pack folder/file, a lab resource or the scenario brief")
    for r in rows:
        for m in PACK_REF.finditer(r["evidence_ref"]):
            if not (pack / m.group(0)).exists():
                c.warn(f"{r['obligation_id']}: cited evidence {m.group(0)} is not in the pack yet")


def check_roe(c, folder):
    path = folder / "rules_of_engagement.md"
    if not c.check(path.is_file(), "rules_of_engagement.md exists in 16-third-party-compliance"):
        return
    text = path.read_text(encoding="utf-8")
    sec = sections(text)
    for h in ROE_HEADINGS:
        c.check(h in sec and words(sec[h]) >= 30, f"rules_of_engagement.md section '{h[3:]}' is present with at least 30 words")
    c.check(has(sec.get("## Test type and approach", ""), r"partially known environment"), "the test type names the environment knowledge level")
    c.check(has(sec.get("## Test type and approach", ""), r"passive") and has(sec.get("## Test type and approach", ""), r"active"),
            "the approach separates passive and active reconnaissance")
    c.check(has(sec.get("## Out of scope and safety limits", ""), r"\bPLCs?\b"), "safety limits protect the operational technology")
    auth = sec.get("## Purpose and authorisation", "")
    c.check(has(auth, r"Vikram Nair|Hannah Lee") and has(auth, r"ConveyTech"), "authorisation names a Northstar authoriser and the vendor")
    tc = sec.get("## Timing and communication", "")
    c.check(has(tc, r"stop") and has(tc, r"\d{1,2}:\d{2}|\d{4}-\d{2}-\d{2}"), "timing gives a test window and an emergency stop arrangement")


def main():
    ap = argparse.ArgumentParser(description="Validate Lab 16 (synthetic Northstar evidence pack).")
    ap.add_argument("--pack", default="labs/work/northstar-security-pack", help="evidence pack root")
    a = ap.parse_args()
    pack = Path(a.pack)
    folder = pack / FOLDER
    c = Checker()
    if c.check(folder.is_dir(), f"{FOLDER}/ exists in the pack"):
        check_registry(c, folder)
        check_assessment(c, folder, pack)
        check_map(c, folder, pack)
        check_roe(c, folder)
    readme = pack / "README.md"
    c.check(readme.is_file() and re.search(r"^\|\s*16\s*\|\s*16-third-party-compliance\s*\|", readme.read_text(encoding="utf-8"), re.M) is not None,
            "README.md index lists Lab 16 (run pack_index.py add)")
    if c.failures:
        print(f"\nRESULT: FAIL - {len(c.failures)} failure(s) in {c.n} checks")
        return 1
    print(f"\nRESULT: PASS - 0 failure(s) in {c.n} checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
