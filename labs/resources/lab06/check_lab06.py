#!/usr/bin/env python3
"""Validate the Lab 6 indicator findings (06-malicious-indicators/indicator_findings.md).

Run from the repository root. Standard library only. Deterministic.

  python labs/resources/lab06/check_lab06.py
  python labs/resources/lab06/check_lab06.py path/to/06-malicious-indicators
  python labs/resources/lab06/check_lab06.py --pack labs/work/northstar-security-pack

Checks the sections, a chronological phishing timeline that contains the key
events, the indicator table (SY0-801 IoC types and the key values from the
logs), the VPN and web analysis (sources and counts recomputed from the logs),
the attack classification, detections and limitations. Failures name what is
missing without giving the value. Exit code 0 = PASS, 1 = FAIL.
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PACK = os.path.join("labs", "work", "northstar-security-pack")
FOLDER = "06-malicious-indicators"
LAB = 6
SECTIONS = ["## Incident summary", "## Phishing timeline", "## Indicators of compromise", "## VPN credential attacks",
            "## Web application attacks", "## Attack classification", "## Recommended detections", "## Limitations"]
LOGS = {"email_gateway.log", "saas_signin.csv", "mailbox_audit.json", "vpn_auth.log", "web_access.log"}
IOC_TYPES = {"hash", "ip-address", "domain", "malicious-process", "file-system-artifact", "timestamp",
             "log-manipulation", "excessive-resource-consumption", "plaintext-string", "account-lockout",
             "impossible-travel", "concurrent-sessions"}
REQUIRED_IOCS = ["hash", "ip-address", "domain", "impossible-travel", "concurrent-sessions", "account-lockout"]
CATEGORIES = {"phishing", "spear-phishing", "whaling", "smishing", "vishing", "quishing", "impersonation",
              "deepfake", "password-spraying", "brute-force", "user-enumeration", "replay", "mfa-bypass",
              "injection", "buffer-overflow", "privilege-escalation", "forgery", "directory-traversal",
              "ddos", "protocol-downgrade", "rogue", "sniffing", "spoofing", "on-path", "dns-attack",
              "ransomware", "trojan", "spyware", "keylogger", "fileless-malware"}
REQUIRED_CATS = [("phishing or spear-phishing", {"phishing", "spear-phishing"}), ("impersonation", {"impersonation"}),
                 ("password-spraying", {"password-spraying"}), ("brute-force", {"brute-force"}),
                 ("user-enumeration", {"user-enumeration"}), ("injection", {"injection"}),
                 ("directory-traversal", {"directory-traversal"})]
TIME_RE = re.compile(r"(\d{4}-\d\d-\d\d)[ T](\d\d:\d\d)(?::\d\d)?")


def norm(v):
    return re.sub(r"[\s_/]+", "-", (v or "").strip().lower()).strip("-")


def words(s):
    return len(re.findall(r"[A-Za-z]{2,}", s or ""))


def section(text, heading):
    if heading not in text:
        return ""
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def table(body):
    rows = []
    for ln in body.splitlines():
        s = ln.strip()
        if s.startswith("|") and not re.fullmatch(r"\|[\s:|-]+\|", s):
            cells = [c.strip() for c in s.strip("|").split("|")]
            rows.append(cells)
    return rows[1:] if rows else []          # drop the header row


def log_facts():
    """Recompute the facts the analysis must contain from the synthetic logs."""
    vpn = open(os.path.join(HERE, "vpn_auth.log"), encoding="utf-8").read()
    gw = open(os.path.join(HERE, "email_gateway.log"), encoding="utf-8").read()
    fails = re.findall(r"user=(\S+) src=(\S+) result=fail reason=(\S+)", vpn)
    by_src = {}
    for user, src, reason in fails:
        by_src.setdefault(src, []).append((user, reason))
    spray_src = max(by_src, key=lambda s: len({u for u, _ in by_src[s]}))
    spray_users = {u for u, _ in by_src[spray_src]}
    unknown = {u for u, r in by_src[spray_src] if r == "unknown_user"}
    brute_src = max((s for s in by_src if s != spray_src), key=lambda s: len(by_src[s]))
    brute_user = by_src[brute_src][0][0]
    hash_m = re.search(r"verdict=malicious", gw) and re.search(r"sha256=([0-9a-f]{64})", gw)
    return {"spray_src": spray_src, "spray_n": len(spray_users), "unknown_n": len(unknown),
            "brute_src": brute_src, "brute_user": brute_user, "hash": hash_m.group(1) if hash_m else "",
            "phish_domain": "northstar-support.example", "attacker_ip": "198.51.100.77",
            "web_src": "198.51.100.23", "first_attacker_signin": "2026-08-11 09:31", "delivery": "2026-08-11 09:12"}


def main():
    ap = argparse.ArgumentParser(description="Validate the Lab 6 indicator findings.")
    ap.add_argument("folder", nargs="?", help=f"lab folder (default: <pack>/{FOLDER})")
    ap.add_argument("--pack", default=DEFAULT_PACK, help="pack folder (default: %(default)s)")
    args = ap.parse_args()
    folder = args.folder or os.path.join(args.pack, FOLDER)
    F = log_facts()
    results = []

    def check(name, ok, why=""):
        results.append((name, bool(ok), why))

    path = os.path.join(folder, "indicator_findings.md")
    exists = os.path.isfile(path)
    check("indicator_findings.md exists", exists, f"not found in {folder} - run findings_kit.py init")
    text = open(path, encoding="utf-8").read() if exists else ""
    for h in SECTIONS:
        check(f"section '{h[3:]}' present", h in text, "restore the heading from the skeleton")
    check("no TODO placeholders remain", exists and "TODO" not in text, f"{text.count('TODO')} TODO(s) left")
    check("incident summary has at least 60 words", words(section(text, "## Incident summary")) >= 60,
          f"{words(section(text, '## Incident summary'))} words")

    # --- timeline
    tl_body = section(text, "## Phishing timeline")
    tl = table(tl_body)
    check("timeline has at least 10 events", len(tl) >= 10, f"{len(tl)} rows")
    times, bad_time, bad_src = [], [], []
    for r in tl:
        m = TIME_RE.search(r[0]) if r else None
        if not m:
            bad_time.append(r[0] if r else "?")
        else:
            times.append(f"{m.group(1)} {m.group(2)}")
        src = r[1].strip("` ").lower() if len(r) > 1 else ""
        if not any(src.startswith(x.split(".")[0]) for x in LOGS):
            bad_src.append(r[0] if r else "?")
    check("every timeline time is written YYYY-MM-DD HH:MM", tl and not bad_time, ", ".join(bad_time[:3]))
    check("every timeline source is one of the five log files", tl and not bad_src, ", ".join(bad_src[:3]))
    check("timeline is in chronological order", times and times == sorted(times), "sort the rows by time")
    check("timeline starts with the phishing campaign reaching Northstar",
          times and "2026-08-11 00:00" <= min(times) <= F["delivery"], "what is the first related gateway event?")
    for label, pat in (("the lookalike phishing domain", re.escape(F["phish_domain"])),
                       ("the attacker's sign-in IP address", re.escape(F["attacker_ip"])),
                       ("the attacker's first successful sign-in time", re.escape(F["first_attacker_signin"])),
                       ("the inbox rule creation", r"inbox[ -]?rule"),
                       ("the email sent to the supplier", r"harbourhome"),
                       ("the containment action", r"password[ _-]?reset|reset the password|remove-inboxrule")):
        check(f"timeline includes {label}", re.search(pat, tl_body, re.I), "search the logs again")

    # --- IoCs
    ioc_body = section(text, "## Indicators of compromise")
    iocs = table(ioc_body)
    check("indicator table has at least 8 rows", len(iocs) >= 8, f"{len(iocs)} rows")
    bad = [r[0] for r in iocs if not r or norm(r[0]) not in IOC_TYPES]
    check("ioc_type uses the SY0-801 indicator names", iocs and not bad, ", ".join(bad[:4]))
    unsourced = [r[1] if len(r) > 1 else "?" for r in iocs
                 if len(r) < 4 or r[2].strip("` ").lower() not in LOGS or words(r[3]) < 3]
    check("every indicator names its source log and what it shows", iocs and not unsourced, ", ".join(unsourced[:3]))
    types = {norm(r[0]) for r in iocs if r} & IOC_TYPES
    check("at least 6 different indicator types", len(types) >= 6, f"{len(types)} found")
    for need in REQUIRED_IOCS:
        check(f"indicators include {need}", need in types, "it is present in the logs")
    check("the quarantined attachment's hash is recorded", F["hash"] and F["hash"] in ioc_body, "copy it exactly")
    check("the attacker IP and lookalike domain are recorded",
          F["attacker_ip"] in ioc_body and F["phish_domain"] in ioc_body, "both are indicators")

    # --- VPN
    vpn = section(text, "## VPN credential attacks")
    check("VPN analysis names the spraying source", F["spray_src"] in vpn, "which source failed against many users?")
    check("VPN analysis states how many accounts the spraying source tried",
          re.search(rf"\b{F['spray_n']}\b", vpn), "count the distinct usernames for that source")
    check("VPN analysis states how many of those usernames do not exist",
          re.search(rf"\b{F['unknown_n']}\b", vpn), "count the unknown_user responses")
    check("VPN analysis names the brute-force source and its target",
          F["brute_src"] in vpn and F["brute_user"] in vpn, "which source hit one account many times?")
    for term, pat in (("password spraying", r"spray"), ("brute force", r"brute"),
                      ("user enumeration", r"enumerat"), ("account lockout", r"lock")):
        check(f"VPN analysis explains {term}", re.search(pat, vpn, re.I), "use the SY0-801 term")

    # --- web
    web = section(text, "## Web application attacks")
    check("web analysis names the attacking source", F["web_src"] in web, "search web_access.log")
    check("web analysis names the attack tool from its user agent", re.search(r"sqlmap", web, re.I),
          "a plaintext string in the log identifies it")
    check("web analysis covers injection and directory traversal",
          re.search(r"inject", web, re.I) and re.search(r"travers", web, re.I), "both appear in the log")
    check("web analysis explains which responses need follow-up (500 and 200)",
          re.search(r"\b500\b", web) and re.search(r"\b200\b", web), "not every probe was blocked")

    # --- classification
    cls = table(section(text, "## Attack classification"))
    check("classification has at least 7 findings", len(cls) >= 7, f"{len(cls)} rows")
    bad = [r[0] for r in cls if len(r) < 3 or norm(r[1]) not in CATEGORIES]
    check("sy0_801_category uses the SY0-801 attack names", cls and not bad, ", ".join(bad[:4]))
    uncited = [r[0] for r in cls if len(r) >= 3 and not any(lg.split(".")[0] in r[2].lower() for lg in LOGS)]
    check("every classification cites a log file", cls and not uncited, ", ".join(uncited[:4]))
    cats = {norm(r[1]) for r in cls if len(r) >= 2}
    for label, ok_set in REQUIRED_CATS:
        check(f"classification includes {label}", cats & ok_set, "a finding in the logs fits it")

    det = [ln for ln in section(text, "## Recommended detections").splitlines() if re.match(r"\s*[-*] \S", ln)]
    check("at least 4 recommended detections", len(det) >= 4 and all(words(d) >= 6 for d in det),
          f"{len(det)} bullet(s)")
    check("limitations section has at least 40 words", words(section(text, "## Limitations")) >= 40,
          f"{words(section(text, '## Limitations'))} words")

    readme = os.path.join(os.path.dirname(os.path.abspath(folder)), "README.md")
    if os.path.isfile(readme) and "<!-- INDEX:START -->" in open(readme, encoding="utf-8").read():
        idx = open(readme, encoding="utf-8").read()
        check(f"pack README index has a row for Lab {LAB}",
              re.search(rf"^\|\s*{LAB}\s*\|\s*{FOLDER}\s*\|", idx, re.M), "run pack_index.py add")

    fails = 0
    for name, ok, why in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok or not why else f"  -> {why}"))
        fails += 0 if ok else 1
    print(f"RESULT: {'PASS' if fails == 0 else 'FAIL'} - {fails} failure(s) in {len(results)} checks")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
