#!/usr/bin/env python3
"""Validate the Lab 9 network security pack folder (09-network-security).

Run from the repository root. Standard library only. Deterministic. Fictional data.

  python labs/resources/lab09/check_lab09.py --init
      Creates labs/work/northstar-security-pack/09-network-security/ with working
      copies of firewall_rules.csv and segmentation_design.md from the templates.
      Never overwrites an existing file.

  python labs/resources/lab09/check_lab09.py [FOLDER]
      Validates FOLDER/firewall_rules.csv and FOLDER/segmentation_design.md
      (default FOLDER: labs/work/northstar-security-pack/09-network-security).

The rule set is replayed with fw_sim.py semantics: top to bottom, first match
wins, no match = implicit deny. Every required business flow must be allowed and
every forbidden flow (derived from segmentation_policy.md) must be denied. Each
failure names the flow, never the rule you should write. Exit 0 = PASS, 1 = FAIL.
"""
import argparse
import os
import re
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fw_sim import COLUMNS, evaluate, lint, load_rules, read_csv, zones  # noqa: E402

DEFAULT = os.path.join("labs", "work", "northstar-security-pack", "09-network-security")
RULES, DESIGN = "firewall_rules.csv", "segmentation_design.md"
MAX_ALLOW = 24

# Forbidden flows: (id, src, dst, service, policy statement)
FORBIDDEN = [
    ("FX-01", "GUEST_WIFI", "POS", "tcp/443", "P1"),
    ("FX-02", "GUEST_WIFI", "DATA_CENTRE", "tcp/445", "P1"),
    ("FX-03", "GUEST_WIFI", "DATA_CENTRE", "udp/53", "P1"),
    ("FX-04", "GUEST_WIFI", "HO_STAFF", "tcp/3389", "P1"),
    ("FX-05", "GUEST_WIFI", "MGMT", "tcp/22", "P1"),
    ("FX-06", "STORE", "POS", "tcp/22", "P3"),
    ("FX-07", "STORE", "POS", "tcp/443", "P3"),
    ("FX-08", "STORE", "INTERNET", "tcp/443", "P3"),
    ("FX-09", "POS", "INTERNET", "tcp/443", "P2"),
    ("FX-10", "POS", "DATA_CENTRE", "tcp/445", "P2"),
    ("FX-11", "VENDOR_VPN", "DATA_CENTRE", "tcp/3389", "P5"),
    ("FX-12", "VENDOR_VPN", "DATA_CENTRE", "tcp/445", "P5"),
    ("FX-13", "VENDOR_VPN", "DATA_CENTRE", "tcp/8443", "P5"),
    ("FX-14", "VENDOR_VPN", "POS", "tcp/22", "P5"),
    ("FX-15", "VENDOR_VPN", "HO_STAFF", "tcp/3389", "P5"),
    ("FX-16", "VENDOR_VPN", "MGMT", "tcp/22", "P5"),
    ("FX-17", "WAREHOUSE_OT", "INTERNET", "tcp/443", "P4"),
    ("FX-18", "WAREHOUSE_OT", "DATA_CENTRE", "tcp/445", "P4"),
    ("FX-19", "INTERNET", "WAREHOUSE_OT", "tcp/44818", "P4"),
    ("FX-20", "INTERNET", "DATA_CENTRE", "tcp/3389", "P7"),
    ("FX-21", "INTERNET", "POS", "tcp/443", "P7"),
    ("FX-22", "INTERNET", "DMZ_CLOUD", "tcp/22", "P7"),
    ("FX-23", "DMZ_CLOUD", "DATA_CENTRE", "tcp/1433", "P8"),
    ("FX-24", "DMZ_CLOUD", "DATA_CENTRE", "tcp/443", "P8"),
    ("FX-25", "HO_STAFF", "WAREHOUSE_OT", "tcp/44818", "P9"),
    ("FX-26", "HO_STAFF", "DATA_CENTRE", "tcp/3389", "P6"),
    ("FX-27", "HO_STAFF", "DATA_CENTRE", "tcp/22", "P6"),
    ("FX-28", "HO_STAFF", "POS", "tcp/22", "P9"),
    ("FX-29", "HO_STAFF", "INTERNET", "tcp/25", "P9"),
    ("FX-30", "DATA_CENTRE", "INTERNET", "tcp/22", "P10"),
]

SECTIONS = ["## Zones and trust levels", "## Device placement", "## Zero Trust and secure access",
            "## Vendor access", "## Failure modes", "## Identity management"]
CONTENT = [  # (section, check name, list of patterns that must ALL appear)
    ("## Device placement", "device placement covers the firewall and the WAF", [r"firewall", r"\bWAF\b"]),
    ("## Device placement", "device placement covers IDS/IPS and out-of-band management",
     [r"\bIDS\b|\bIPS\b", r"out-of-band|\bjump\b"]),
    ("## Zero Trust and secure access", "Zero Trust section covers MFA", [r"\bMFA\b|multifactor"]),
    ("## Zero Trust and secure access", "Zero Trust section covers device inventory and health",
     [r"inventor", r"health|posture"]),
    ("## Zero Trust and secure access", "Zero Trust section covers SSE or ZTNA", [r"\bSSE\b|\bZTNA\b"]),
    ("## Zero Trust and secure access", "secure access covers VPN tunnels and secure file transfer",
     [r"\bVPN\b|tunnel", r"SFTP|file transfer"]),
    ("## Vendor access", "vendor access names ConveyTech and the shared password", [r"ConveyTech", r"shared"]),
    ("## Vendor access", "vendor access uses named accounts with MFA", [r"named|individual", r"\bMFA\b|multifactor"]),
    ("## Failure modes", "failure modes decide both fail-closed and fail-open", [r"fail(?:s|ed)?[- ]closed", r"fail(?:s|ed)?[- ]open"]),
    ("## Identity management", "identity section covers gMSAs", [r"gMSA"]),
    ("## Identity management", "identity section covers least privilege access accounts", [r"least privilege"]),
    ("## Identity management", "identity section covers privilege creep", [r"privilege creep"]),
]


def section(text, heading):
    if heading not in text:
        return ""
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def words(text):
    return len(re.findall(r"[A-Za-z][A-Za-z'-]+", text))


def cmd_init(folder):
    os.makedirs(folder, exist_ok=True)
    for src, dst in (("firewall_rules_template.csv", RULES), ("segmentation_design_template.md", DESIGN)):
        target = os.path.join(folder, dst)
        if os.path.exists(target):
            print(f"No changes  : {os.path.normpath(target)} already exists (nothing overwritten).")
        else:
            shutil.copyfile(os.path.join(HERE, src), target)
            print(f"CREATED     : {os.path.normpath(target)}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Validate the Lab 9 firewall rules and segmentation design.")
    ap.add_argument("folder", nargs="?", default=DEFAULT, help="lab folder (default: %(default)s)")
    ap.add_argument("--init", action="store_true", help="create the folder and working copies from the templates")
    args = ap.parse_args()
    if args.init:
        return cmd_init(args.folder)

    results = []

    def check(name, ok, why=""):
        results.append((name, bool(ok), why))

    # ---------------------------------------------------------------- rules
    rpath = os.path.join(args.folder, RULES)
    have_rules = os.path.exists(rpath)
    header, rules = load_rules(rpath) if have_rules else ([], [])
    usable = have_rules and header == COLUMNS and len(rules) >= 2
    check(f"{RULES} exists", have_rules, "run check_lab09.py --init, or check the folder path")
    check("rule set has rules beyond the default deny", usable, f"{len(rules)} rule(s) loaded")
    for name, ok, why in lint(header, rules):
        check(name, ok, why)
    n_allow = sum(r["action"] == "allow" for r in rules)
    check(f"allow rules are tight (1-{MAX_ALLOW} allow rules)", 1 <= n_allow <= MAX_ALLOW, f"{n_allow} allow rule(s)")

    for f in read_csv("flow_requirements.csv"):
        action, rid = evaluate(rules, f["src_zone"], f["dst_zone"], f["service"])
        check(f"required {f['flow_id']} {f['src_zone']} -> {f['dst_zone']} {f['service']} is allowed",
              usable and action == "allow", f"denied by {rid}" if rid else "no rule matches (implicit deny)")
    for fid, src, dst, svc, pol in FORBIDDEN:
        action, rid = evaluate(rules, src, dst, svc)
        check(f"forbidden {fid} {src} -> {dst} {svc} is denied ({pol})", usable and action == "deny",
              f"allowed by {rid}" if usable else "no usable rule set loaded")

    # ---------------------------------------------------------------- design
    dpath = os.path.join(args.folder, DESIGN)
    have_design = os.path.exists(dpath)
    text = open(dpath, encoding="utf-8").read() if have_design else ""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)  # template guidance is not your answer
    check(f"{DESIGN} exists", have_design, "run check_lab09.py --init")
    for h in SECTIONS:
        check(f"design section '{h[3:]}' present", h in text, "restore the heading from the template")
    check("no TODO placeholders remain in the design", have_design and "TODO" not in text,
          f"{text.count('TODO')} TODO(s) left" if have_design else "file missing")
    short = [h[3:] for h in SECTIONS if words(section(text, h)) < 40]
    check("every design section has 40+ words", have_design and not short, ", ".join(short))
    zsec = section(text, "## Zones and trust levels")
    missing = [z for z in zones() if not re.search(rf"\b{z}\b", zsec)]
    check("zones section describes all 11 zones by name", not missing, f"{len(missing)} zone(s) not described")
    for sec, name, patterns in CONTENT:
        body = section(text, sec)
        check(name, all(re.search(p, body, re.I) for p in patterns), "add it to that section")

    fails = 0
    for name, ok, why in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok or not why else f"  -> {why}"))
        fails += 0 if ok else 1
    print(f"RESULT: {'PASS' if fails == 0 else 'FAIL'} - {fails} failure(s) in {len(results)} checks")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
