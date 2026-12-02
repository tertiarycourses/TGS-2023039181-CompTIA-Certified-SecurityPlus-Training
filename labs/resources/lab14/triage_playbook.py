#!/usr/bin/env python3
"""SOAR-style triage playbook for Northstar EDR alerts (fictional, dry run only).

Run from the repository root. Standard library only. Deterministic. It never
touches a real system: every action is printed, none is executed.

  python labs/resources/lab14/triage_playbook.py skeleton
      Creates 14-incident-response/ in the pack with an incident_timeline.csv
      header and an incident_report.md skeleton. Never overwrites.

  python labs/resources/lab14/triage_playbook.py run --alert EDR-0901
      Runs the playbook for one alert from artifacts/edr_alerts.json:
        1. enrich  - asset criticality, account type, the VPN session that was
                     active on the source, and threat intelligence for its IP
        2. score   - severity + asset + account + intelligence = priority
        3. respond - an ordered action list. AUTO actions are safe and
                     reversible; APPROVAL REQUIRED actions stop for a human
                     (the guardrail); MANUAL actions are analyst tasks.
      Prints a playbook run ID to record in your incident report.
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "artifacts")
DEFAULT_FOLDER = os.path.join("labs", "work", "northstar-security-pack", "14-incident-response")
TIMELINE_HEADER = ["seq", "timestamp_sgt", "source", "host", "account", "event_summary", "evidence_ref"]
ASSETS = {"WMS01": ("high", "Warehouse management system - orders and stock for the Tuas warehouse", "Kumar Selvam")}
ACCOUNTS = {"convey.vendor": ("third-party", "ConveyTech Automation vendor account, one shared password, no MFA")}
SEVERITY = {"low": 1, "medium": 2, "high": 3, "critical": 4}
ASSET_SCORE = {"low": 0, "medium": 1, "high": 2, "critical": 3}
INTEL_SCORE = {"known-good": 0, "suspicious": 2, "malicious": 3}

REPORT = """# Incident Report - ConveyTech Vendor Account Misuse (INC to be assigned)

> Fictional scenario. Sources: labs/resources/lab14/artifacts/, the playbook output and labs/resources/scenario_brief.md.

## Summary

TODO: what happened, when (SGT), what was affected and the current status - five sentences or fewer.

## Preparation

TODO: what Northstar had in place before the incident (plan, playbooks, roles, training, exercises) and what was missing.

## Identification

TODO: how the incident was detected, what the triage playbook decided, and any internal or external advisory or threat hunting.

## Investigation

TODO: what the timeline shows, the evidence you collected (memory, disk image or snapshot, logs), chain of custody and log integrity.

## Containment

TODO: the containment actions in order, starting with evidence preservation, and who approved each one.

## Eradication and recovery

TODO: what must be removed, reset or rebuilt, and how WMS01 returns to service safely.

## Notification

TODO: who must be told - internal stakeholders, ConveyTech, customers, regulators or law enforcement - and why.

## Post-incident

TODO: root cause, lessons learned and the actions for the post-incident report.

## Evidence register

| evidence_file | sha256 | collected_by | collected_at_sgt | custody_notes |
|---|---|---|---|---|
| TODO | | | | |

## Playbook run

TODO: the playbook run ID, the priority it calculated and which actions waited for approval.
"""


def load_alerts():
    with open(os.path.join(ART, "edr_alerts.json"), encoding="utf-8") as fh:
        return {a["alert_id"]: a for a in json.load(fh)["alerts"]}


def run_id(alert_id):
    return "PB-" + hashlib.sha256(("northstar-soar-v1:" + alert_id).encode()).hexdigest()[:8].upper()


def vpn_session_for(host_alert_time):
    """Find the VPN session that was active at the alert time (the VPN log is in UTC)."""
    with open(os.path.join(ART, "vpn_sessions.csv"), newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    alert_utc = host_alert_time.astimezone(dt.timezone.utc)
    starts = {}
    for r in rows:
        t = dt.datetime.fromisoformat(r["timestamp_utc"].replace("Z", "+00:00"))
        if r["event"] == "session_start":
            starts[r["assigned_ip"]] = (t, r)
        elif r["event"] == "session_end" and r["assigned_ip"] in starts:
            st, sr = starts.pop(r["assigned_ip"])
            if st <= alert_utc <= t:
                return sr
    return None


def intel(ip):
    with open(os.path.join(HERE, "threat_intel.csv"), newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["indicator"] == ip:
                return r
    return {"reputation": "unknown", "note": "no intelligence held", "source": "-"}


def cmd_skeleton(_args):
    os.makedirs(DEFAULT_FOLDER, exist_ok=True)
    made = []
    tp = os.path.join(DEFAULT_FOLDER, "incident_timeline.csv")
    if not os.path.exists(tp):
        with open(tp, "w", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerow(TIMELINE_HEADER)
        made.append(tp)
    rp = os.path.join(DEFAULT_FOLDER, "incident_report.md")
    if not os.path.exists(rp):
        with open(rp, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(REPORT)
        made.append(rp)
    print(f"Lab folder : {os.path.normpath(DEFAULT_FOLDER)}")
    for p in made:
        print(f"CREATED    : {os.path.normpath(p)}")
    if not made:
        print("No changes : both files already exist (nothing overwritten).")
    return 0


def cmd_run(args):
    alerts = load_alerts()
    a = alerts.get(args.alert.upper())
    if not a:
        print(f"ERROR: unknown alert {args.alert}. Known alerts: {', '.join(sorted(alerts))}")
        return 1
    when = dt.datetime.fromisoformat(a["timestamp"])
    account = a["user"].split("\\")[-1]
    crit, asset_desc, asset_owner = ASSETS.get(a["host"], ("medium", "unknown asset", "OWNER_TO_CONFIRM"))
    acct_type, acct_desc = ACCOUNTS.get(account, ("user", "standard account"))
    sess = vpn_session_for(when)
    src_ip = sess["src_ip"] if sess and sess["user"] == account else None
    ti = intel(src_ip) if src_ip else {"reputation": "unknown", "note": "no VPN session matched", "source": "-"}

    print("=" * 72)
    print(f"Playbook      : PB-EDR-TRIAGE v1 (dry run - no action is executed)")
    print(f"Run ID        : {run_id(a['alert_id'])}")
    print(f"Alert         : {a['alert_id']} {a['timestamp']} [{a['severity']}] {a['title']}")
    print(f"EDR action    : {a['action_taken']}")
    print("-" * 72 + "\nENRICH")
    print(f"  Asset       : {a['host']} - criticality {crit} - {asset_desc} (owner {asset_owner})")
    print(f"  Account     : {account} - {acct_type} - {acct_desc}")
    if sess:
        print(f"  VPN session : {sess['event_id']} started {sess['timestamp_utc']} (UTC) from {sess['src_ip']}, "
              f"assigned {sess['assigned_ip']}")
    else:
        print("  VPN session : none active at the alert time")
    print(f"  Intel       : {src_ip or '-'} -> {ti['reputation']} ({ti['note']})")
    score = SEVERITY[a["severity"]] + ASSET_SCORE[crit] + (1 if acct_type == "third-party" else 0) \
        + INTEL_SCORE.get(ti["reputation"], 1)
    priority = "P1" if score >= 8 else "P2" if score >= 5 else "P3"
    print("-" * 72 + "\nSCORE")
    print(f"  severity {SEVERITY[a['severity']]} + asset {ASSET_SCORE[crit]} + third-party "
          f"{1 if acct_type == 'third-party' else 0} + intel {INTEL_SCORE.get(ti['reputation'], 1)} = {score} -> {priority}")
    print("-" * 72 + "\nRESPOND (in this order)")
    steps = [
        ("AUTO", "Open incident ticket and attach the alert, enrichment and this run ID"),
        ("AUTO", "Page the on-call Security Operations Lead (Farah Aziz)"),
        ("AUTO", f"Preserve volatile evidence first: EDR memory capture and process list from {a['host']}"),
        ("AUTO", f"Add {src_ip or 'the source IP'} to the firewall block list (reversible, indicator-based)"),
        ("APPROVAL REQUIRED", f"Disable the {account} VPN account - third-party access; tell ConveyTech through "
                              f"the Head of Procurement"),
        ("APPROVAL REQUIRED", f"Network-isolate {a['host']} through EDR - stops warehouse operations; confirm with "
                              f"{asset_owner}"),
        ("MANUAL", f"Take a snapshot or bit-level image of {a['host']} and hash it before any clean-up"),
        ("MANUAL", "Hunt for the same accounts, tools and source IP on other servers and in the SIEM"),
        ("MANUAL", "Eradicate only after imaging: remove accounts the attacker created, reset exposed credentials"),
    ]
    for i, (mode, text) in enumerate(steps, 1):
        print(f"  {i}. [{mode}] {text}")
    print("-" * 72)
    print("GUARDRAIL: APPROVAL REQUIRED steps wait for a named human approver. Nothing was executed (dry run).")
    print(f"Record this run ID in your report: {run_id(a['alert_id'])}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Dry-run SOAR triage playbook for Northstar EDR alerts.")
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("skeleton", help="create the Lab 14 output files in the pack")
    run = sub.add_parser("run", help="run the playbook for one alert")
    run.add_argument("--alert", required=True, help="alert ID from artifacts/edr_alerts.json, e.g. EDR-0901")
    args = ap.parse_args()
    return {"skeleton": cmd_skeleton, "run": cmd_run}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
