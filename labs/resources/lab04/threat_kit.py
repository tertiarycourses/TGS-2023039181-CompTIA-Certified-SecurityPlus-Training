#!/usr/bin/env python3
"""Lab 4 helper - Northstar threat profile kit (standard library only, offline).

Run from the repository root:

  python labs/resources/lab04/threat_kit.py init        create 04-threat-landscape/threat_profile.md skeleton
  python labs/resources/lab04/threat_kit.py intel       list the ten intelligence notes (TI-01..TI-10)
  python labs/resources/lab04/threat_kit.py advisories  list the vendor advisories with estate matches to check
  python labs/resources/lab04/threat_kit.py vocab       print the allowed values for each table column
  python labs/resources/lab04/threat_kit.py rank        sort your Likelihood and impact table by risk_score

init never overwrites an existing file. rank rewrites only the Likelihood and
impact table rows, after saving a .bak copy of threat_profile.md.
"""
import argparse
import csv
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PACK = os.path.join("labs", "work", "northstar-security-pack")
FOLDER = "04-threat-landscape"

VOCAB = {
    "source_type": ["OSINT", "commercial", "government", "ISAC", "dark-web", "internal"],
    "reliability": ["high", "medium", "low"],
    "actor_type": ["organized-crime", "state-sponsored", "terrorist", "hacktivist", "unskilled-attacker",
                   "insider", "accidental", "competitor"],
    "internal_external": ["internal", "external"],
    "resources_funding": ["low", "medium", "high"],
    "sophistication": ["low", "medium", "high"],
    "motivations": ["financial", "influence", "intellectual-property", "notoriety", "espionage", "fear-chaos",
                    "extortion", "general-curiosity", "revenge", "ideological", "political", "ethical"],
    "vector_family": ["message", "image", "attachment", "browser", "network", "remote-access", "endpoint",
                      "supply-chain", "external-media", "human", "iot", "ot", "physical", "signal"],
    "severity": ["none", "low", "medium", "high", "critical"],
    "exploited": ["yes", "no"],
    "priority": ["P1", "P2", "P3", "P4"],
    "likelihood / impact": ["1", "2", "3", "4", "5"],
}

SKELETON = """# Northstar Threat Profile

> Lab 4 - SY0-801 objectives 2.1, 2.2 and 2.3. Fictional scenario; synthetic data only.
> Every row cites its source: a TI-xx note, an ADV-xx advisory, the scenario brief or an earlier lab folder.
> Run `python labs/resources/lab04/threat_kit.py vocab` for the allowed values in each column.

## Intelligence sources

| intel_id | source_type | reliability | relevance_to_northstar |
|---|---|---|---|
{ti_rows}

## Intelligence life cycle

TODO: six numbered steps, one per life-cycle phase in order, each saying how Northstar will do it.

## Threat actors

| actor_id | actor_type | internal_external | resources_funding | sophistication | motivations | evidence |
|---|---|---|---|---|---|---|
| A-01 | TODO | TODO | TODO | TODO | TODO | TODO |

## Threat vectors

| vector_id | vector_family | specific_vector | northstar_entry_point | actor_id | existing_control |
|---|---|---|---|---|---|
| V-01 | TODO | TODO | TODO | TODO | TODO |

## Vulnerability intelligence

| advisory | cve | cvss_vector | base_score | severity | northstar_asset | exploited | priority |
|---|---|---|---|---|---|---|---|
| TODO | TODO | TODO | TODO | TODO | TODO | TODO | TODO |

TODO: one sentence naming any advisory you excluded and why.

## Likelihood and impact

| scenario_id | scenario | actor_id | vector_id | likelihood | impact | risk_score | rationale |
|---|---|---|---|---|---|---|---|
| S-01 | TODO | TODO | TODO | TODO | TODO | TODO | TODO |

## Top three threats

1. TODO
2. TODO
3. TODO

## Limitations

TODO
"""


def note_ids():
    with open(os.path.join(HERE, "threat_intel_notes.md"), encoding="utf-8") as fh:
        return re.findall(r"^## (TI-\d\d) - (.+)$", fh.read(), re.M)


def cmd_init(args):
    folder = os.path.join(args.pack, FOLDER)
    if not os.path.isdir(args.pack):
        sys.exit(f"ERROR: pack folder {args.pack} not found. Complete Lab 1 (pack_index.py init) first.")
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, "threat_profile.md")
    if os.path.exists(target):
        print(f"No changes  : {os.path.normpath(target)} already exists (nothing overwritten).")
        return 0
    rows = "\n".join(f"| {tid} | TODO | TODO | TODO |" for tid, _ in note_ids())
    with open(target, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(SKELETON.format(ti_rows=rows))
    print(f"CREATED     : {os.path.normpath(target)}")
    return 0


def cmd_intel(_args):
    path = os.path.join(HERE, "threat_intel_notes.md")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        title = block.splitlines()[0]
        origin = re.search(r"\*\*Origin:\*\* (.+)", block)
        print(f"{title}\n    origin: {origin.group(1) if origin else '-'}")
    print(f"\nFull text: {os.path.normpath(path)}")
    return 0


def cmd_advisories(_args):
    with open(os.path.join(HERE, "advisories.json"), encoding="utf-8") as fh:
        advisories = json.load(fh)["advisories"]
    with open(os.path.join(HERE, "estate_software.csv"), encoding="utf-8", newline="") as fh:
        estate = list(csv.DictReader(fh))
    print("Vendor advisories (fictional):")
    for a in advisories:
        print(f"  {a['id']}  {a['cve']}  {a['product']} {a['versions_affected']}")
        print(f"          exploited in the wild: {'yes' if a['exploited_in_wild'] else 'no'};  fix: {a['patch_available']}")
        print(f"          {a['cvss_vector']}")
    print("\nNorthstar software estate (estate_software.csv):")
    for e in estate:
        print(f"  {e['asset']:<10} {e['product']} {e['version']}  [{e['exposure']}]")
    print("\nCompare each advisory's product AND affected versions with the estate. Decode vectors with cvss_calc.py.")
    return 0


def cmd_vocab(_args):
    for col, values in VOCAB.items():
        print(f"{col:<18} {', '.join(values)}")
    print("\nmotivations may hold several values separated by '; '. vector_family values are the SY0-801 2.3")
    print("families without the '-based' suffix. actor_id and vector_id cells reference your own table IDs.")
    return 0


def cmd_rank(args):
    target = os.path.join(args.pack, FOLDER, "threat_profile.md")
    if not os.path.exists(target):
        sys.exit(f"ERROR: {target} not found. Run threat_kit.py init first.")
    with open(target, encoding="utf-8") as fh:
        text = fh.read()
    head = "## Likelihood and impact"
    if head not in text:
        sys.exit("ERROR: the '## Likelihood and impact' heading is missing.")
    before, rest = text.split(head, 1)
    body, sep, after = rest.partition("\n## ")
    lines = body.split("\n")
    rows = [ln for ln in lines if re.match(r"\|\s*S-\d\d\s*\|", ln)]

    def risk(ln):
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        try:
            return int(cells[6])
        except (IndexError, ValueError):
            return -1
    ranked = sorted(rows, key=risk, reverse=True)
    it = iter(ranked)
    new_lines = [next(it) if re.match(r"\|\s*S-\d\d\s*\|", ln) else ln for ln in lines]
    shutil.copyfile(target, target + ".bak")
    with open(target, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(before + head + "\n".join(new_lines) + sep + after)
    print(f"Ranked {len(rows)} scenario row(s) by risk_score (backup: threat_profile.md.bak).")
    for ln in ranked:
        print("  " + ln[:110])
    return 0


def main():
    ap = argparse.ArgumentParser(description="Lab 4 threat profile kit.")
    ap.add_argument("--pack", default=DEFAULT_PACK, help="pack folder (default: %(default)s)")
    sub = ap.add_subparsers(dest="command", required=True)
    for name in ("init", "intel", "advisories", "vocab", "rank"):
        sub.add_parser(name)
    args = ap.parse_args()
    return {"init": cmd_init, "intel": cmd_intel, "advisories": cmd_advisories,
            "vocab": cmd_vocab, "rank": cmd_rank}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
