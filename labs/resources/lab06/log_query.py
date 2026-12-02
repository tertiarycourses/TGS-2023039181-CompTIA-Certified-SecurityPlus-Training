#!/usr/bin/env python3
"""Lab 6 helper - query the five synthetic Northstar log sources (standard library only, offline).

Run from the repository root:

  python labs/resources/lab06/log_query.py SOURCE [options]

SOURCE is one of: gateway (email_gateway.log), signin (saas_signin.csv),
mailbox (mailbox_audit.json), vpn (vpn_auth.log), web (web_access.log), or all.

  --match TEXT          keep records whose raw text contains TEXT (case-insensitive; repeatable = AND)
  --where FIELD=VALUE   keep records whose FIELD equals VALUE (case-insensitive; repeatable = AND)
  --since / --until     time window, e.g. --since "2026-08-11 09:00" --until 2026-08-12
  --count-by FIELD      count records per value of FIELD instead of printing them
  --distinct FIELD      print the number of distinct values of FIELD, then the values
  --fields              list the field names available in SOURCE
  --limit N             print at most N records (default 60)

Examples:
  python labs/resources/lab06/log_query.py gateway --match northstar-support
  python labs/resources/lab06/log_query.py signin --where user=nurul.huda@northstar.example
  python labs/resources/lab06/log_query.py vpn --where result=fail --count-by src
  python labs/resources/lab06/log_query.py vpn --where src=203.0.113.45 --distinct user
  python labs/resources/lab06/log_query.py web --where status=500
"""
import argparse
import csv
import json
import os
import re
import shlex
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {"gateway": "email_gateway.log", "signin": "saas_signin.csv", "mailbox": "mailbox_audit.json",
         "vpn": "vpn_auth.log", "web": "web_access.log"}
WEB_RE = re.compile(r'(?P<src>\S+) \S+ \S+ \[(?P<day>\d\d)/(?P<mon>\w{3})/(?P<year>\d{4}):(?P<hms>[\d:]+) [^\]]+\] '
                    r'"(?P<method>\S+) (?P<path>\S+) [^"]*" (?P<status>\d{3}) (?P<size>\d+) "[^"]*" "(?P<user_agent>[^"]*)"')
MONTHS = {m: i for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct",
                                      "Nov", "Dec"], 1)}


def iso(t):
    return t.replace("T", " ")[:19]


def kv_line(line):
    head, _, rest = line.partition(" ")
    rec = {"time": iso(head)}
    try:
        tokens = shlex.split(rest)
    except ValueError:
        tokens = rest.split()
    for tok in tokens:
        if "=" in tok:
            k, v = tok.split("=", 1)
            rec[k] = v
    return rec


def load(source):
    path = os.path.join(HERE, FILES[source])
    out = []
    with open(path, encoding="utf-8") as fh:
        if source in ("gateway", "vpn"):
            for line in fh:
                if line.strip() and not line.startswith("#"):
                    rec = kv_line(line.strip())
                    rec["_raw"] = line.strip()
                    out.append(rec)
        elif source == "signin":
            for row in csv.DictReader(fh):
                rec = dict(row)
                rec["time"] = iso(row["timestamp"])
                rec["_raw"] = ",".join(row.values())
                out.append(rec)
        elif source == "mailbox":
            for r in json.load(fh)["records"]:
                rec = {k: (json.dumps(v) if isinstance(v, (dict, list)) else str(v)) for k, v in r.items()}
                rec["time"] = iso(r["time"])
                rec["_raw"] = json.dumps(r)
                out.append(rec)
        elif source == "web":
            for line in fh:
                m = WEB_RE.match(line.strip())
                if not m:
                    continue
                rec = m.groupdict()
                rec["time"] = f"{rec['year']}-{MONTHS[rec['mon']]:02d}-{rec['day']} {rec['hms']}"
                rec["_raw"] = line.strip()
                out.append(rec)
    for r in out:
        r["source"] = FILES[source]
    return out


def main():
    ap = argparse.ArgumentParser(description="Query the Lab 6 synthetic logs.",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("Examples:")[1])
    ap.add_argument("source", choices=list(FILES) + ["all"])
    ap.add_argument("--match", action="append", default=[])
    ap.add_argument("--where", action="append", default=[])
    ap.add_argument("--since")
    ap.add_argument("--until")
    ap.add_argument("--count-by")
    ap.add_argument("--distinct")
    ap.add_argument("--fields", action="store_true")
    ap.add_argument("--limit", type=int, default=60)
    args = ap.parse_args()

    sources = list(FILES) if args.source == "all" else [args.source]
    recs = [r for s in sources for r in load(s)]
    if args.fields:
        names = sorted({k for r in recs for k in r if not k.startswith("_")})
        print("fields: " + ", ".join(names))
        return 0
    for text in args.match:
        recs = [r for r in recs if text.lower() in r["_raw"].lower()]
    for cond in args.where:
        if "=" not in cond:
            ap.error(f"--where needs FIELD=VALUE, got {cond!r}")
        k, v = cond.split("=", 1)
        recs = [r for r in recs if r.get(k, "").lower() == v.lower()]
    if args.since:
        recs = [r for r in recs if r["time"] >= args.since]
    if args.until:
        recs = [r for r in recs if r["time"] <= args.until + ("" if len(args.until) > 10 else " 23:59:59")]
    recs.sort(key=lambda r: r["time"])

    if args.count_by:
        counts = Counter(r.get(args.count_by, "(none)") for r in recs)
        for value, n in counts.most_common():
            print(f"{n:>6}  {value}")
        print(f"{len(recs)} record(s), {len(counts)} distinct value(s) of {args.count_by}")
        return 0
    if args.distinct:
        values = sorted({r.get(args.distinct, "(none)") for r in recs})
        print(f"{len(values)} distinct value(s) of {args.distinct} in {len(recs)} record(s):")
        for v in values:
            print("  " + v)
        return 0
    for r in recs[: args.limit]:
        raw = r["_raw"] if len(r["_raw"]) <= 220 else r["_raw"][:217] + "..."
        print(f"{r['time']}  [{r['source']}]  {raw}")
    print(f"-- {len(recs)} record(s)" + (f", first {args.limit} shown" if len(recs) > args.limit else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
