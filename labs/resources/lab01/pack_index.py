#!/usr/bin/env python3
"""Create and maintain the Northstar security evidence pack index.

Run from the repository root. Standard library only. All data is fictional.

  python labs/resources/lab01/pack_index.py init
      Creates labs/work/northstar-security-pack/ with README.md (the pack
      index) and 01-controls/control_catalogue.csv copied from the template.
      Never overwrites a file that already exists.

  python labs/resources/lab01/pack_index.py add --lab 1 --folder 01-controls \
      --files "control_catalogue.csv; control_notes.md" \
      --proves "Northstar's key controls are catalogued by category and type"
      Adds (or replaces) the index row for that lab. Rows stay sorted by lab.

  python labs/resources/lab01/pack_index.py show
      Prints the current index rows.
"""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PACK = os.path.join("labs", "work", "northstar-security-pack")
TEMPLATE = os.path.join(HERE, "control_catalogue_template.csv")
START = "<!-- INDEX:START -->"
END = "<!-- INDEX:END -->"
HEADER = ["| Lab | Folder | Evidence files | What it proves |",
          "|---|---|---|---|"]

README = """# Northstar Security Evidence Pack

> Fictional scenario. Northstar Retail Group, its people, systems and data
> are invented for training. Synthetic data only - never add real customer,
> employee or production data to this pack or to any AI tool.

This folder is the single evidence pack built across the course. Every lab adds
one numbered folder, and every claim in a file must trace back to a source
(the scenario brief, a lab resource file, or a script output you can re-run).

## Rules this pack follows

1. Defence in depth. No single control is relied on alone.
2. Least privilege. Every account, rule and integration gets only what it needs.
3. Evidence or it didn't happen. Someone else must be able to review every file.
4. Synthetic data and authorised targets only.

## Folder convention

`NN-slug/` where NN is the lab number, for example `01-controls/`.
Do not rename earlier folders: later labs read them by path.

## Evidence index

Update this table with `pack_index.py add` at the end of every lab.

{start}
{header}
{end}
"""


def readme_path(pack):
    return os.path.join(pack, "README.md")


def cmd_init(args):
    pack = args.pack
    created = []
    os.makedirs(pack, exist_ok=True)
    rp = readme_path(pack)
    if not os.path.exists(rp):
        with open(rp, "w", encoding="utf-8", newline="\n") as f:
            f.write(README.format(start=START, header="\n".join(HEADER), end=END))
        created.append(rp)
    inv_dir = os.path.join(pack, "01-controls")
    os.makedirs(inv_dir, exist_ok=True)
    inv = os.path.join(inv_dir, "control_catalogue.csv")
    if os.path.exists(TEMPLATE) and not os.path.exists(inv):
        shutil.copyfile(TEMPLATE, inv)
        created.append(inv)
    print(f"Pack folder : {os.path.normpath(pack)}")
    if created:
        for p in created:
            print(f"CREATED     : {os.path.normpath(p)}")
    else:
        print("No changes  : README.md and the control catalogue working copy already exist (nothing overwritten).")
    return 0


def read_rows(pack):
    rp = readme_path(pack)
    if not os.path.exists(rp):
        sys.exit(f"ERROR: {rp} not found. Run: python labs/resources/lab01/pack_index.py init")
    with open(rp, encoding="utf-8") as f:
        text = f.read()
    if START not in text or END not in text:
        sys.exit("ERROR: README.md has lost its INDEX markers. Restore the two <!-- INDEX --> lines.")
    before, rest = text.split(START, 1)
    block, after = rest.split(END, 1)
    rows = {}
    for line in block.splitlines():
        line = line.strip()
        if not line.startswith("|") or line in HEADER:
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells and cells[0].isdigit():
            rows[int(cells[0])] = line
    return before, rows, after


def cmd_add(args):
    for value in (args.folder, args.files, args.proves):
        if "|" in value:
            sys.exit("ERROR: do not use the '|' character in index values.")
    if not os.path.isdir(os.path.join(args.pack, args.folder)):
        sys.exit(f"ERROR: folder {args.folder} does not exist inside the pack. Create it first.")
    before, rows, after = read_rows(args.pack)
    action = "UPDATED" if args.lab in rows else "ADDED"
    rows[args.lab] = f"| {args.lab} | {args.folder} | {args.files} | {args.proves} |"
    body = "\n".join(HEADER + [rows[k] for k in sorted(rows)])
    with open(readme_path(args.pack), "w", encoding="utf-8", newline="\n") as f:
        f.write(before + START + "\n" + body + "\n" + END + after)
    print(f"{action} index row for Lab {args.lab} ({len(rows)} row(s) in the index)")
    return 0


def cmd_show(args):
    _, rows, _ = read_rows(args.pack)
    if not rows:
        print("Index is empty.")
    for k in sorted(rows):
        print(rows[k])
    return 0


def main():
    ap = argparse.ArgumentParser(description="Create and maintain the Northstar evidence pack index (README.md).")
    ap.add_argument("--pack", default=DEFAULT_PACK, help="pack folder (default: %(default)s)")
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("init", help="create the pack folder, README.md index and Lab 1 control catalogue working copy")
    add = sub.add_parser("add", help="add or replace the index row for one lab")
    add.add_argument("--lab", type=int, required=True, help="lab number, e.g. 1")
    add.add_argument("--folder", required=True, help="lab folder inside the pack, e.g. 01-controls")
    add.add_argument("--files", required=True, help="evidence files, separated by '; '")
    add.add_argument("--proves", required=True, help="one sentence: what this evidence proves")
    sub.add_parser("show", help="print the current index rows")
    args = ap.parse_args()
    return {"init": cmd_init, "add": cmd_add, "show": cmd_show}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
