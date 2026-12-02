#!/usr/bin/env python3
"""Mini SIEM rule engine and access-review join for Lab 13 (fictional data).

Run from the repository root. Standard library only. Deterministic.

  python labs/resources/lab13/detect.py skeleton
      Creates 13-monitoring-iam/ in the pack with a detections.md skeleton
      and an access_review.csv header. Never overwrites.

  python labs/resources/lab13/detect.py fields
      Lists every source in siem_events.jsonl with its field names and a
      few example values - your first look at the log data.

  python labs/resources/lab13/detect.py run
  python labs/resources/lab13/detect.py run --rules path/to/detections.md
      Parses every ```rule block in detections.md, runs it against
      siem_events.jsonl and prints the events each rule fires on.

  python labs/resources/lab13/detect.py access
      Joins accounts_export.csv with hr_roster.csv and role_matrix.csv and
      prints the facts for each account. It does not decide - you do.

Rule block format (inside detections.md):

```rule
id: DET-01
name: Short name of the behaviour
data_source: vpn
match: source=vpn, action=login_failure
group_by: src_ip
threshold: 5
window_minutes: 10
severity: high
response: what the analyst does first when this fires
false_positives: what benign activity could trigger it and how you tell
```

match is a comma-separated list of field=value conditions that must all be
true (case-insensitive; a trailing * matches a prefix, e.g. account=svc_*).
Without threshold every matching event is an alert. With threshold, matching
events are grouped by group_by and an alert fires on every event that falls
in a window_minutes window containing at least threshold events.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EVENTS = os.path.join(HERE, "siem_events.jsonl")
DEFAULT_FOLDER = os.path.join("labs", "work", "northstar-security-pack", "13-monitoring-iam")
REVIEW_HEADER = ["account", "account_type", "finding", "decision", "justification", "reviewer", "review_date"]
REVIEW_DATE = dt.date(2026, 11, 10)
REQUIRED = ["id", "name", "match", "severity", "response", "false_positives"]

SKELETON = """# Detections and Access Review - Northstar Retail Group

> Fictional scenario. Sources: labs/resources/lab13/ and labs/resources/scenario_brief.md.

## Detection rules

TODO: write at least four rule blocks (see detect.py for the format). Run them with detect.py run.

```rule
id: DET-01
name: TODO
data_source: TODO
match: TODO
severity: TODO
response: TODO
false_positives: TODO
```

## Alert tuning notes

TODO: which first version of a rule was too noisy or too narrow, what you changed, and why.

## Monitoring coverage

TODO: which Northstar log sources reach the SIEM, which do not yet, and what that blind spot means.
"""


def load_events(path=EVENTS):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def parse_rules(text):
    rules = []
    for block in re.findall(r"```rule\s*\n(.*?)```", text, re.S):
        rule = {}
        for line in block.splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                rule[key.strip().lower()] = value.strip()
        rules.append(rule)
    return rules


def parse_match(expr):
    conds = []
    for part in expr.split(","):
        part = part.strip()
        if not part:
            continue
        if "=" not in part:
            raise ValueError(f"condition '{part}' has no '='")
        k, v = part.split("=", 1)
        conds.append((k.strip(), v.strip().lower()))
    if not conds:
        raise ValueError("match is empty")
    return conds


def matches(event, conds):
    for key, want in conds:
        have = str(event.get(key, "")).lower()
        if want.endswith("*"):
            if not have.startswith(want[:-1]) or key not in event:
                return False
        elif have != want or key not in event:
            return False
    return True


def ts(event):
    return dt.datetime.fromisoformat(event["ts"])


def evaluate(rule, events):
    """Return the list of event IDs the rule alerts on. Raises ValueError on a malformed rule."""
    conds = parse_match(rule.get("match", ""))
    hits = [e for e in events if matches(e, conds)]
    if not rule.get("threshold"):
        return [e["id"] for e in hits]
    threshold = int(rule["threshold"])
    window = dt.timedelta(minutes=int(rule.get("window_minutes", "60") or 60))
    groups = {}
    for e in hits:
        groups.setdefault(str(e.get(rule.get("group_by", ""), "_all")).lower(), []).append(e)
    fired = set()
    for evs in groups.values():
        evs.sort(key=ts)
        for i, first in enumerate(evs):
            inside = [e for e in evs[i:] if ts(e) - ts(first) <= window]
            if len(inside) >= threshold:
                fired.update(e["id"] for e in inside)
    return sorted(fired)


def cmd_skeleton(_args):
    os.makedirs(DEFAULT_FOLDER, exist_ok=True)
    made = []
    dp = os.path.join(DEFAULT_FOLDER, "detections.md")
    if not os.path.exists(dp):
        with open(dp, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(SKELETON)
        made.append(dp)
    ap = os.path.join(DEFAULT_FOLDER, "access_review.csv")
    if not os.path.exists(ap):
        with open(ap, "w", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerow(REVIEW_HEADER)
        made.append(ap)
    print(f"Lab folder : {os.path.normpath(DEFAULT_FOLDER)}")
    for p in made:
        print(f"CREATED    : {os.path.normpath(p)}")
    if not made:
        print("No changes : both files already exist (nothing overwritten).")
    return 0


def cmd_fields(_args):
    events = load_events()
    by_source = {}
    for e in events:
        by_source.setdefault(e["source"], []).append(e)
    for src, evs in sorted(by_source.items()):
        keys = sorted({k for e in evs for k in e if k not in ("id", "ts", "source")})
        print(f"\nsource={src}  ({len(evs)} events)")
        for k in keys:
            vals = sorted({str(e[k]) for e in evs if k in e})
            print(f"  {k:<14} {', '.join(vals[:6])}{' ...' if len(vals) > 6 else ''}")
    print(f"\n{len(events)} events on {events[0]['ts'][:10]} (times are SGT, UTC+8)")
    return 0


def cmd_run(args):
    path = args.rules or os.path.join(DEFAULT_FOLDER, "detections.md")
    if not os.path.exists(path):
        print(f"ERROR: {path} not found. Run: python labs/resources/lab13/detect.py skeleton")
        return 1
    rules = parse_rules(open(path, encoding="utf-8").read())
    events = load_events()
    by_id = {e["id"]: e for e in events}
    every = set()
    for rule in rules:
        rid = rule.get("id", "(no id)")
        try:
            fired = evaluate(rule, events)
        except (ValueError, KeyError) as exc:
            print(f"\n{rid}: RULE ERROR - {exc}")
            continue
        every.update(fired)
        print(f"\n{rid} {rule.get('name', '')} -> {len(fired)} alert event(s)")
        for eid in fired[:20]:
            e = by_id[eid]
            detail = ", ".join(f"{k}={v}" for k, v in e.items() if k not in ("id", "ts"))
            print(f"  {eid} {e['ts'][11:19]} {detail}")
        if len(fired) > 20:
            print(f"  ... {len(fired) - 20} more")
    print(f"\n{len(rules)} rule(s); {len(every)} distinct event(s) raised alerts out of {len(events)}.")
    return 0


def read_csv(name):
    with open(os.path.join(HERE, name), newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def cmd_access(_args):
    hr = {r["name"]: r for r in read_csv("hr_roster.csv")}
    roles = {r["role_or_account"]: r for r in read_csv("role_matrix.csv")}
    for a in read_csv("accounts_export.csv"):
        person = re.sub(r"\s*\(admin\)$", "", a["display_name"])
        h = hr.get(person)
        role = roles.get(h["job_role"]) if h and a["account_type"] in ("user", "privileged") else roles.get(a["account"])
        ents = [x.strip() for x in a["entitlements"].split(";") if x.strip()]
        allowed = [x.strip() for x in role["allowed_entitlements"].split(";")] if role else []
        outside = [x for x in ents if x not in allowed]
        idle = (REVIEW_DATE - dt.date.fromisoformat(a["last_logon"])).days
        print(f"\n{a['account']}  [{a['account_type']}{'/' + a['privilege_scope'] if a['privilege_scope'] != '-' else ''}]"
              f"  {a['display_name']}  status={a['status']}  mfa={a['mfa']}")
        if h:
            print(f"  HR         : {h['job_role']} ({h['employment_status']}"
                  f"{', last day ' + h['last_day'] if h['last_day'] else ''}){' - ' + h['notes'] if h['notes'] else ''}")
        else:
            print("  HR         : no HR record (non-person account)")
        print(f"  Last logon : {a['last_logon']} ({idle} day(s) before the review date {REVIEW_DATE})")
        print(f"  Rights     : {', '.join(ents)}")
        print(f"  Not in role: {', '.join(outside) if outside else '-'}"
              f"{'   (no role matrix entry)' if not role else ''}")
        if role and role["conditions"]:
            print(f"  Conditions : {role['conditions']}")
        if a["notes"]:
            print(f"  Notes      : {a['notes']}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Lab 13 mini SIEM rule engine and access-review join.")
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("skeleton", help="create the Lab 13 output files in the pack")
    sub.add_parser("fields", help="list the log sources and their fields")
    run = sub.add_parser("run", help="run the rules in detections.md against the events")
    run.add_argument("--rules", help="path to detections.md (default: the pack copy)")
    sub.add_parser("access", help="print the facts for the access review")
    args = ap.parse_args()
    return {"skeleton": cmd_skeleton, "fields": cmd_fields, "run": cmd_run, "access": cmd_access}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
