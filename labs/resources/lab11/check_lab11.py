#!/usr/bin/env python3
"""Validate Lab 11 - hardening_report.md and asset_inventory.csv.

Run from the repository root. Standard library only. Deterministic.

  python labs/resources/lab11/check_lab11.py
  python labs/resources/lab11/check_lab11.py labs/work/northstar-security-pack/11-hardening-assets

The checker recomputes the deviations and the asset sources itself, so it
names what is wrong without printing the expected value. If the folder sits
inside a pack whose README.md has an evidence index, it also checks that
Lab 11 is listed. Exit code 0 = PASS, 1 = FAIL.
"""
import argparse
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import compare_baseline  # noqa: E402  (same folder, standard library only)

DEFAULT = os.path.join("labs", "work", "northstar-security-pack", "11-hardening-assets")
PEOPLE = {"Hannah Lee", "Vikram Nair", "Jason Tan", "Farah Aziz", "Daniel Wong", "Kumar Selvam",
          "Mei Ling Goh", "Rachel Ong", "Ahmad Ismail", "Siti Rahman", "OWNER_TO_CONFIRM"}
SECTIONS = ["## Summary", "## Deviation register", "## Compensating controls for LEGACY01",
            "## Asset reconciliation notes"]
TABLE_HEADER = "| deviation_id | server | setting | action | mitigating_control | owner | target_date |"
ACTIONS = {"remediate", "compensate", "exception"}
FINDINGS = {"ok", "not-in-cmdb", "rogue-device", "decommissioned-but-live", "disposed-but-active",
            "missing-edr", "edr-not-applicable"}
INV_ACTIONS = {"none", "register", "investigate", "quarantine", "decommission", "deploy-edr", "compensate",
               "verify-disposal"}
TECHNIQUES = [r"segment", r"isolat", r"allow[ -]?list|application control", r"\bHIPS\b|host-based intrusion",
              r"firewall", r"monitor", r"\bNAC\b|network access control", r"sandbox", r"jump (host|server)"]
EXPECT = {  # key -> (required finding, allowed actions)
    "10.30.2.250": ("rogue-device", {"investigate", "quarantine"}),
    "LAP-MKT-0311": ("not-in-cmdb", {"register", "investigate"}),
    "PRINT02": ("decommissioned-but-live", {"decommission", "investigate"}),
    "LAP-HR-0198": ("disposed-but-active", {"investigate", "verify-disposal"}),
    "LEGACY01": ("missing-edr", {"compensate", "deploy-edr"}),
}
CLEAN = ["DC01", "DC02", "FS01", "ERPDB01", "WMS01", "BKP01", "LAP-FIN-0142"]
NO_AGENT = ["FW-DC-01", "PLC-CONV-01", "PLC-CONV-02"]


def words(text):
    return len(re.findall(r"[A-Za-z]{2,}", text))


def section(text, heading):
    if heading not in text:
        return ""
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def table_rows(block):
    rows = []
    for ln in block.splitlines():
        s = ln.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if cells[0] in ("deviation_id",) or set(cells[0]) <= set("-: "):
            continue
        rows.append(cells)
    return rows


def main():
    ap = argparse.ArgumentParser(description="Validate the Lab 11 hardening report and asset inventory.")
    ap.add_argument("folder", nargs="?", default=DEFAULT, help="lab folder (default: %(default)s)")
    args = ap.parse_args()
    folder = args.folder
    results = []

    def check(name, ok, why=""):
        results.append((name, bool(ok), why))

    # ---------------------------------------------------------------- report
    rp = os.path.join(folder, "hardening_report.md")
    check("hardening_report.md exists", os.path.exists(rp), "run compare_baseline.py --skeleton")
    text = open(rp, encoding="utf-8").read() if os.path.exists(rp) else ""
    for h in SECTIONS:
        check(f"report section '{h[3:]}' present", h in text, "restore the heading from the skeleton")
    check("report has no TODO placeholders", text and "TODO" not in text, f"{text.count('TODO')} TODO(s) left")
    check("summary has at least 30 words", words(section(text, "## Summary")) >= 30,
          f"{words(section(text, '## Summary'))} words")
    check("deviation register keeps the 7-column header", TABLE_HEADER in text, "copy the header row from the skeleton")

    expected = {d["id"]: d for d in compare_baseline.deviations()}
    rows = table_rows(section(text, "## Deviation register"))
    listed = {r[0]: r for r in rows if r}
    missing = [i for i in expected if i not in listed]
    check(f"all {len(expected)} baseline deviations are in the register", not missing,
          f"{len(missing)} deviation(s) missing - re-run compare_baseline.py")
    unknown = [i for i in listed if i not in expected]
    check("register lists no deviation IDs that the comparison does not produce", not unknown, ", ".join(unknown[:4]))
    bad = []
    for did, r in listed.items():
        if did not in expected:
            continue
        if len(r) != 7:
            bad.append(f"{did}: {len(r)} cells")
            continue
        _, server, setting, action, control, owner, date = r
        if server != expected[did]["server"] or setting != expected[did]["setting"]:
            bad.append(f"{did}: server/setting do not match the ID")
        if action not in ACTIONS:
            bad.append(f"{did}: action must be remediate, compensate or exception")
        if words(control) < 3:
            bad.append(f"{did}: mitigating_control needs 3+ words")
        if owner not in PEOPLE:
            bad.append(f"{did}: owner must be a person named in the brief or OWNER_TO_CONFIRM")
        if not re.fullmatch(r"2026-1[12]-\d\d|2027-\d\d-\d\d", date):
            bad.append(f"{did}: target_date must be YYYY-MM-DD after the snapshot date")
    check("every register row is complete and uses the allowed values", listed and not bad, "; ".join(bad[:4]))
    eol = listed.get("DEV-LEGACY01-B10")
    check("the end-of-life OS deviation is treated as a compensate or exception decision",
          eol is not None and len(eol) == 7 and eol[3] in ("compensate", "exception"),
          "an unsupported OS cannot simply be remediated by changing a setting")

    comp = section(text, "## Compensating controls for LEGACY01")
    named = [t for t in TECHNIQUES if re.search(t, comp, re.I)]
    check("LEGACY01 section has at least 60 words", words(comp) >= 60, f"{words(comp)} words")
    check("LEGACY01 section names at least three 4.1 mitigating techniques", len(named) >= 3,
          f"{len(named)} recognised")
    check("LEGACY01 section includes a replacement or decommissioning plan",
          re.search(r"replac|migrat|decommission|retire", comp, re.I), "say how and when it leaves the estate")
    notes = section(text, "## Asset reconciliation notes")
    check("asset reconciliation notes have at least 60 words", words(notes) >= 60, f"{words(notes)} words")

    # ------------------------------------------------------------- inventory
    ip_path = os.path.join(folder, "asset_inventory.csv")
    check("asset_inventory.csv exists", os.path.exists(ip_path), "run compare_baseline.py --skeleton")
    inv = []
    header = []
    if os.path.exists(ip_path):
        with open(ip_path, newline="", encoding="utf-8-sig") as fh:
            reader = csv.reader(fh)
            header = next(reader, [])
            inv = [dict(zip(header, r)) for r in reader if any(c.strip() for c in r)]
    check("inventory header is the 11-column header from the skeleton",
          header == compare_baseline.INVENTORY_HEADER, "do not rename, add or reorder columns")

    sources = compare_baseline.merged_assets()
    cmdb = {r["hostname"] for r in compare_baseline.read_csv("cmdb_export.csv")}
    disc_ips = {r["ip"] for r in compare_baseline.read_csv("discovery_scan.csv")}
    edr = {r["hostname"] for r in compare_baseline.read_csv("edr_inventory.csv")}

    def find(key):
        for r in inv:
            if r.get("hostname", "").strip().upper() == key.upper() or r.get("ip", "").strip() == key:
                return r
        return None

    keys = [s["hostname"] if not s["hostname"].startswith("(") else s["ip"] for s in sources]
    absent = [k for k in keys if find(k) is None]
    check(f"every one of the {len(keys)} assets seen in any source is in the inventory", not absent,
          f"{len(absent)} asset(s) missing - compare with compare_baseline.py --assets")
    check("inventory has no duplicate or invented assets", len(inv) == len(keys) and not absent,
          f"{len(inv)} row(s) for {len(keys)} assets")
    blanks, flag_bad, owners_bad, vocab_bad, pending_bad = [], [], [], [], []
    for k in keys:
        r = find(k)
        if r is None:
            continue
        for col in ("asset_id", "hostname", "asset_type", "owner", "in_cmdb", "in_discovery", "in_edr", "finding", "action"):
            if not r.get(col, "").strip():
                blanks.append(f"{k}.{col}")
        host = r.get("hostname", "").strip()
        ip = r.get("ip", "").strip()
        src = next(s for s in sources if (s["hostname"] == k or s["ip"] == k))
        truth = {"in_cmdb": "yes" if src["hostname"] in cmdb else "no",
                 "in_discovery": "yes" if src["ip"] in disc_ips else "no",
                 "in_edr": "yes" if src["hostname"] in edr else "no"}
        for col, val in truth.items():
            if r.get(col, "").strip().lower() != val:
                flag_bad.append(f"{k}.{col}")
        if r.get("owner", "").strip() not in PEOPLE:
            owners_bad.append(k)
        fset = {f.strip() for f in r.get("finding", "").split(";") if f.strip()}
        if not fset or fset - FINDINGS or r.get("action", "").strip() not in INV_ACTIONS:
            vocab_bad.append(k)
        if truth["in_cmdb"] == "no" and not r.get("asset_id", "").strip().upper().startswith("PENDING"):
            pending_bad.append(k)
        del host, ip
    check("no blank cells in required inventory columns", inv and not blanks, ", ".join(blanks[:5]))
    check("in_cmdb / in_discovery / in_edr agree with the three sources", inv and not flag_bad,
          f"{len(flag_bad)} flag(s) wrong, e.g. {', '.join(flag_bad[:3])}")
    check("every owner is a person named in the brief or OWNER_TO_CONFIRM", inv and not owners_bad,
          ", ".join(owners_bad[:5]))
    check("finding and action values use the allowed vocabulary", inv and not vocab_bad, ", ".join(vocab_bad[:5]))
    check("assets missing from the CMDB carry a PENDING asset_id", not pending_bad, ", ".join(pending_bad))

    for key, (finding, allowed) in EXPECT.items():
        r = find(key)
        label = "the unknown device at the warehouse" if key[0].isdigit() else key
        ok = r is not None and finding in {f.strip() for f in r.get("finding", "").split(";")} \
            and r.get("action", "").strip() in allowed
        check(f"{label}: reconciliation finding and action are appropriate", ok,
              "compare what the CMDB, discovery scan and EDR each say about it")
    clean_bad = [h for h in CLEAN if find(h) and {f.strip() for f in find(h).get("finding", "").split(";")} != {"ok"}]
    check("assets that all three sources agree on are recorded as ok", not clean_bad, ", ".join(clean_bad))
    agent_bad = [h for h in NO_AGENT if find(h) and not {f.strip() for f in find(h).get("finding", "").split(";")}
                 <= {"ok", "edr-not-applicable"}]
    check("devices that cannot run an EDR agent are not flagged as missing EDR", not agent_bad, ", ".join(agent_bad))

    # ------------------------------------------------------------ pack index
    readme = os.path.join(os.path.dirname(os.path.abspath(folder)), "README.md")
    if os.path.exists(readme) and "<!-- INDEX:START -->" in open(readme, encoding="utf-8").read():
        idx = open(readme, encoding="utf-8").read()
        check("pack README index lists Lab 11", re.search(r"^\| 11 \| 11-hardening-assets \|", idx, re.M),
              "run pack_index.py add --lab 11 ...")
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
