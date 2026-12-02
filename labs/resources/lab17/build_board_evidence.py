#!/usr/bin/env python3
"""List the evidence the Northstar board report can rely on, and the gaps it must declare.

SYNTHETIC course material. Standard library only. Deterministic. Read-only except for the two
files it writes. Run from the repository root:

  python labs/resources/lab17/build_board_evidence.py
  python labs/resources/lab17/build_board_evidence.py --pack labs/work/northstar-security-pack

For each of Labs 1-16 it looks for the lab's folder and primary output files (the names fixed
in the course lab plan), counts data rows in CSV files, hashes every primary file (SHA-256) and
writes evidence_status.csv and evidence_status.md into 17-awareness-capstone/. A folder is
COMPLETE when every primary file exists and is not empty, INCOMPLETE when the folder exists but a
primary file is missing or empty, and MISSING when the folder does not exist. Every INCOMPLETE or
MISSING folder is an open gap for the board report - never invent its content.
"""
import argparse
import csv
import hashlib
from pathlib import Path

CAPSTONE = "17-awareness-capstone"
# (lab, folder, primary output files) - fixed by the course lab plan
EXPECTED = [
    (1, "01-controls", ["control_catalogue.csv", "control_notes.md"]),
    (2, "02-change-management", ["change_request.md"]),
    (3, "03-cryptography", ["crypto_evidence.md"]),
    (4, "04-threat-landscape", ["threat_profile.md"]),
    (5, "05-attack-surface", ["attack_surface_register.csv"]),
    (6, "06-malicious-indicators", ["indicator_findings.md"]),
    (7, "07-ai-threats", ["ai_threat_review.md"]),
    (8, "08-architecture-models", ["architecture_comparison.md"]),
    (9, "09-network-security", ["firewall_rules.csv", "segmentation_design.md"]),
    (10, "10-data-protection-resilience", ["data_classification.csv", "recovery_plan.md"]),
    (11, "11-hardening-assets", ["hardening_report.md", "asset_inventory.csv"]),
    (12, "12-vulnerability-management", ["vulnerability_plan.csv"]),
    (13, "13-monitoring-iam", ["detections.md", "access_review.csv"]),
    (14, "14-incident-response", ["incident_timeline.csv", "incident_report.md"]),
    (15, "15-risk-management", ["risk_register.csv", "bia.md"]),
    (16, "16-third-party-compliance", ["vendor_assessment.md", "compliance_map.csv"]),
]
COLUMNS = ["lab", "folder", "primary_file", "file_status", "folder_status", "data_rows", "bytes", "sha256_16"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def csv_rows(path):
    try:
        with open(path, newline="", encoding="utf-8-sig") as fh:
            return max(sum(1 for row in csv.reader(fh) if any(c.strip() for c in row)) - 1, 0)
    except (UnicodeDecodeError, csv.Error):
        return 0


def scan(pack):
    """Return one dict per expected primary file, plus folder_status for its folder."""
    pack = Path(pack)
    rows = []
    for lab, folder, files in EXPECTED:
        fdir = pack / folder
        recs = []
        for name in files:
            p = fdir / name
            if not fdir.is_dir() or not p.is_file():
                recs.append({"file_status": "missing", "data_rows": "", "bytes": "", "sha256_16": ""})
            elif p.stat().st_size == 0:
                recs.append({"file_status": "empty", "data_rows": "", "bytes": "0", "sha256_16": ""})
            else:
                recs.append({"file_status": "present",
                             "data_rows": str(csv_rows(p)) if name.endswith(".csv") else "n/a",
                             "bytes": str(p.stat().st_size), "sha256_16": sha256(p)[:16]})
        if not fdir.is_dir():
            status = "MISSING"
        elif all(r["file_status"] == "present" for r in recs):
            status = "COMPLETE"
        else:
            status = "INCOMPLETE"
        for name, r in zip(files, recs):
            rows.append({"lab": str(lab), "folder": folder, "primary_file": name, "folder_status": status, **r})
    return rows


def folder_status(rows):
    out = {}
    for r in rows:
        out[r["folder"]] = r["folder_status"]
    return out


def main():
    ap = argparse.ArgumentParser(description="Evidence status for the Northstar board report (synthetic).")
    ap.add_argument("--pack", default="labs/work/northstar-security-pack", help="evidence pack root")
    a = ap.parse_args()
    pack = Path(a.pack)
    if not pack.is_dir():
        ap.error(f"pack folder not found: {pack}")
    rows = scan(pack)
    cap = pack / CAPSTONE
    cap.mkdir(parents=True, exist_ok=True)
    with open(cap / "evidence_status.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    status = folder_status(rows)
    gaps = [f for f, s in status.items() if s != "COMPLETE"]
    lines = ["# Northstar evidence status for the board report", "",
             f"Evidence folders complete: {len(status) - len(gaps)}/{len(status)}", "",
             "| Lab | Folder | Primary file | File | Folder | CSV rows | SHA-256 (16) |", "|---|---|---|---|---|---|---|"]
    lines += [f"| {r['lab']} | {r['folder']} | {r['primary_file']} | {r['file_status']} | {r['folder_status']} | "
              f"{r['data_rows']} | {r['sha256_16']} |" for r in rows]
    lines += ["", "## Open gaps to declare in board_report.md", ""]
    lines += [f"- {f} ({status[f]})" for f in gaps] or ["- None"]
    (cap / "evidence_status.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for f, s in status.items():
        print(f"{f:32} {s}")
    print(f"\nEvidence folders complete: {len(status) - len(gaps)}/{len(status)}")
    if gaps:
        print("Open gaps to declare in board_report.md: " + ", ".join(gaps))
    print(f"Wrote {cap / 'evidence_status.csv'} and {cap / 'evidence_status.md'}")


if __name__ == "__main__":
    main()
