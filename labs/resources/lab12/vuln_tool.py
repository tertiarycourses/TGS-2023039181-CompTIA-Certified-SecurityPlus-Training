#!/usr/bin/env python3
"""Northstar vulnerability management helper (fictional data, no network access).

Run from the repository root. Standard library only. Deterministic.

  python labs/resources/lab12/vuln_tool.py skeleton
      Creates 12-vulnerability-management/ in the pack with a
      vulnerability_plan.csv header and a vulnerability_summary.md skeleton.
      Never overwrites.

  python labs/resources/lab12/vuln_tool.py merge
      Joins the scanner export, the CSPM findings and the penetration test
      excerpt with asset_criticality.csv and prints one line per finding.
      It shows the inputs to prioritisation; it does not prioritise for you.

  python labs/resources/lab12/vuln_tool.py rescan --id V-008
      Runs a simulated validation rescan for one finding and prints the
      result with a rescan reference to record as evidence.
"""
import argparse
import csv
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_FOLDER = os.path.join("labs", "work", "northstar-security-pack", "12-vulnerability-management")
PLAN_HEADER = ["finding_id", "source", "host", "cve_or_rule", "cvss", "exploit_available", "known_exploited",
               "criticality", "exposure", "priority", "sla_days", "due_date", "remediation_action", "owner",
               "validation_status", "validation_evidence"]
CSPM_EQUIV = {"critical": 9.5, "high": 7.5, "medium": 5.0, "low": 2.0}

SUMMARY = """# Vulnerability Management Summary - Northstar Retail Group

> Fictional scenario. Sources: labs/resources/lab12/ and labs/resources/scenario_brief.md.

## Internal report

TODO: counts by priority (P1-P4), what was verified fixed, what is still open, and what you need from the CIO.

## Overdue and exceptions

TODO: findings that will miss their SLA, compensating controls and any exception that needs CISO sign-off.

## Identification gaps

TODO: what the monthly scan, CSPM and the penetration test each missed, and how IPAM or source code review would help.

## External reporting

TODO: how you respond to the researcher email, how it relates to existing findings, and what the responsible disclosure policy and a bounty program need.
"""


def read_csv(name):
    with open(os.path.join(HERE, name), newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def pentest_findings():
    text = open(os.path.join(HERE, "pentest_report_excerpt.md"), encoding="utf-8").read()
    found = []
    for block in re.split(r"\n## ", text)[1:]:
        m = re.match(r"(PT-\d\d) (.+)", block)
        if not m:
            continue
        host = re.search(r"Host: (\S+)", block)
        score = re.search(r"base score: ([\d.]+)", block)
        expl = re.search(r"Exploited during the test: (yes|no)", block)
        found.append(dict(finding_id=m.group(1), source="pentest", host=host.group(1), cve_or_rule=m.group(2).strip(),
                          cvss=float(score.group(1)), exploit_available=expl.group(1), known_exploited="no",
                          first_seen="2026-10-28"))
    return found


def all_findings():
    crit = {r["host"]: r for r in read_csv("asset_criticality.csv")}
    rows = []
    for r in read_csv("scanner_export.csv"):
        rows.append(dict(finding_id=r["finding_id"], source="scanner", host=r["host"],
                         cve_or_rule=r["cve"] if r["cve"] != "-" else r["title"], cvss=float(r["cvss_base"]),
                         exploit_available=r["exploit_available"], known_exploited=r["known_exploited"],
                         first_seen=r["first_seen"], title=r["title"]))
    for r in read_csv("cspm_findings.csv"):
        rows.append(dict(finding_id=r["finding_id"], source="cspm", host=r["host"], cve_or_rule=r["rule"],
                         cvss=CSPM_EQUIV[r["severity"]], exploit_available="no", known_exploited="no",
                         first_seen=r["first_seen"], title=r["rule"]))
    for r in pentest_findings():
        r["title"] = r["cve_or_rule"]
        rows.append(r)
    for r in rows:
        r["criticality"] = crit[r["host"]]["criticality"]
        r["exposure"] = crit[r["host"]]["exposure"]
    return rows


def rescan_reference(fid):
    return f"RS-{fid}-{hashlib.sha256(('northstar-rescan-2026-11-16:' + fid).encode()).hexdigest()[:6].upper()}"


def rescan_result(fid):
    data = json.load(open(os.path.join(HERE, "rescan_results.json"), encoding="utf-8"))
    res = data["results"].get(fid, {"status": "still-open", "detail": "Not remediated yet - finding still present"})
    return res["status"], res["detail"], data["rescan_date"]


def cmd_skeleton(_args):
    os.makedirs(DEFAULT_FOLDER, exist_ok=True)
    made = []
    pp = os.path.join(DEFAULT_FOLDER, "vulnerability_plan.csv")
    if not os.path.exists(pp):
        with open(pp, "w", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerow(PLAN_HEADER)
        made.append(pp)
    sp = os.path.join(DEFAULT_FOLDER, "vulnerability_summary.md")
    if not os.path.exists(sp):
        with open(sp, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(SUMMARY)
        made.append(sp)
    print(f"Lab folder : {os.path.normpath(DEFAULT_FOLDER)}")
    for p in made:
        print(f"CREATED    : {os.path.normpath(p)}")
    if not made:
        print("No changes : both files already exist (nothing overwritten).")
    return 0


def cmd_merge(_args):
    print(f"{'id':<6} {'source':<8} {'host':<20} {'cvss':>5} {'expl':<4} {'kev':<4} {'crit':<9} {'exposure':<9} "
          f"first_seen  title")
    for r in all_findings():
        print(f"{r['finding_id']:<6} {r['source']:<8} {r['host']:<20} {r['cvss']:>5.1f} {r['exploit_available']:<4} "
              f"{r['known_exploited']:<4} {r['criticality']:<9} {r['exposure']:<9} {r['first_seen']}  {r['title'][:60]}")
    print(f"\n{len(all_findings())} findings. Apply sla_policy.md section 2 to each one, in order.")
    return 0


def cmd_rescan(args):
    ids = {r["finding_id"] for r in all_findings()}
    fid = args.id.strip().upper()
    if fid not in ids:
        print(f"ERROR: unknown finding ID {args.id}. Use an ID from 'vuln_tool.py merge'.")
        return 1
    status, detail, date = rescan_result(fid)
    print(f"Rescan date : {date}")
    print(f"Finding     : {fid}")
    print(f"Result      : {status}")
    print(f"Detail      : {detail}")
    print(f"Reference   : {rescan_reference(fid)}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Northstar vulnerability management helper.")
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("skeleton", help="create the Lab 12 output files in the pack")
    sub.add_parser("merge", help="print every finding with its prioritisation inputs")
    rs = sub.add_parser("rescan", help="simulated validation rescan for one finding")
    rs.add_argument("--id", required=True, help="finding ID, e.g. V-008")
    args = ap.parse_args()
    return {"skeleton": cmd_skeleton, "merge": cmd_merge, "rescan": cmd_rescan}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
