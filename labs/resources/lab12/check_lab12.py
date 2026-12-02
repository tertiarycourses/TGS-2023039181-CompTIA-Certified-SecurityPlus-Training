#!/usr/bin/env python3
"""Validate Lab 12 - vulnerability_plan.csv and vulnerability_summary.md.

Run from the repository root. Standard library only. Deterministic.

  python labs/resources/lab12/check_lab12.py
  python labs/resources/lab12/check_lab12.py labs/work/northstar-security-pack/12-vulnerability-management

The checker applies sla_policy.md itself and replays the simulated rescans,
then names each problem without printing the expected value. If the folder
sits inside a pack whose README.md has an evidence index, it also checks that
Lab 12 is listed. Exit code 0 = PASS, 1 = FAIL.
"""
import argparse
import csv
import datetime as dt
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vuln_tool  # noqa: E402  (same folder, standard library only)

DEFAULT = os.path.join("labs", "work", "northstar-security-pack", "12-vulnerability-management")
PEOPLE = {"Hannah Lee", "Vikram Nair", "Jason Tan", "Farah Aziz", "Daniel Wong", "Kumar Selvam",
          "Mei Ling Goh", "Rachel Ong", "Ahmad Ismail", "Siti Rahman", "OWNER_TO_CONFIRM"}
SLA = {"P1": 7, "P2": 14, "P3": 30, "P4": 90}
ACTIONS = {"patch", "configure", "compensate", "exception", "false-positive"}
STATUSES = {"verified-fixed", "still-open", "false-positive", "pending"}
SECTIONS = ["## Internal report", "## Overdue and exceptions", "## Identification gaps", "## External reporting"]


def policy_priority(f):
    cvss, kev, expl = f["cvss"], f["known_exploited"] == "yes", f["exploit_available"] == "yes"
    crit, internet = f["criticality"] == "critical", f["exposure"] == "internet"
    if kev and (internet or crit):
        return "P1"
    if kev or cvss >= 9.0 or (cvss >= 7.0 and expl) or (cvss >= 7.0 and crit):
        return "P2"
    if cvss >= 4.0:
        return "P3"
    return "P4"


def words(text):
    return len(re.findall(r"[A-Za-z]{2,}", text))


def section(text, heading):
    if heading not in text:
        return ""
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def main():
    ap = argparse.ArgumentParser(description="Validate the Lab 12 vulnerability plan and summary.")
    ap.add_argument("folder", nargs="?", default=DEFAULT, help="lab folder (default: %(default)s)")
    args = ap.parse_args()
    folder = args.folder
    results = []

    def check(name, ok, why=""):
        results.append((name, bool(ok), why))

    findings = {f["finding_id"]: f for f in vuln_tool.all_findings()}
    plan_path = os.path.join(folder, "vulnerability_plan.csv")
    check("vulnerability_plan.csv exists", os.path.exists(plan_path), "run vuln_tool.py skeleton")
    header, rows = [], []
    if os.path.exists(plan_path):
        with open(plan_path, newline="", encoding="utf-8-sig") as fh:
            reader = csv.reader(fh)
            header = next(reader, [])
            rows = [dict(zip(header, [c.strip() for c in r])) for r in reader if any(c.strip() for c in r)]
    check("plan header is the 16-column header from the skeleton", header == vuln_tool.PLAN_HEADER,
          "do not rename, add or reorder columns")
    by_id = {}
    dupes = []
    for r in rows:
        fid = r.get("finding_id", "").upper()
        if fid in by_id:
            dupes.append(fid)
        by_id[fid] = r
    missing = [f for f in findings if f not in by_id]
    check(f"all {len(findings)} findings (scanner, CSPM, penetration test) are in the plan", not missing,
          f"{len(missing)} missing - run vuln_tool.py merge")
    unknown = [f for f in by_id if f not in findings]
    check("no duplicate or invented finding IDs", not dupes and not unknown, ", ".join((dupes + unknown)[:4]))

    present = [(fid, by_id[fid], findings[fid]) for fid in findings if fid in by_id]
    facts_bad = []
    for fid, r, f in present:
        try:
            cvss_ok = abs(float(r.get("cvss", "x")) - f["cvss"]) < 0.05
        except ValueError:
            cvss_ok = False
        if r.get("source") != f["source"] or r.get("host") != f["host"] or not cvss_ok:
            facts_bad.append(fid)
        elif any(r.get(c, "").lower() != f[c] for c in ("exploit_available", "known_exploited", "criticality", "exposure")):
            facts_bad.append(fid)
    check("source, host, cvss, exploit, known-exploited, criticality and exposure match the inputs", present and not facts_bad,
          f"{len(facts_bad)} row(s), e.g. {', '.join(facts_bad[:3])} (CSPM rows use the policy equivalent score)")

    pr_bad = [fid for fid, r, f in present if r.get("priority") != policy_priority(f)]
    p1_expected = {fid for fid, f in findings.items() if policy_priority(f) == "P1"}
    p1_given = {fid for fid, r, _ in present if r.get("priority") == "P1"}
    check("every known-exploited finding on an internet-facing or critical asset is P1", p1_expected <= p1_given,
          f"{len(p1_expected - p1_given)} not P1")
    check("no finding is raised to P1 without meeting the P1 rule", p1_given <= p1_expected,
          f"{len(p1_given - p1_expected)} over-prioritised")
    check("priority follows sla_policy.md for every finding", present and not pr_bad,
          f"{len(pr_bad)} row(s) differ: {', '.join(pr_bad[:5])} - apply the rules in order")

    sla_bad, due_bad = [], []
    for fid, r, f in present:
        pr = r.get("priority", "")
        if pr not in SLA or r.get("sla_days") != str(SLA[pr]):
            sla_bad.append(fid)
            continue
        try:
            due = dt.date.fromisoformat(r.get("due_date", ""))
            if due != dt.date.fromisoformat(f["first_seen"]) + dt.timedelta(days=SLA[pr]):
                due_bad.append(fid)
        except ValueError:
            due_bad.append(fid)
    check("sla_days matches the priority in each row", present and not sla_bad, ", ".join(sla_bad[:5]))
    check("due_date is first_seen plus the SLA (YYYY-MM-DD)", present and not due_bad, ", ".join(due_bad[:5]))

    act_bad = [fid for fid, r, _ in present if r.get("remediation_action") not in ACTIONS]
    check("remediation_action uses the allowed values", present and not act_bad, ", ".join(act_bad[:5]))
    fp_truth = {fid for fid in findings if vuln_tool.rescan_result(fid)[0] == "false-positive"}
    fp_given = {fid for fid, r, _ in present if r.get("remediation_action") == "false-positive"}
    check("false-positive is used exactly where validation proved it", fp_truth == fp_given,
          "a finding is a false positive only when a rescan proves it")
    eol = by_id.get("V-009", {})
    check("the end-of-life operating system is handled with compensate or exception",
          eol.get("remediation_action") in ("compensate", "exception"), "there is no patch for an unsupported OS")
    own_bad = [fid for fid, r, _ in present if r.get("owner") not in PEOPLE]
    check("every owner is a person named in the brief or OWNER_TO_CONFIRM", present and not own_bad, ", ".join(own_bad[:5]))

    val_bad, ev_bad, vocab_bad = [], [], []
    for fid, r, f in present:
        status = r.get("validation_status", "")
        if status not in STATUSES:
            vocab_bad.append(fid)
        if policy_priority(f) in ("P1", "P2"):
            if status != vuln_tool.rescan_result(fid)[0]:
                val_bad.append(fid)
            if vuln_tool.rescan_reference(fid) not in r.get("validation_evidence", ""):
                ev_bad.append(fid)
    check("validation_status uses the allowed values", present and not vocab_bad, ", ".join(vocab_bad[:5]))
    check("every P1 and P2 finding records the actual rescan result", present and not val_bad,
          f"{len(val_bad)} row(s), e.g. {', '.join(val_bad[:3])} - run vuln_tool.py rescan --id ...")
    check("every P1 and P2 finding cites its rescan reference as evidence", present and not ev_bad,
          f"{len(ev_bad)} row(s) without the RS- reference")

    # ------------------------------------------------------------- summary
    sp = os.path.join(folder, "vulnerability_summary.md")
    check("vulnerability_summary.md exists", os.path.exists(sp), "run vuln_tool.py skeleton")
    text = open(sp, encoding="utf-8").read() if os.path.exists(sp) else ""
    for h in SECTIONS:
        check(f"summary section '{h[3:]}' present", h in text, "restore the heading from the skeleton")
    check("summary has no TODO placeholders", text and "TODO" not in text, f"{text.count('TODO')} TODO(s) left")
    internal = section(text, "## Internal report")
    check("internal report has 60+ words and covers P1 and P2 counts",
          words(internal) >= 60 and "P1" in internal and "P2" in internal, f"{words(internal)} words")
    overdue = section(text, "## Overdue and exceptions")
    check("overdue section has 40+ words and names the P1 finding that failed validation",
          words(overdue) >= 40 and "V-008" in overdue, "which P1 item is past its due date and still open?")
    gaps = section(text, "## Identification gaps")
    check("identification gaps has 40+ words and covers IPAM or source code review",
          words(gaps) >= 40 and re.search(r"IPAM|IP address management|source code", gaps, re.I), f"{words(gaps)} words")
    ext = section(text, "## External reporting")
    check("external reporting has 60+ words", words(ext) >= 60, f"{words(ext)} words")
    check("external reporting links the researcher report to the existing finding it duplicates",
          "PT-02" in ext, "compare the researcher email with the penetration test excerpt")
    check("external reporting covers responsible disclosure and a bounty program",
          re.search(r"responsible disclosure", ext, re.I) and re.search(r"bounty", ext, re.I), "name both")

    readme = os.path.join(os.path.dirname(os.path.abspath(folder)), "README.md")
    if os.path.exists(readme) and "<!-- INDEX:START -->" in open(readme, encoding="utf-8").read():
        idx = open(readme, encoding="utf-8").read()
        check("pack README index lists Lab 12", re.search(r"^\| 12 \| 12-vulnerability-management \|", idx, re.M),
              "run pack_index.py add --lab 12 ...")
    else:
        print("INFO  no pack README index beside this folder - index check skipped")

    fails = 0
    for name, ok, why in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok or not why else f"  -> {why}"))
        fails += 0 if ok else 1
    print(f"RESULT: {'PASS' if fails == 0 else 'FAIL'} - {fails} failure(s) in {len(results)} checks")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
