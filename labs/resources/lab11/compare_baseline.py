#!/usr/bin/env python3
"""Compare Northstar server configuration snapshots with the hardening baseline.

Run from the repository root. Standard library only. Deterministic. Fictional data.

  python labs/resources/lab11/compare_baseline.py
      Prints every deviation from hardening_baseline.csv, one line per
      deviation, with a stable deviation ID such as DEV-FS01-B01.

  python labs/resources/lab11/compare_baseline.py --server LEGACY01
      Same, for one server only.

  python labs/resources/lab11/compare_baseline.py --assets
      Merges the three asset sources (CMDB export, network discovery scan,
      EDR console inventory) by hostname and IP and prints where each asset
      was seen. It does not decide anything - that is your job.

  python labs/resources/lab11/compare_baseline.py --skeleton
      Creates 11-hardening-assets/ in the pack with a hardening_report.md
      skeleton and an asset_inventory.csv header. Never overwrites.
"""
import argparse
import csv
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASELINE = os.path.join(HERE, "hardening_baseline.csv")
CONFIGS = os.path.join(HERE, "server_configs")
DEFAULT_FOLDER = os.path.join("labs", "work", "northstar-security-pack", "11-hardening-assets")
INVENTORY_HEADER = ["asset_id", "hostname", "ip", "asset_type", "owner", "in_cmdb", "in_discovery",
                    "in_edr", "finding", "action", "notes"]

SKELETON = """# Hardening and Asset Report - Northstar Retail Group

> Fictional scenario. Sources: labs/resources/lab11/ and labs/resources/scenario_brief.md.

## Summary

TODO: two or three sentences - how many deviations, which servers are worst, what you will fix first.

## Deviation register

| deviation_id | server | setting | action | mitigating_control | owner | target_date |
|---|---|---|---|---|---|---|
| TODO | | | | | | |

## Compensating controls for LEGACY01

TODO: LEGACY01 cannot be brought to baseline. Explain the SY0-801 4.1 techniques that reduce its risk until it is replaced.

## Asset reconciliation notes

TODO: what the three asset sources disagree about, and what each disagreement means for security (4.2).
"""


def load_baseline():
    with open(BASELINE, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_config(path):
    cfg = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            cfg[key.strip()] = value.strip()
    return cfg


def applies(rule, cfg):
    scope = rule["applies_to"]
    if scope == "all":
        return True
    if scope == "windows":
        return cfg.get("os", "").lower().startswith("windows")
    if scope == "servers-without-printing":
        return cfg.get("printing", "no") == "no"
    return False


def deviations(server=None):
    rules = load_baseline()
    found = []
    for path in sorted(glob.glob(os.path.join(CONFIGS, "*.cfg"))):
        cfg = load_config(path)
        host = cfg.get("hostname", os.path.basename(path)[:-4])
        if server and host.upper() != server.upper():
            continue
        for rule in rules:
            if not applies(rule, cfg):
                continue
            actual = cfg.get(rule["setting"], "MISSING")
            if actual != rule["required_value"]:
                found.append(dict(id=f"DEV-{host}-{rule['control_id']}", server=host, setting=rule["setting"],
                                  required=rule["required_value"], actual=actual,
                                  technique=rule["sy0_801_technique"]))
    return found


def read_csv(name):
    with open(os.path.join(HERE, name), newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def merged_assets():
    cmdb, disc, edr = read_csv("cmdb_export.csv"), read_csv("discovery_scan.csv"), read_csv("edr_inventory.csv")
    rows = {}

    def key_for(host, ip):
        for k, r in rows.items():
            if (host and r["hostname"] == host) or (ip and r["ip"] == ip):
                return k
        return host or ip

    for r in cmdb:
        rows[r["hostname"]] = dict(hostname=r["hostname"], ip=r["ip"], cmdb=f"yes ({r['status']})", disc="no", edr="no")
    for r in disc:
        k = key_for(r["reverse_dns"], r["ip"])
        row = rows.setdefault(k, dict(hostname=r["reverse_dns"] or "(no DNS name)", ip=r["ip"], cmdb="no", disc="no", edr="no"))
        row["disc"] = f"yes ({r['mac_vendor']}; ports {r['open_ports']})"
        row["ip"] = row["ip"] or r["ip"]
    for r in edr:
        k = key_for(r["hostname"], "")
        row = rows.setdefault(k, dict(hostname=r["hostname"], ip="", cmdb="no", disc="no", edr="no"))
        row["edr"] = f"yes (last check-in {r['last_checkin']})"
    return list(rows.values())


def skeleton():
    os.makedirs(DEFAULT_FOLDER, exist_ok=True)
    made = []
    rp = os.path.join(DEFAULT_FOLDER, "hardening_report.md")
    if not os.path.exists(rp):
        with open(rp, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(SKELETON)
        made.append(rp)
    ip = os.path.join(DEFAULT_FOLDER, "asset_inventory.csv")
    if not os.path.exists(ip):
        with open(ip, "w", encoding="utf-8", newline="") as fh:
            csv.writer(fh).writerow(INVENTORY_HEADER)
        made.append(ip)
    print(f"Lab folder : {os.path.normpath(DEFAULT_FOLDER)}")
    for p in made:
        print(f"CREATED    : {os.path.normpath(p)}")
    if not made:
        print("No changes : both files already exist (nothing overwritten).")


def main():
    ap = argparse.ArgumentParser(description="Compare server snapshots with the Northstar hardening baseline.")
    ap.add_argument("--server", help="limit the comparison to one hostname")
    ap.add_argument("--assets", action="store_true", help="merge the CMDB, discovery and EDR asset sources")
    ap.add_argument("--skeleton", action="store_true", help="create the Lab 11 output files in the pack")
    args = ap.parse_args()
    if args.skeleton:
        skeleton()
        return 0
    if args.assets:
        print(f"{'hostname':<14} {'ip':<13} {'CMDB':<22} {'discovery':<52} EDR")
        for r in sorted(merged_assets(), key=lambda r: (r["ip"] or "zzz", r["hostname"])):
            print(f"{r['hostname']:<14} {r['ip'] or '-':<13} {r['cmdb']:<22} {r['disc']:<52} {r['edr']}")
        return 0
    devs = deviations(args.server)
    if args.server and not devs:
        print(f"No deviations found for {args.server} (or no snapshot with that hostname).")
    for d in devs:
        print(f"{d['id']:<20} {d['setting']:<22} required={d['required']:<16} actual={d['actual']:<16} [{d['technique']}]")
    servers = sorted({d['server'] for d in devs})
    print(f"\n{len(devs)} deviation(s) across {len(servers)} server(s): {', '.join(servers)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
