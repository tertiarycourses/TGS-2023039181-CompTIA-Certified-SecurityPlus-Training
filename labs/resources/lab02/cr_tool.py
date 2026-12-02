#!/usr/bin/env python3
"""Lab 2 helper - prepare and research the guest Wi-Fi change request.

Run from the repository root. Standard library only. Deterministic. Fictional data.

  python labs/resources/lab02/cr_tool.py init       copy the change request template into the pack
  python labs/resources/lab02/cr_tool.py network    show current and proposed network segments
  python labs/resources/lab02/cr_tool.py deps       show the dependency map (decide which are affected)
  python labs/resources/lab02/cr_tool.py windows    show the change calendar (windows, freeze, other changes)
  python labs/resources/lab02/cr_tool.py tests      show the staging test results
"""
import argparse
import csv
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PACK = os.path.join("labs", "work", "northstar-security-pack")


def show(name, cols):
    with open(os.path.join(HERE, name), encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    widths = {c: max(len(c), *(len(r[c]) for r in rows)) for c in cols}
    widths = {c: min(w, 60) for c, w in widths.items()}
    print("  ".join(c.ljust(widths[c]) for c in cols))
    print("  ".join("-" * widths[c] for c in cols))
    for r in rows:
        print("  ".join(r[c][:widths[c]].ljust(widths[c]) for c in cols))
    print(f"\n{len(rows)} row(s) from labs/resources/lab02/{name}")
    return 0


def cmd_init(args):
    folder = os.path.join(args.pack, "02-change-management")
    if not os.path.exists(os.path.join(args.pack, "README.md")):
        sys.exit("ERROR: pack not found. Run Lab 1 step 1 first: python labs/resources/lab01/pack_index.py init")
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, "change_request.md")
    if os.path.exists(target):
        print(f"No changes  : {os.path.normpath(target)} already exists (nothing overwritten).")
        return 0
    shutil.copyfile(os.path.join(HERE, "change_request_template.md"), target)
    print(f"CREATED     : {os.path.normpath(target)}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Lab 2 change request helper.")
    ap.add_argument("--pack", default=DEFAULT_PACK, help="pack folder (default: %(default)s)")
    ap.add_argument("command", choices=["init", "network", "deps", "windows", "tests"])
    args = ap.parse_args()
    if args.command == "init":
        return cmd_init(args)
    if args.command == "network":
        return show("network_current.csv", ["segment", "ssid_or_vlan", "subnet", "routed_on", "status"])
    if args.command == "deps":
        return show("dependency_map.csv", ["dep_id", "consumer", "provider", "current_path"])
    if args.command == "windows":
        return show("change_calendar.csv", ["entry_id", "type", "date", "start_sgt", "end_sgt", "description"])
    return show("staging_test_results.csv", ["test_id", "test", "result", "notes"])


if __name__ == "__main__":
    sys.exit(main())
