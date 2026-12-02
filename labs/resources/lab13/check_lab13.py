#!/usr/bin/env python3
"""Validate Lab 13 - detections.md and access_review.csv.

Run from the repository root. Standard library only. Deterministic.

  python labs/resources/lab13/check_lab13.py
  python labs/resources/lab13/check_lab13.py labs/work/northstar-security-pack/13-monitoring-iam

Detections: the checker runs your rules with the same engine as
detect.py run, and tests them against the behaviours planted in
siem_events.jsonl and against benign look-alike events. Access review: it
compares your decisions with the account, HR and role-matrix facts. It names
each problem without printing the expected answer. If the folder sits inside a
pack whose README.md has an evidence index, it also checks that Lab 13 is
listed. Exit code 0 = PASS, 1 = FAIL.
"""
import argparse
import csv
import datetime as dt
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import detect  # noqa: E402  (same folder, standard library only)

DEFAULT = os.path.join("labs", "work", "northstar-security-pack", "13-monitoring-iam")
PEOPLE = {"Hannah Lee", "Vikram Nair", "Jason Tan", "Farah Aziz", "Daniel Wong", "Kumar Selvam",
          "Mei Ling Goh", "Rachel Ong", "Ahmad Ismail", "Siti Rahman"}
SECTIONS = ["## Detection rules", "## Alert tuning notes", "## Monitoring coverage"]
SEVERITIES = {"low", "medium", "high", "critical"}
ALERT_BUDGET = 25

# Behaviours planted in the events, defined by content rather than by ID.
SIGNALS = {
    "VPN password spraying from one source": lambda e: e["source"] == "vpn" and e.get("action") == "login_failure"
    and e.get("src_ip") == "203.0.113.45",
    "account added to Domain Admins": lambda e: e["source"] == "dc" and e.get("event_id") == "4728"
    and e.get("group") == "Domain Admins",
    "service account used for an interactive (RDP) logon": lambda e: e["source"] == "dc"
    and e.get("event_id") == "4624" and e.get("account", "").startswith("svc_") and e.get("logon_type") == "10",
    "spoofed email that failed DMARC but was delivered": lambda e: e["source"] == "email"
    and e.get("dmarc") == "fail" and e.get("action") == "delivered",
}
DECOYS = {
    "a user mistyping a VPN password a few times": lambda e: e["source"] == "vpn"
    and e.get("action") == "login_failure" and e.get("user") == "m.tan",
    "a change to a non-privileged group": lambda e: e["source"] == "dc" and e.get("event_id") == "4728"
    and e.get("group") != "Domain Admins",
    "normal service and network logons by a service account": lambda e: e["source"] == "dc"
    and e.get("account", "").startswith("svc_") and e.get("logon_type") in ("3", "5"),
    "DMARC failures that the gateway already quarantined": lambda e: e["source"] == "email"
    and e.get("dmarc") == "fail" and e.get("action") == "quarantined",
}
FINDINGS = {"ok", "leaver-active", "excess-privilege", "privilege-creep", "shared-account", "no-mfa", "dormant",
            "orphaned"}
DECISIONS = {"retain", "modify", "disable", "revoke", "investigate"}
EXPECT = {  # account -> (acceptable findings (any one), acceptable decisions)
    "c.ng": ({"leaver-active"}, {"disable", "revoke"}),
    "r.koh": ({"excess-privilege", "privilege-creep"}, {"modify", "revoke"}),
    "svc_backup": ({"excess-privilege"}, {"modify"}),
    "convey.vendor": ({"shared-account"}, {"modify", "disable", "revoke"}),
    "WMS01\\Administrator": ({"shared-account"}, {"modify"}),
    "t.yeo": ({"dormant"}, {"disable", "investigate"}),
}


def words(text):
    return len(re.findall(r"[A-Za-z]{2,}", text))


def section(text, heading):
    if heading not in text:
        return ""
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def main():
    ap = argparse.ArgumentParser(description="Validate the Lab 13 detections and access review.")
    ap.add_argument("folder", nargs="?", default=DEFAULT, help="lab folder (default: %(default)s)")
    args = ap.parse_args()
    folder = args.folder
    results = []

    def check(name, ok, why=""):
        results.append((name, bool(ok), why))

    # ------------------------------------------------------------ detections
    dp = os.path.join(folder, "detections.md")
    check("detections.md exists", os.path.exists(dp), "run detect.py skeleton")
    text = open(dp, encoding="utf-8").read() if os.path.exists(dp) else ""
    for h in SECTIONS:
        check(f"section '{h[3:]}' present", h in text, "restore the heading from the skeleton")
    check("no TODO placeholders remain", text and "TODO" not in text, f"{text.count('TODO')} TODO(s) left")
    rules = detect.parse_rules(section(text, "## Detection rules"))
    check("at least four rule blocks", len(rules) >= 4, f"{len(rules)} found")
    events = detect.load_events()
    fired, problems, ids = {}, [], []
    for rule in rules:
        rid = rule.get("id", "?")
        ids.append(rid)
        missing = [k for k in detect.REQUIRED if not rule.get(k)]
        if missing:
            problems.append(f"{rid}: missing {', '.join(missing)}")
        if not re.fullmatch(r"DET-\d\d", rid):
            problems.append(f"{rid}: id must look like DET-01")
        if rule.get("severity", "").lower() not in SEVERITIES:
            problems.append(f"{rid}: severity must be low, medium, high or critical")
        if words(rule.get("response", "")) < 8:
            problems.append(f"{rid}: response needs 8+ words")
        if words(rule.get("false_positives", "")) < 5:
            problems.append(f"{rid}: false_positives needs 5+ words")
        try:
            fired[rid] = set(detect.evaluate(rule, events))
        except (ValueError, KeyError) as exc:
            problems.append(f"{rid}: rule error ({exc})")
    check("rule IDs are unique", len(ids) == len(set(ids)), "duplicate id")
    check("every rule is complete, well formed and runs", rules and not problems, "; ".join(problems[:4]))
    all_hits = set().union(*fired.values()) if fired else set()
    for label, pred in SIGNALS.items():
        target = {e["id"] for e in events if pred(e)}
        check(f"detects: {label}", target and target <= all_hits,
              f"{len(target - all_hits)} of {len(target)} event(s) not alerted")
    spray = {e["id"] for e in events if list(SIGNALS.values())[0](e)}
    good_spray = [r for r in rules if r.get("id") in fired and spray <= fired[r["id"]] and r.get("threshold")
                  and "203.0.113.45" not in r.get("match", "")]
    check("the spraying rule is behavioural (threshold and group_by), not a hard-coded attacker IP", good_spray,
          "an IP block list catches one attacker; a threshold catches the behaviour")
    for label, pred in DECOYS.items():
        decoy = {e["id"] for e in events if pred(e)}
        noisy = sorted(r for r, h in fired.items() if h & decoy)
        check(f"does not alert on: {label}", not noisy, f"tune {', '.join(noisy)}")
    check(f"total alert volume within the tuning budget ({ALERT_BUDGET} events)", len(all_hits) <= ALERT_BUDGET,
          f"{len(all_hits)} events raised alerts")
    tuning = section(text, "## Alert tuning notes")
    check("alert tuning notes have 60+ words", words(tuning) >= 60, f"{words(tuning)} words")
    cov = section(text, "## Monitoring coverage")
    gaps = [g for g in (r"\bWAF\b|web application firewall", r"\bPOS\b|point-of-sale", r"cloud") if re.search(g, cov, re.I)]
    check("monitoring coverage has 50+ words and names the three sources not yet onboarded",
          words(cov) >= 50 and len(gaps) == 3, f"{words(cov)} words, {len(gaps)} of 3 gaps named")

    # --------------------------------------------------------- access review
    ap_path = os.path.join(folder, "access_review.csv")
    check("access_review.csv exists", os.path.exists(ap_path), "run detect.py skeleton")
    header, rows = [], []
    if os.path.exists(ap_path):
        with open(ap_path, newline="", encoding="utf-8-sig") as fh:
            reader = csv.reader(fh)
            header = next(reader, [])
            rows = [dict(zip(header, [c.strip() for c in r])) for r in reader if any(c.strip() for c in r)]
    check("access review header is the 7-column header from the skeleton", header == detect.REVIEW_HEADER,
          "do not rename, add or reorder columns")
    accounts = {a["account"]: a for a in detect.read_csv("accounts_export.csv")}
    review = {r.get("account", ""): r for r in rows}
    missing = [a for a in accounts if a not in review]
    check(f"all {len(accounts)} accounts are reviewed", not missing, f"{len(missing)} account(s) missing")
    extra = [a for a in review if a not in accounts]
    check("no duplicate or invented accounts", not extra and len(rows) == len(review), ", ".join(extra[:4]))
    type_bad, vocab_bad, just_bad, meta_bad = [], [], [], []
    for acc, r in review.items():
        if acc not in accounts:
            continue
        if r.get("account_type") != accounts[acc]["account_type"]:
            type_bad.append(acc)
        fset = {f.strip() for f in r.get("finding", "").split(";") if f.strip()}
        if not fset or fset - FINDINGS or r.get("decision") not in DECISIONS:
            vocab_bad.append(acc)
        if words(r.get("justification", "")) < 6:
            just_bad.append(acc)
        try:
            ok_date = dt.date.fromisoformat(r.get("review_date", "")) >= detect.REVIEW_DATE
        except ValueError:
            ok_date = False
        if r.get("reviewer") not in PEOPLE or not ok_date:
            meta_bad.append(acc)
    check("account_type matches the account export", review and not type_bad, ", ".join(type_bad[:5]))
    check("finding and decision use the allowed vocabulary", review and not vocab_bad, ", ".join(vocab_bad[:5]))
    check("every decision has a justification of 6+ words", review and not just_bad, ", ".join(just_bad[:5]))
    check("reviewer is a named person from the brief and review_date is on or after 2026-11-10", review and not meta_bad,
          ", ".join(meta_bad[:5]))

    def finding_set(acc):
        return {f.strip() for f in review.get(acc, {}).get("finding", "").split(";")}

    for acc, (fnd, dec) in EXPECT.items():
        r = review.get(acc)
        ok = r is not None and finding_set(acc) & fnd and r.get("decision") in dec
        check(f"{acc}: finding and decision are appropriate", ok, "re-read its row in detect.py access")
    bg = review.get("breakglass01", {})
    check("breakglass01: the emergency access account is retained, not disabled", bg.get("decision") == "retain",
          "an unused account is not always a dormant account - read its conditions")
    others = [a for a in accounts if a not in EXPECT and a != "breakglass01"]
    wrong = []
    for acc in others:
        r = review.get(acc)
        if r is None:
            continue
        no_mfa_fix = r.get("decision") == "modify" and "no-mfa" in finding_set(acc) and accounts[acc]["mfa"] == "no"
        if r.get("decision") != "retain" and not no_mfa_fix:
            wrong.append(acc)
    check("accounts whose access matches their role are retained (or modified only to enrol MFA)", review and not wrong,
          ", ".join(wrong[:5]))

    readme = os.path.join(os.path.dirname(os.path.abspath(folder)), "README.md")
    if os.path.exists(readme) and "<!-- INDEX:START -->" in open(readme, encoding="utf-8").read():
        idx = open(readme, encoding="utf-8").read()
        check("pack README index lists Lab 13", re.search(r"^\| 13 \| 13-monitoring-iam \|", idx, re.M),
              "run pack_index.py add --lab 13 ...")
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
