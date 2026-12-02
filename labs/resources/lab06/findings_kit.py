#!/usr/bin/env python3
"""Lab 6 helper - create the indicator findings skeleton and print the allowed values.

Run from the repository root. Standard library only, offline.

  python labs/resources/lab06/findings_kit.py init     create 06-malicious-indicators/indicator_findings.md
  python labs/resources/lab06/findings_kit.py vocab    allowed ioc_type and sy0_801_category values

init never overwrites an existing file.
"""
import argparse
import os
import sys

DEFAULT_PACK = os.path.join("labs", "work", "northstar-security-pack")
FOLDER = "06-malicious-indicators"
IOC_TYPES = ["hash", "ip-address", "domain", "malicious-process", "file-system-artifact", "timestamp",
             "log-manipulation", "excessive-resource-consumption", "plaintext-string", "account-lockout",
             "impossible-travel", "concurrent-sessions"]
CATEGORIES = ["phishing", "spear-phishing", "whaling", "smishing", "vishing", "quishing", "impersonation",
              "deepfake", "password-spraying", "brute-force", "user-enumeration", "replay", "mfa-bypass",
              "injection", "buffer-overflow", "privilege-escalation", "forgery", "directory-traversal",
              "ddos", "protocol-downgrade", "rogue", "sniffing", "spoofing", "on-path", "dns-attack",
              "ransomware", "trojan", "spyware", "keylogger", "fileless-malware"]
LOGS = ["email_gateway.log", "saas_signin.csv", "mailbox_audit.json", "vpn_auth.log", "web_access.log"]

SKELETON = """# Northstar Indicator Findings

> Lab 6 - SY0-801 objective 2.5. Fictional scenario; synthetic logs only.
> Cite the log file for every statement: email_gateway.log, saas_signin.csv, mailbox_audit.json,
> vpn_auth.log or web_access.log. Times are SGT, written as YYYY-MM-DD HH:MM.

## Incident summary

TODO: 60+ words - what happened in the phishing incident, to whom, for how long, and how it was stopped.

## Phishing timeline

| time_sgt | source | event | indicator |
|---|---|---|---|
| TODO | TODO | TODO | TODO |

## Indicators of compromise

| ioc_type | value | source_log | what_it_shows |
|---|---|---|---|
| TODO | TODO | TODO | TODO |

## VPN credential attacks

TODO: the two attacking sources in vpn_auth.log, how many accounts each one tried, how many of the
usernames tried do not exist, and what each pattern means.

## Web application attacks

TODO: the attacking source in web_access.log, its tooling, what it attempted and which responses need follow-up.

## Attack classification

| finding | sy0_801_category | evidence |
|---|---|---|
| TODO | TODO | TODO |

## Recommended detections

- TODO

## Limitations

TODO
"""


def cmd_init(args):
    if not os.path.isdir(args.pack):
        sys.exit(f"ERROR: pack folder {args.pack} not found. Complete Lab 1 (pack_index.py init) first.")
    folder = os.path.join(args.pack, FOLDER)
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, "indicator_findings.md")
    if os.path.exists(target):
        print(f"No changes  : {os.path.normpath(target)} already exists (nothing overwritten).")
        return 0
    with open(target, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(SKELETON)
    print(f"CREATED     : {os.path.normpath(target)}")
    return 0


def cmd_vocab(_args):
    print("ioc_type         : " + ", ".join(IOC_TYPES))
    print("sy0_801_category : " + ", ".join(CATEGORIES))
    print("source / log     : " + ", ".join(LOGS))
    return 0


def main():
    ap = argparse.ArgumentParser(description="Lab 6 findings kit.")
    ap.add_argument("--pack", default=DEFAULT_PACK, help="pack folder (default: %(default)s)")
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    sub.add_parser("vocab")
    args = ap.parse_args()
    return {"init": cmd_init, "vocab": cmd_vocab}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
