#!/usr/bin/env python3
"""Lab 5 helper - read Northstar's discovery export and build the attack surface register.

Run from the repository root. Standard library only, offline. It reads only
labs/resources/lab05/discovery_export.json - it does not scan anything.

  python labs/resources/lab05/surface_scan.py list              one line per observation
  python labs/resources/lab05/surface_scan.py show OBS-06       full evidence for one observation
  python labs/resources/lab05/surface_scan.py categories        the SY0-801 2.4 category values
  python labs/resources/lab05/surface_scan.py init              create the register and summary skeletons
  python labs/resources/lab05/surface_scan.py stats             your register ranked by risk

init never overwrites an existing file.
"""
import argparse
import csv
import json
import os
import sys
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PACK = os.path.join("labs", "work", "northstar-security-pack")
FOLDER = "05-attack-surface"
COLUMNS = ["obs_id", "asset", "category", "exposure", "likelihood", "impact", "risk", "owner", "action"]

CATEGORIES = [
    ("unsupported-product", "the vendor no longer publishes fixes for this product or version"),
    ("unpatched-system", "a fix exists from the vendor but has not been applied"),
    ("obsolete-system", "past its useful life: old hardware, dependencies or design kept for one process"),
    ("unmanaged-system", "outside inventory, patching, monitoring or backup; no owner"),
    ("ports-and-services", "unnecessary or insecure listening services and open ports"),
    ("race-condition", "time-of-check (TOC) / time-of-use (TOU) timing flaw in an application"),
    ("malicious-update", "an update channel that would install tampered code without verification"),
    ("hardcoded-secrets", "passwords or keys written into code or configuration"),
    ("unsafe-exception-handling", "errors that leak internals, crash or fail open"),
    ("os-based", "a flaw in the operating system itself (kernel, drivers, system services)"),
    ("virtualization", "a flaw that breaks virtual machine or container isolation"),
    ("zero-day", "exploited before any fix exists"),
    ("cryptographic", "weak algorithms, keys, protocols or certificates"),
    ("unmanaged-stale-credentials", "unused, unowned, shared or never-rotated accounts and secrets"),
    ("rogue-device", "unauthorised hardware connected to the network"),
    ("shadow-it", "technology or services used without IT approval"),
    ("wireless-low-powered", "Wi-Fi, Bluetooth and low-power radio weaknesses"),
    ("llm", "large language model applications: prompts, retrieval, tools and output"),
    ("identity-provider", "weaknesses in the SSO / identity provider that affect every connected app"),
    ("mobile-device", "phones, tablets and handhelds: OS age, enrolment, sideloading"),
    ("misconfiguration", "an insecure setting where a secure option exists"),
    ("public-repository", "code or secrets exposed in a publicly visible code repository"),
    ("public-object-storage", "cloud storage buckets or containers readable by the public"),
]
EXPOSURES = ["internet", "internal", "third-party", "physical", "wireless"]
OWNERS = ["Hannah Lee", "Vikram Nair", "Jason Tan", "Farah Aziz", "Daniel Wong", "Kumar Selvam",
          "Mei Ling Goh", "Rachel Ong", "Ahmad Ismail", "Siti Rahman", "OWNER_TO_CONFIRM"]

SUMMARY = """# Northstar Attack Surface Summary

> Lab 5 - SY0-801 objective 2.4. Fictional scenario; synthetic data only.

## Top five exposures

1. TODO
2. TODO
3. TODO
4. TODO
5. TODO

## Patterns

TODO: what the register shows about how Northstar's attack surface grows (60+ words).

## Links to the threat profile

TODO: connect at least two exposures to actor (A-xx), vector (V-xx) or scenario (S-xx) IDs from 04-threat-landscape/threat_profile.md.
"""


def load():
    with open(os.path.join(HERE, "discovery_export.json"), encoding="utf-8") as fh:
        return json.load(fh)["observations"]


def cmd_list(_args):
    for o in load():
        print(f"{o['id']}  {o['asset'][:48]:<48}  [{o['tool']}]")
    print("\nUse 'show OBS-NN' for the evidence. Classify from the evidence, not the asset name.")
    return 0


def cmd_show(args):
    for o in load():
        if o["id"].upper() == args.obs.upper():
            print(f"{o['id']}  {o['asset']}\nSource : {o['tool']}")
            print(textwrap.fill(o["evidence"], 96, initial_indent="Evidence: ", subsequent_indent="          "))
            return 0
    print(f"ERROR: {args.obs} not found. Run 'list' for the IDs.")
    return 1


def cmd_categories(_args):
    for name, meaning in CATEGORIES:
        print(f"{name:<28} {meaning}")
    print("\nexposure : " + ", ".join(EXPOSURES))
    print("owner    : " + ", ".join(OWNERS))
    print("likelihood and impact: 1-5; risk = likelihood x impact")
    return 0


def cmd_init(args):
    if not os.path.isdir(args.pack):
        sys.exit(f"ERROR: pack folder {args.pack} not found. Complete Lab 1 (pack_index.py init) first.")
    folder = os.path.join(args.pack, FOLDER)
    os.makedirs(folder, exist_ok=True)
    reg = os.path.join(folder, "attack_surface_register.csv")
    summ = os.path.join(folder, "surface_summary.md")
    if os.path.exists(reg):
        print(f"No changes  : {os.path.normpath(reg)} already exists (nothing overwritten).")
    else:
        with open(reg, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(COLUMNS)
            for o in load():
                w.writerow([o["id"], o["asset"]] + [""] * (len(COLUMNS) - 2))
        print(f"CREATED     : {os.path.normpath(reg)}")
    if os.path.exists(summ):
        print(f"No changes  : {os.path.normpath(summ)} already exists (nothing overwritten).")
    else:
        with open(summ, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(SUMMARY)
        print(f"CREATED     : {os.path.normpath(summ)}")
    return 0


def cmd_stats(args):
    reg = os.path.join(args.pack, FOLDER, "attack_surface_register.csv")
    if not os.path.exists(reg):
        sys.exit(f"ERROR: {reg} not found. Run 'init' first.")
    with open(reg, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))

    def risk(r):
        try:
            return int(r.get("risk") or -1)
        except ValueError:
            return -1
    rows.sort(key=risk, reverse=True)
    print(f"{'obs_id':<7} {'risk':>4}  {'category':<28} {'exposure':<11} owner")
    for r in rows:
        print(f"{r.get('obs_id',''):<7} {risk(r):>4}  {r.get('category',''):<28} {r.get('exposure',''):<11} {r.get('owner','')}")
    cats = {r.get("category", "") for r in rows if r.get("category")}
    print(f"\n{len(rows)} rows, {len(cats)} distinct categories. Blank or invalid risk shows as -1.")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Lab 5 attack surface helper.")
    ap.add_argument("--pack", default=DEFAULT_PACK, help="pack folder (default: %(default)s)")
    sub = ap.add_subparsers(dest="command", required=True)
    for name in ("list", "categories", "init", "stats"):
        sub.add_parser(name)
    sh = sub.add_parser("show")
    sh.add_argument("obs", help="observation ID, e.g. OBS-06")
    args = ap.parse_args()
    return {"list": cmd_list, "show": cmd_show, "categories": cmd_categories,
            "init": cmd_init, "stats": cmd_stats}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
