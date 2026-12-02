#!/usr/bin/env python3
"""Analyse Northstar's backup job report against the business impact targets (Lab 10).

Run from the repository root. Standard library only. Deterministic (the report
date is fixed at 2026-11-20). Fictional data.

  python labs/resources/lab10/backup_report.py

Reads backup_job_report.csv and business_impact.csv from this folder, prints a
per-job summary (copies, immutability, restore-test age) and then the backup
gaps with stable IDs (BG-01, BG-02, ...). Cite every gap ID in recovery_plan.md.
"""
import csv
import os
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
REPORT_DATE = date(2026, 11, 20)
MIN_RETENTION_DAYS = 30
MAX_TEST_AGE_DAYS = 365


def read(name):
    with open(os.path.join(HERE, name), encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def test_age(job):
    value = job["last_restore_test"].strip()
    if value in ("", "never"):
        return None
    return (REPORT_DATE - date.fromisoformat(value)).days


def analyse():
    """Return (jobs, gaps). Each gap is a dict: id, title, systems, why."""
    jobs, services = read("backup_job_report.csv"), read("business_impact.csv")
    svc = {s["service_id"]: s for s in services}
    by_system = {j["system"]: j for j in jobs}
    rules = []

    stale_tests = [j["system"] for j in jobs if test_age(j) is None or test_age(j) > MAX_TEST_AGE_DAYS]
    rules.append(("Restores not tested in the last 12 months (or never)", stale_tests,
                  "A backup that has never been restored is an assumption, not a control."))
    rules.append(("No immutable backup copy", [j["system"] for j in jobs if j["immutable"].strip().lower() != "yes"],
                  "Ransomware and rogue administrators delete or encrypt mutable backups first."))
    rules.append(("Fewer than two backup copies (3-2-1 not met)",
                  [j["system"] for j in jobs if int(j["backup_copies"]) < 2],
                  "One copy in one place fails with the site, the media or the account that controls it."))
    rules.append(("Backup interval longer than the tolerable data loss (RPO cannot be met)",
                  [j["system"] for j in jobs
                   if float(j["interval_hours"]) > float(svc[j["service_id"]]["max_tolerable_data_loss_h"])],
                  "Data created between backups is lost; the interval must not exceed the RPO."))
    rules.append(("Backup job failing (no success within two intervals)",
                  [j["system"] for j in jobs
                   if (REPORT_DATE - date.fromisoformat(j["last_success"])).days * 24 > 2 * float(j["interval_hours"])],
                  "A silently failing job means the newest usable copy is older than everyone believes."))
    needed = [s.strip() for x in services for s in x["systems_to_back_up"].split(";") if s.strip()]
    rules.append(("System with no backup job at all", [s for s in needed if s not in by_system],
                  "The system is in a service's recovery scope but nothing protects its data."))
    rules.append((f"Retention shorter than {MIN_RETENTION_DAYS} days",
                  [j["system"] for j in jobs if int(j["retention_days"]) < MIN_RETENTION_DAYS],
                  "Attackers often dwell for weeks; short retention can leave only infected copies."))

    gaps = []
    for title, systems, why in rules:
        if systems:
            gaps.append(dict(id=f"BG-{len(gaps) + 1:02d}", title=title, systems=systems, why=why))
    return jobs, gaps


def main():
    jobs, gaps = analyse()
    print(f"Backup job report analysis - report date {REPORT_DATE.isoformat()} (fictional)\n")
    print(f"{'JOB':<6} {'SYSTEM':<15} {'EVERY':>6} {'COPIES':>6} {'IMMUTABLE':>9} {'RETAIN':>7}  LAST RESTORE TEST")
    for j in jobs:
        age = test_age(j)
        tested = "never" if age is None else f"{age} days ago ({j['last_restore_result']})"
        print(f"{j['job_id']:<6} {j['system']:<15} {j['interval_hours']:>5}h {j['backup_copies']:>6} "
              f"{j['immutable']:>9} {j['retention_days']:>6}d  {tested}")
    print(f"\n{len(gaps)} backup gap(s):")
    for g in gaps:
        print(f"  {g['id']}  {g['title']}\n         systems: {', '.join(g['systems'])}\n         why: {g['why']}")
    print("\nCite every gap ID under '## Gap findings' in recovery_plan.md with an action and an owner.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
