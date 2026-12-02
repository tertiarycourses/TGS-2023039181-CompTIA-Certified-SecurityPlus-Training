#!/usr/bin/env python3
"""Validate Lab 2 - the guest Wi-Fi change request (02-change-management/change_request.md).

Run from the repository root. Standard library only. Deterministic. Fictional data.

  python labs/resources/lab02/check_lab02.py
  python labs/resources/lab02/check_lab02.py labs/work/northstar-security-pack/02-change-management

Checks the required sections, ownership and stakeholders, the dependency impact table
against dependency_map.csv, technical implications, the allow/deny rule table (coverage,
order and default deny), staging test coverage, the maintenance window against
change_calendar.csv, implementation, backout and fail forward, documentation updates,
version history and the CAB approval block, plus the Lab 2 row in the pack README.md.
Exit code 0 = PASS, 1 = FAIL. Failures name the problem, not the answer.
"""
import argparse
import csv
import datetime as dt
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_FOLDER = os.path.join("labs", "work", "northstar-security-pack", "02-change-management")
SECTIONS = ["## Summary", "## Ownership and stakeholders", "## Impact analysis", "## Technical implications",
            "## Allow list and deny list changes", "## Test results", "## Maintenance window",
            "## Implementation steps", "## Backout plan", "## Fail forward", "## Documentation updates",
            "## Version history", "## CAB approval"]
PEOPLE = ["Hannah Lee", "Vikram Nair", "Jason Tan", "Farah Aziz", "Daniel Wong", "Kumar Selvam",
          "Mei Ling Goh", "Rachel Ong", "Ahmad Ismail", "Siti Rahman"]
TECH_TERMS = [("allow list", r"allow[ -]?list"), ("deny list", r"deny[ -]?list"), ("restricted activities", r"restricted"),
              ("downtime", r"downtime"), ("service restart", r"service restart"),
              ("application restart", r"application restart"), ("legacy applications", r"legacy"),
              ("dependencies", r"dependenc")]
# Which dependencies the guest Wi-Fi move actually touches (derived from current_path in dependency_map.csv).
_AFFECTED = {"DEP-01", "DEP-02", "DEP-03", "DEP-04", "DEP-05"}


def section(text, heading):
    if heading not in text:
        return ""
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def table_rows(block):
    rows = []
    for line in block.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c):
            continue
        rows.append(cells)
    return rows[1:] if rows else []


def minutes(block, label):
    m = re.search(rf"{label}\s*:\s*(\d+)\s*min", block, re.I)
    return int(m.group(1)) if m else None


def load_csv(name):
    with open(os.path.join(HERE, name), encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def readme_check(folder, lab, slug):
    readme = os.path.join(os.path.dirname(os.path.abspath(folder)), "README.md")
    text = open(readme, encoding="utf-8").read() if os.path.exists(readme) else ""
    if "<!-- INDEX:START -->" not in text:
        return True, ""
    ok = re.search(rf"^\| {lab} \| {re.escape(slug)} \|", text, re.M) is not None
    return ok, f"run pack_index.py add --lab {lab} --folder {slug} ..."


def main():
    ap = argparse.ArgumentParser(description="Validate the Lab 2 change request.")
    ap.add_argument("folder", nargs="?", default=None, help="the 02-change-management folder")
    ap.add_argument("--pack", default=None, help="pack folder; checks PACK/02-change-management")
    args = ap.parse_args()
    folder = args.folder or (os.path.join(args.pack, "02-change-management") if args.pack else DEFAULT_FOLDER)
    if not os.path.isdir(folder):
        sys.exit(f"ERROR: {folder} not found. Run: python labs/resources/lab02/cr_tool.py init")
    path = os.path.join(folder, "change_request.md")
    text = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    deps = [r["dep_id"] for r in load_csv("dependency_map.csv")]
    calendar = {r["entry_id"]: r for r in load_csv("change_calendar.csv")}
    tests = [r for r in load_csv("staging_test_results.csv")]

    results = []

    def check(name, ok, why=""):
        results.append((name, bool(ok), why))

    check("change_request.md exists", bool(text), "run cr_tool.py init")
    for h in SECTIONS:
        check(f"section '{h[3:]}' present", h in text, "restore the heading from the template")
    check("no TODO placeholders remain", text and "TODO" not in text, f"{text.count('TODO')} TODO(s) left")

    summ = section(text, "## Summary")
    owner = re.search(r"Change owner\s*:\s*(.+)", summ)
    check("Summary names a change owner from the scenario brief",
          owner and any(p in owner.group(1) for p in PEOPLE), "use a name from the people table")
    ver = re.search(r"Version\s*:\s*(\d+\.\d+)", summ)
    check("Summary states a version number", ver, "for example Version: 1.0")

    own = section(text, "## Ownership and stakeholders")
    named = {p for p in PEOPLE if p in own}
    check("at least four named stakeholders from the brief", len(named) >= 4, f"{len(named)} named")

    impact = section(text, "## Impact analysis")
    rows = {r[0]: r for r in table_rows(impact) if r and re.fullmatch(r"DEP-\d\d", r[0])}
    for dep in deps:
        row = rows.get(dep)
        val = row[1].strip().lower() if row and len(row) > 1 else ""
        expected = "yes" if dep in _AFFECTED else "no"
        detail = row[2] if row and len(row) > 2 else ""
        check(f"{dep} affected (yes/no) is consistent with its current path, with an impact note",
              val == expected and len(detail) >= 10,
              "missing row" if not row else "re-read current_path in dependency_map.csv")
    down = minutes(impact, "Downtime")
    check("Impact analysis states downtime in minutes", down is not None and down > 0, "Downtime: N minutes")

    tech = section(text, "## Technical implications")
    miss = [n for n, rx in TECH_TERMS if not re.search(rx, tech, re.I)]
    check("Technical implications covers every SY0-801 technical implication", not miss, "missing: " + ", ".join(miss))

    rules = [r for r in table_rows(section(text, "## Allow list and deny list changes")) if len(r) >= 5]
    rules = [dict(zip(["rule_id", "action", "source", "destination", "service", "reason"], r + [""] * 6)) for r in rules]
    for r in rules:
        r["action"] = r["action"].lower()

    def guest(r):
        return "172.16.50" in r["source"] or "guest" in r["source"].lower()

    def internal(r, prefix):
        return prefix in r["destination"]

    denies = [i for i, r in enumerate(rules) if r["action"] == "deny" and guest(r)]
    for label, prefix in [("head office network", "10.10."), ("store networks", "10.20."), ("data centre", "10.30.")]:
        check(f"a guest deny rule protects the {label}",
              any(internal(rules[i], prefix) for i in denies), "add an explicit deny for that range")
    allows = [i for i, r in enumerate(rules) if r["action"] == "allow"]
    check("guests are allowed web access over HTTPS",
          any(guest(rules[i]) and "443" in rules[i]["service"] for i in allows), "no matching allow rule")
    check("guests are allowed DNS to an external resolver",
          any(guest(rules[i]) and "53" in rules[i]["service"] and "10." not in rules[i]["destination"] for i in allows),
          "no matching allow rule")
    check("no allow rule lets guests reach any internal 10.x range",
          allows and not any(guest(rules[i]) and re.search(r"\b10\.", rules[i]["destination"]) for i in allows),
          "remove the internal allow")
    internal_denies = [i for i in denies if re.search(r"\b10\.", rules[i]["destination"])]
    check("internal deny rules are evaluated before the guest allow rules",
          internal_denies and allows and max(internal_denies) < min(allows), "rules are processed top-down")
    last = rules[-1] if rules else {}
    check("the rule table ends with an explicit default deny",
          last.get("action") == "deny" and last.get("destination", "").lower() in {"any", "all", "0.0.0.0/0"},
          "the last row should deny everything not allowed above")

    tr = section(text, "## Test results")
    missing_tests = [t["test_id"] for t in tests if not re.search(rf"\b{re.escape(t['test_id'])}\b", tr)]
    check("every staging test ID is reported, including the retest", not missing_tests, ", ".join(missing_tests))

    mw = section(text, "## Maintenance window")
    wm = re.search(r"Window\s*:\s*([A-Z]+-[\w-]+)", mw)
    wid = wm.group(1) if wm else ""
    entry = calendar.get(wid)
    check("chosen window is a maintenance window in change_calendar.csv",
          entry and entry["type"] == "maintenance window", "Window: <entry_id>")
    clash = True
    span = 0
    if entry and entry["type"] == "maintenance window":
        day = dt.date.fromisoformat(entry["date"])
        s, e = (dt.datetime.strptime(entry[k], "%H:%M") for k in ("start_sgt", "end_sgt"))
        span = int((e - s).total_seconds() // 60)
        clash = False
        for other in calendar.values():
            if other["type"] == "change freeze":
                a, b = (dt.date.fromisoformat(x.strip()) for x in other["date"].split("to"))
                clash |= a <= day <= b
            elif other["type"] == "approved change" and other["date"] == entry["date"]:
                os_, oe = (dt.datetime.strptime(other[k], "%H:%M") for k in ("start_sgt", "end_sgt"))
                clash |= os_ < e and s < oe
    check("chosen window avoids the change freeze and overlapping approved changes", entry and not clash,
          "compare the window with every other calendar entry")
    impl_min = minutes(mw, "Implementation time")
    back_min = minutes(section(text, "## Backout plan"), "Backout time")
    check("implementation time plus backout time fits inside the chosen window",
          impl_min and back_min and span and impl_min + back_min <= span,
          "state 'Implementation time: N minutes' and 'Backout time: N minutes'")

    impl = section(text, "## Implementation steps")
    check("Implementation steps follow the named SOP", "SOP-NET-04" in impl, "cite the SOP ID")
    check("Implementation steps has at least five numbered steps", len(re.findall(r"^\s*\d+\.", impl, re.M)) >= 5,
          "number each step")

    back = section(text, "## Backout plan")
    check("Backout plan states a decision trigger and has at least 40 words",
          re.search(r"trigger", back, re.I) and len(back.split()) >= 40, f"{len(back.split())} words")
    rehearsed = max((int(m) for t in tests for m in re.findall(r"(\d+) minutes", t["notes"])
                     if "backout" in t["test"].lower()), default=0)
    check("Backout time allows at least the time measured in the staging rehearsal",
          back_min is not None and back_min >= rehearsed, "compare with the staging test results")
    ff = section(text, "## Fail forward")
    check("Fail forward explains when it applies and who decides (25+ words)", len(ff.split()) >= 25,
          f"{len(ff.split())} words")

    docs = section(text, "## Documentation updates")
    check("Documentation updates include diagrams", re.search(r"diagram", docs, re.I), "which diagrams change?")
    check("Documentation updates include policies or procedures", re.search(r"polic|procedure", docs, re.I),
          "which policies/procedures change?")
    check("Documentation updates include version control", re.search(r"version control|commit|repositor", docs, re.I),
          "where are configs and documents versioned?")

    vh = [r for r in table_rows(section(text, "## Version history")) if r and re.fullmatch(r"\d+\.\d+", r[0])]
    latest = max((tuple(map(int, r[0].split("."))) for r in vh), default=None)
    check("Version history is filled and its latest version matches the Summary",
          vh and ver and latest == tuple(map(int, ver.group(1).split("."))), "keep the two in step")

    cab = section(text, "## CAB approval")
    chair = re.search(r"CAB chair\s*:\s*(.+)", cab)
    check("CAB approval names the CAB chair from the brief", chair and "Vikram Nair" in chair.group(1),
          "who owns the CAB in the brief?")
    status = re.search(r"Status\s*:\s*(.+)", cab)
    check("CAB status shows the change awaiting a CAB decision (no self-approval)",
          status and re.match(r"\s*(submitted|pending)", status.group(1), re.I), "Submitted or Pending CAB")

    ok, why = readme_check(folder, 2, "02-change-management")
    check("pack README.md index has a Lab 2 row", ok, why)

    fails = 0
    for name, ok, why in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok or not why else f"  -> {why}"))
        fails += 0 if ok else 1
    print(f"RESULT: {'PASS' if fails == 0 else 'FAIL'} - {fails} failure(s) in {len(results)} checks")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
