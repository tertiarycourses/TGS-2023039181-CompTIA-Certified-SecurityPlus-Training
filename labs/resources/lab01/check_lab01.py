#!/usr/bin/env python3
"""Validate Lab 1 - the Northstar control catalogue (01-controls/).

Run from the repository root. Standard library only. Deterministic. Fictional data.

  python labs/resources/lab01/check_lab01.py
  python labs/resources/lab01/check_lab01.py labs/work/northstar-security-pack/01-controls

Checks control_catalogue.csv (header, vocabularies, blanks, owners, sources,
category and type coverage, compensating-control links, facts the scenario
brief states) and control_notes.md, plus the Lab 1 row in the pack README.md
index. Exit code 0 = PASS, 1 = FAIL. Failures name the problem, not the answer.
"""
import argparse
import csv
import os
import re
import sys

DEFAULT_FOLDER = os.path.join("labs", "work", "northstar-security-pack", "01-controls")
COLUMNS = ["control_id", "control_name", "implementation", "category", "control_type", "cia_goal",
           "status", "owner", "linked_control", "evidence_source"]
CATEGORIES = {"technical", "managerial", "operational", "physical"}
TYPES = {"preventive", "deterring", "detective", "corrective", "compensating", "directive"}
CIA = {"confidentiality", "integrity", "availability"}
STATUS = {"in-place", "partial", "gap", "planned"}
PEOPLE = ["Hannah Lee", "Vikram Nair", "Jason Tan", "Farah Aziz", "Daniel Wong", "Kumar Selvam",
          "Mei Ling Goh", "Rachel Ong", "Ahmad Ismail", "Siti Rahman", "OWNER_TO_CONFIRM"]
TEMPLATE_IDS = [f"CTL-{i:02d}" for i in range(1, 13)]
NOTES_HEADINGS = ["## Defence in depth", "## CIA and AAA", "## Zero Trust and least privilege"]

# Facts the scenario brief states (field, allowed values). Several controls legitimately
# carry more than one type; those accept any defensible primary type.
FACTS = {
    "CTL-01": [("category", {"technical"}), ("control_type", {"preventive"})],
    "CTL-02": [("category", {"technical"}), ("control_type", {"preventive"})],
    "CTL-03": [("category", {"technical"}), ("control_type", {"preventive", "detective"})],
    "CTL-04": [("category", {"technical"}), ("control_type", {"preventive"}), ("status", {"partial"})],
    "CTL-05": [("category", {"technical"}), ("control_type", {"detective"}), ("status", {"partial"}),
               ("owner", {"Farah Aziz"})],
    "CTL-06": [("category", {"technical"}), ("control_type", {"detective", "preventive", "corrective"}),
               ("status", {"partial"})],
    "CTL-07": [("category", {"physical"}), ("control_type", {"detective", "deterring"})],
    "CTL-08": [("category", {"technical"}), ("control_type", {"corrective"}), ("status", {"partial"}),
               ("owner", {"Jason Tan"}), ("cia_goal", "has:availability")],
    "CTL-09": [("category", {"operational"}), ("control_type", {"detective"})],
    "CTL-10": [("category", {"technical"}), ("status", {"partial", "gap"})],
    "CTL-11": [("category", {"technical"}), ("control_type", {"preventive"}), ("status", {"partial", "gap"})],
    "CTL-12": [("category", {"managerial", "operational"}), ("control_type", {"corrective", "directive"}),
               ("status", {"partial"})],
}


def split_list(value):
    return {v.strip().lower() for v in value.split(";") if v.strip()}


def readme_check(folder, lab, slug):
    """Return (ok, why). A reference copy outside a pack (no index README) is not penalised."""
    readme = os.path.join(os.path.dirname(os.path.abspath(folder)), "README.md")
    text = open(readme, encoding="utf-8").read() if os.path.exists(readme) else ""
    if "<!-- INDEX:START -->" not in text:
        return True, ""
    ok = re.search(rf"^\| {lab} \| {re.escape(slug)} \|", text, re.M) is not None
    return ok, f"run pack_index.py add --lab {lab} --folder {slug} ..."


def main():
    ap = argparse.ArgumentParser(description="Validate the Lab 1 control catalogue folder.")
    ap.add_argument("folder", nargs="?", default=None, help="the 01-controls folder (default: %(default)s)")
    ap.add_argument("--pack", default=None, help="pack folder; checks PACK/01-controls")
    args = ap.parse_args()
    folder = args.folder or (os.path.join(args.pack, "01-controls") if args.pack else DEFAULT_FOLDER)
    if not os.path.isdir(folder):
        sys.exit(f"ERROR: {folder} not found. Run: python labs/resources/lab01/pack_index.py init")

    results = []

    def check(name, ok, why=""):
        results.append((name, bool(ok), why))

    csv_path = os.path.join(folder, "control_catalogue.csv")
    rows = []
    if os.path.exists(csv_path):
        with open(csv_path, encoding="utf-8-sig", newline="") as fh:
            rows = [r for r in csv.reader(fh) if any(c.strip() for c in r)]
    check("control_catalogue.csv exists and has rows", len(rows) > 1, "run pack_index.py init, then fill it in")
    header, body = (rows[0], rows[1:]) if rows else ([], [])
    check("header has the 10 required columns in order", [h.strip() for h in header] == COLUMNS,
          "copy the header row from control_catalogue_template.csv exactly")
    records = [dict(zip(COLUMNS, [c.strip() for c in r] + [""] * (len(COLUMNS) - len(r)))) for r in body]
    ids = [r["control_id"] for r in records]
    by_id = {r["control_id"]: r for r in records}
    check("at least 14 controls catalogued (12 from the template plus your additions)", len(records) >= 14,
          f"found {len(records)}")
    check("control_id values are unique", len(ids) == len(set(ids)), "duplicate control_id")
    missing = [i for i in TEMPLATE_IDS if i not in ids]
    check("all 12 template controls are still present", not missing, ", ".join(missing))

    blanks = [f"{r['control_id']}.{c}" for r in records for c in COLUMNS if not r.get(c)]
    check("no blank cells (use '-' in linked_control when nothing is linked)", not blanks,
          ", ".join(blanks[:6]) + (" ..." if len(blanks) > 6 else ""))
    todo = [r["control_id"] for r in records if any("todo" in v.lower() for v in r.values())]
    check("no TODO placeholders", not todo, ", ".join(todo))

    bad = []
    for r in records:
        cid = r["control_id"]
        if r["category"] and r["category"] not in CATEGORIES:
            bad.append(f"{cid}.category")
        if r["control_type"] and r["control_type"] not in TYPES:
            bad.append(f"{cid}.control_type")
        if r["status"] and r["status"] not in STATUS:
            bad.append(f"{cid}.status")
        goals = split_list(r["cia_goal"])
        if r["cia_goal"] and (not goals or goals - CIA):
            bad.append(f"{cid}.cia_goal")
    check("controlled vocabularies respected (lower case, '; ' between CIA goals)", not bad, ", ".join(bad[:6]))

    bad_owner = [r["control_id"] for r in records if r["owner"] and r["owner"] not in PEOPLE]
    check("every owner is a person named in the brief or OWNER_TO_CONFIRM", not bad_owner, ", ".join(bad_owner))
    no_src = [r["control_id"] for r in records
              if "scenario_brief" not in r["evidence_source"] and not r["evidence_source"].lower().startswith("proposed")]
    check("every row cites scenario_brief, or starts 'proposed' for a new control", not no_src, ", ".join(no_src))
    tmpl_src = [i for i in TEMPLATE_IDS if i in by_id and "scenario_brief" not in by_id[i]["evidence_source"]]
    check("template controls cite scenario_brief", not tmpl_src, ", ".join(tmpl_src))

    cats = {r["category"] for r in records} & CATEGORIES
    check("all four control categories are used across the catalogue", cats == CATEGORIES,
          f"{len(cats)} of 4 categories used")
    types = {r["control_type"] for r in records} & TYPES
    check("all six control types are used across the catalogue", types == TYPES, f"{len(types)} of 6 types used")
    added = [r for r in records if r["control_id"] not in TEMPLATE_IDS]
    planned = [r for r in added if r["status"] == "planned"]
    check("at least two new controls you propose, with status planned", len(planned) >= 2,
          f"{len(planned)} planned addition(s)")
    comp_bad = []
    comp = [r for r in records if r["control_type"] == "compensating"]
    for r in comp:
        target = by_id.get(r["linked_control"])
        if not target or target["status"] not in {"partial", "gap"} or target is r:
            comp_bad.append(r["control_id"])
    check("each compensating control links to an existing control whose status is partial or gap",
          comp and not comp_bad, ", ".join(comp_bad) or "no compensating control found")
    dangling = [r["control_id"] for r in records
                if r["linked_control"] not in ("", "-") and r["linked_control"] not in by_id]
    check("linked_control values point to existing control_ids", not dangling, ", ".join(dangling))

    for cid, facts in FACTS.items():
        row = by_id.get(cid)
        for field, allowed in facts:
            value = row.get(field, "") if row else ""
            if isinstance(allowed, str):
                ok = allowed.split(":", 1)[1] in split_list(value)
            else:
                ok = value in allowed
            check(f"{cid} {field} is consistent with the scenario brief", row is not None and ok,
                  f"re-read the brief for {row['control_name'] if row else cid}")

    notes_path = os.path.join(folder, "control_notes.md")
    text = open(notes_path, encoding="utf-8").read() if os.path.exists(notes_path) else ""
    check("control_notes.md exists", bool(text), "create it beside the CSV")
    for h in NOTES_HEADINGS:
        part = text.split(h, 1)[1].split("\n## ", 1)[0] if h in text else ""
        words = len(re.findall(r"[A-Za-z]{2,}", part))
        check(f"notes section '{h[3:]}' has at least 40 words", words >= 40, f"{words} words")
    check("notes explain the effect of the shared vendor password on non-repudiation",
          re.search(r"non-?repudiation", text, re.I) and "CTL-10" in text,
          "discuss CTL-10 and accountability in the CIA and AAA section")
    check("notes reference at least three control IDs as evidence", len(set(re.findall(r"CTL-\d\d", text))) >= 3,
          "cite the control_id behind each claim")

    ok, why = readme_check(folder, 1, "01-controls")
    check("pack README.md index has a Lab 1 row", ok, why)

    fails = 0
    for name, ok, why in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok or not why else f"  -> {why}"))
        fails += 0 if ok else 1
    print(f"RESULT: {'PASS' if fails == 0 else 'FAIL'} - {fails} failure(s) in {len(results)} checks")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
