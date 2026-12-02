#!/usr/bin/env python3
"""Validate Lab 14 - incident_timeline.csv and incident_report.md.

Run from the repository root. Standard library only. Deterministic.

  python labs/resources/lab14/check_lab14.py
  python labs/resources/lab14/check_lab14.py labs/work/northstar-security-pack/14-incident-response

The checker reads the four artifacts itself, so it knows every real evidence
reference and its time in SGT. It names each problem without printing the
expected value. If the folder sits inside a pack whose README.md has an
evidence index, it also checks that Lab 14 is listed. Exit 0 = PASS, 1 = FAIL.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "artifacts")
sys.path.insert(0, HERE)
import hash_evidence  # noqa: E402
import triage_playbook  # noqa: E402

DEFAULT = os.path.join("labs", "work", "northstar-security-pack", "14-incident-response")
SGT = dt.timezone(dt.timedelta(hours=8))
SOURCES = {"vpn", "firewall", "windows", "edr"}
KEY_EVENTS = ["VPN-0110", "VPN-0111", "FW-2201", "WIN-5501", "WIN-5511", "WIN-5520", "EDR-0901", "FW-2212",
              "FW-2230", "EDR-0903", "WIN-5540", "VPN-0113"]
SECTIONS = ["## Summary", "## Preparation", "## Identification", "## Investigation", "## Containment",
            "## Eradication and recovery", "## Notification", "## Post-incident", "## Evidence register",
            "## Playbook run"]
NARRATIVE = SECTIONS[:8]


def artifact_times():
    """Every evidence reference in the artifacts with its time as a naive SGT datetime."""
    refs = {}
    with open(os.path.join(ART, "vpn_sessions.csv"), newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            t = dt.datetime.fromisoformat(r["timestamp_utc"].replace("Z", "+00:00")).astimezone(SGT)
            refs[r["event_id"]] = t.replace(tzinfo=None)
    with open(os.path.join(ART, "firewall_traffic.csv"), newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            refs[r["event_id"]] = dt.datetime.fromisoformat(r["timestamp_sgt"])
    with open(os.path.join(ART, "wms01_security_events.csv"), newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            refs[r["record_id"]] = dt.datetime.fromisoformat(r["timestamp_sgt"])
    with open(os.path.join(ART, "edr_alerts.json"), encoding="utf-8") as fh:
        for a in json.load(fh)["alerts"]:
            refs[a["alert_id"]] = dt.datetime.fromisoformat(a["timestamp"]).astimezone(SGT).replace(tzinfo=None)
    return refs


def words(text):
    return len(re.findall(r"[A-Za-z]{2,}", text))


def section(text, heading):
    if heading not in text:
        return ""
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def main():
    ap = argparse.ArgumentParser(description="Validate the Lab 14 incident timeline and report.")
    ap.add_argument("folder", nargs="?", default=DEFAULT, help="lab folder (default: %(default)s)")
    args = ap.parse_args()
    folder = args.folder
    results = []

    def check(name, ok, why=""):
        results.append((name, bool(ok), why))

    refs = artifact_times()
    # -------------------------------------------------------------- timeline
    tp = os.path.join(folder, "incident_timeline.csv")
    check("incident_timeline.csv exists", os.path.exists(tp), "run triage_playbook.py skeleton")
    header, rows = [], []
    if os.path.exists(tp):
        with open(tp, newline="", encoding="utf-8-sig") as fh:
            reader = csv.reader(fh)
            header = next(reader, [])
            rows = [dict(zip(header, [c.strip() for c in r])) for r in reader if any(c.strip() for c in r)]
    check("timeline header is the 7-column header from the skeleton", header == triage_playbook.TIMELINE_HEADER,
          "do not rename, add or reorder columns")
    check("timeline has at least 12 events", len(rows) >= 12, f"{len(rows)} row(s)")
    times, bad_ts = [], []
    for r in rows:
        try:
            times.append(dt.datetime.strptime(r.get("timestamp_sgt", ""), "%Y-%m-%d %H:%M:%S"))
        except ValueError:
            bad_ts.append(r.get("seq", "?"))
    check("every timestamp is 'YYYY-MM-DD HH:MM:SS'", rows and not bad_ts, f"seq {', '.join(bad_ts[:5])}")
    check("timeline is in chronological order", times and times == sorted(times) and not bad_ts,
          "sort by timestamp_sgt after converting every source to SGT")
    srcs = [r.get("source", "") for r in rows]
    check("source values are vpn, firewall, windows or edr", rows and set(srcs) <= SOURCES,
          ", ".join(sorted(set(srcs) - SOURCES)[:4]))
    check("all four artifact sources are used", set(srcs) >= SOURCES, f"{len(set(srcs) & SOURCES)} of 4")
    cited = {}
    invented = []
    for r in rows:
        for ref in re.findall(r"[A-Z]{2,3}-\d{4}", r.get("evidence_ref", "")):
            if ref in refs:
                cited.setdefault(ref, r)
            else:
                invented.append(ref)
        if not re.search(r"[A-Z]{2,3}-\d{4}", r.get("evidence_ref", "")):
            invented.append(f"seq {r.get('seq', '?')} (none)")
    check("every row cites a real evidence reference from the artifacts", rows and not invented,
          ", ".join(invented[:4]))
    missing = [k for k in KEY_EVENTS if k not in cited]
    check(f"the {len(KEY_EVENTS)} key events of the intrusion are all on the timeline", not missing,
          f"{len(missing)} missing - follow the session from first VPN attempt to logoff")
    wrong_time = []
    for k in KEY_EVENTS:
        r = cited.get(k)
        if r is None:
            continue
        try:
            if dt.datetime.strptime(r.get("timestamp_sgt", ""), "%Y-%m-%d %H:%M:%S") != refs[k]:
                wrong_time.append(k)
        except ValueError:
            wrong_time.append(k)
    check("key event times are correct in SGT", not wrong_time,
          f"{len(wrong_time)} wrong, e.g. {', '.join(wrong_time[:3])} - which log is not in SGT?")
    thin = [r.get("seq", "?") for r in rows if words(r.get("event_summary", "")) < 4 or not r.get("host")
            or not r.get("account")]
    check("every row has a host, an account and a 4+ word event summary", rows and not thin, f"seq {', '.join(thin[:5])}")

    # ---------------------------------------------------------------- report
    rp = os.path.join(folder, "incident_report.md")
    check("incident_report.md exists", os.path.exists(rp), "run triage_playbook.py skeleton")
    text = open(rp, encoding="utf-8").read() if os.path.exists(rp) else ""
    absent = [h[3:] for h in SECTIONS if h not in text]
    check("all ten report sections are present", not absent, ", ".join(absent))
    check("report has no TODO placeholders", text and "TODO" not in text, f"{text.count('TODO')} TODO(s) left")
    short = [h[3:] for h in NARRATIVE if words(section(text, h)) < 40]
    check("each phase section (Summary to Post-incident) has 40+ words", not short, ", ".join(short))

    reg = section(text, "## Evidence register")
    hashes = hash_evidence.artifact_hashes()
    unmatched = [name for name, digest in hashes.items() if not re.search(
        re.escape(name) + r"[^\n]*" + digest, reg, re.I)]
    check(f"evidence register records the correct SHA-256 for all {len(hashes)} artifact files", not unmatched,
          f"{len(unmatched)} file(s) missing or with a wrong hash - run hash_evidence.py")
    check("chain of custody is documented", re.search(r"chain of custody", text, re.I),
          "say who held the evidence and when it changed hands")
    pb = section(text, "## Playbook run")
    valid_ids = {triage_playbook.run_id(a) for a in triage_playbook.load_alerts()}
    check("playbook run section cites a real playbook run ID", any(i in pb for i in valid_ids),
          "run triage_playbook.py run --alert ... and copy the run ID")
    check("playbook run section explains the approval guardrail", re.search(r"approv", pb, re.I),
          "which steps waited for a human, and why")

    inv = section(text, "## Investigation")
    check("investigation covers a memory dump and a disk image or snapshot",
          re.search(r"memory", inv, re.I) and re.search(r"bit-level|disk image|snapshot|imag", inv, re.I),
          "name the system image types you collect")
    check("investigation addresses log integrity after the audit log was cleared",
          re.search(r"clear|1102", inv, re.I) and re.search(r"forward|EDR|SIEM|integrity|hash", inv, re.I),
          "which copy of the Windows events can you still trust?")
    cont = section(text, "## Containment")
    m_mem = re.search(r"memory", cont, re.I)
    m_iso = re.search(r"isolat|quarantin", cont, re.I)
    check("containment preserves volatile evidence before isolating the host",
          m_mem and m_iso and m_mem.start() < m_iso.start(), "order matters - what is lost when a host is cut off?")
    check("containment acts on the vendor account and the attacker address",
          "convey.vendor" in cont and "198.51.100.23" in cont, "name the account and the source IP")
    erad = section(text, "## Eradication and recovery")
    check("eradication removes the account the attacker created", re.search(r"wmsupdate", erad, re.I),
          "check the Windows events for persistence")
    notif = section(text, "## Notification")
    check("notification covers ConveyTech and Northstar's DPO or legal stakeholders",
          re.search(r"ConveyTech", notif) and re.search(r"DPO|Mei Ling Goh|legal", notif, re.I),
          "external party and internal stakeholders")
    post = section(text, "## Post-incident")
    check("post-incident names the root cause and lessons learned",
          re.search(r"root cause", post, re.I) and re.search(r"lessons learned", post, re.I)
          and re.search(r"shared", post, re.I), "why was the vendor account so easy to misuse?")

    readme = os.path.join(os.path.dirname(os.path.abspath(folder)), "README.md")
    if os.path.exists(readme) and "<!-- INDEX:START -->" in open(readme, encoding="utf-8").read():
        idx = open(readme, encoding="utf-8").read()
        check("pack README index lists Lab 14", re.search(r"^\| 14 \| 14-incident-response \|", idx, re.M),
              "run pack_index.py add --lab 14 ...")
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
