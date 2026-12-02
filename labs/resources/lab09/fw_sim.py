#!/usr/bin/env python3
"""Zone firewall rule simulator for Lab 9 (first match wins, implicit deny).

Run from the repository root. Standard library only. Deterministic. Fictional data.
It reads CSV files only; it never touches a real network or firewall.

  python labs/resources/lab09/fw_sim.py --rules RULES.csv
      Replays every required flow (flow_requirements.csv, expected ALLOW) and the
      sample probes (probe_flows.csv, expected DENY), then lints the rule set.

  python labs/resources/lab09/fw_sim.py --rules RULES.csv --src GUEST_WIFI --dst POS --service tcp/443
      Evaluates one flow and shows which rule decided it.

Rule file columns: rule_id,action,src_zone,dst_zone,service,justification
  action  allow | deny
  zones   a zone from zones.csv, or any
  service tcp/PORT, udp/PORT, or any
Rules are evaluated top to bottom; the first matching rule decides. If no rule
matches, the flow is denied (implicit deny).
"""
import argparse
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
COLUMNS = ["rule_id", "action", "src_zone", "dst_zone", "service", "justification"]
SERVICE_RE = re.compile(r"^(?:(?:tcp|udp)/\d{1,5}|any)$")
DEFAULT_RULES = os.path.join("labs", "work", "northstar-security-pack", "09-network-security", "firewall_rules.csv")


def zones():
    with open(os.path.join(HERE, "zones.csv"), encoding="utf-8", newline="") as fh:
        return [r["zone"] for r in csv.DictReader(fh)]


def read_csv(name):
    with open(os.path.join(HERE, name), encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def load_rules(path):
    """Return (header, rules). rules is a list of dicts with stripped values."""
    with open(path, encoding="utf-8-sig", newline="") as fh:
        reader = csv.reader(fh)
        rows = [r for r in reader if any(c.strip() for c in r)]
    if not rows:
        return [], []
    header = [c.strip() for c in rows[0]]
    rules = []
    for r in rows[1:]:
        cells = [c.strip() for c in r] + [""] * (len(COLUMNS) - len(r))
        rule = dict(zip(COLUMNS, cells[:len(COLUMNS)]))
        rule["action"] = rule["action"].lower()
        rule["service"] = rule["service"].lower()
        rules.append(rule)
    return header, rules


def matches(field, value):
    return field == "any" or field == value


def evaluate(rules, src, dst, service):
    """First match wins; no match = implicit deny. Returns (action, rule_id or None)."""
    for r in rules:
        if matches(r["src_zone"], src) and matches(r["dst_zone"], dst) and matches(r["service"], service):
            return r["action"], r["rule_id"]
    return "deny", None


def covers(a, b):
    return a == "any" or a == b


def shadowed(rules):
    """Rules that can never match because an earlier rule matches everything they match."""
    out = []
    for j, rj in enumerate(rules):
        for ri in rules[:j]:
            if covers(ri["src_zone"], rj["src_zone"]) and covers(ri["dst_zone"], rj["dst_zone"]) \
                    and covers(ri["service"], rj["service"]):
                out.append((rj["rule_id"], ri["rule_id"]))
                break
    return out


def lint(header, rules):
    """Return a list of (check, ok, detail) hygiene results."""
    known = set(zones()) | {"any"}
    res = []
    ids = [r["rule_id"] for r in rules]
    res.append(("header is rule_id,action,src_zone,dst_zone,service,justification", header == COLUMNS,
                "copy the header from the template"))
    res.append(("rule IDs present and unique", rules and all(ids) and len(ids) == len(set(ids)),
                "every rule needs its own rule_id"))
    bad = [r["rule_id"] for r in rules if r["action"] not in ("allow", "deny")]
    res.append(("every action is allow or deny", not bad, ", ".join(bad[:4])))
    bad = [r["rule_id"] for r in rules if r["src_zone"] not in known or r["dst_zone"] not in known]
    res.append(("every zone is a zone from zones.csv or any", not bad, ", ".join(bad[:4])))
    bad = [r["rule_id"] for r in rules if not SERVICE_RE.match(r["service"])]
    res.append(("every service is tcp/PORT, udp/PORT or any", not bad, ", ".join(bad[:4])))
    bad = [r["rule_id"] for r in rules if len(re.findall(r"[A-Za-z]{2,}", r["justification"])) < 3]
    res.append(("every rule has a justification of 3+ words", rules and not bad, ", ".join(bad[:4])))
    last = rules[-1] if rules else None
    res.append(("the last rule is deny,any,any,any (logged default deny)",
                last is not None and (last["action"], last["src_zone"], last["dst_zone"], last["service"]) ==
                ("deny", "any", "any", "any"), "end the rule set with an explicit deny-all"))
    bad = [r["rule_id"] for r in rules if r["action"] == "allow" and r["service"] == "any"]
    res.append(("no allow rule uses service any", not bad, ", ".join(bad[:4])))
    bad = [r["rule_id"] for r in rules if r["action"] == "allow" and r["src_zone"] == "any" and r["dst_zone"] == "any"]
    res.append(("no allow rule uses any as both source and destination", not bad, ", ".join(bad[:4])))
    sh = shadowed(rules)
    res.append(("every rule is reachable (none shadowed by an earlier rule)", not sh,
                ", ".join(f"{a} hidden by {b}" for a, b in sh[:4])))
    return res


def main():
    ap = argparse.ArgumentParser(description="Replay flows against a zone firewall rule set (first match, implicit deny).")
    ap.add_argument("--rules", default=DEFAULT_RULES, help="rule CSV (default: %(default)s)")
    ap.add_argument("--src", help="source zone of one flow to test")
    ap.add_argument("--dst", help="destination zone of one flow to test")
    ap.add_argument("--service", help="service of one flow to test, e.g. tcp/443")
    args = ap.parse_args()
    if not os.path.exists(args.rules):
        sys.exit(f"ERROR: {args.rules} not found.")
    header, rules = load_rules(args.rules)

    if args.src or args.dst or args.service:
        if not (args.src and args.dst and args.service):
            sys.exit("ERROR: give --src, --dst and --service together.")
        action, rid = evaluate(rules, args.src, args.dst, args.service.lower())
        print(f"{args.src} -> {args.dst} {args.service}: {action.upper()} "
              f"({'rule ' + rid if rid else 'no rule matched - implicit deny'})")
        return 0

    print(f"Rule set: {args.rules} ({len(rules)} rule(s))\n")
    print("Required flows (expected ALLOW)")
    bad = 0
    for f in read_csv("flow_requirements.csv"):
        action, rid = evaluate(rules, f["src_zone"], f["dst_zone"], f["service"])
        ok = action == "allow"
        bad += not ok
        print(f"  {'ok  ' if ok else 'MISS'} {f['flow_id']} {f['src_zone']:>12} -> {f['dst_zone']:<12} {f['service']:<10} "
              f"{action.upper():<5} {('by ' + rid) if rid else '(implicit deny)'}")
    print("\nSample probes (expected DENY) - the checker uses more")
    for p in read_csv("probe_flows.csv"):
        action, rid = evaluate(rules, p["src_zone"], p["dst_zone"], p["service"])
        ok = action == "deny"
        bad += not ok
        print(f"  {'ok  ' if ok else 'LEAK'} {p['probe_id']} {p['src_zone']:>12} -> {p['dst_zone']:<12} {p['service']:<10} "
              f"{action.upper():<5} {('by ' + rid) if rid else '(implicit deny)'}  [{p['policy']}]")
    print("\nRule hygiene")
    for name, ok, why in lint(header, rules):
        bad += not ok
        print(f"  {'ok  ' if ok else 'FIX '} {name}" + ("" if ok or not why else f"  -> {why}"))
    print(f"\n{bad} problem(s) found.")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
