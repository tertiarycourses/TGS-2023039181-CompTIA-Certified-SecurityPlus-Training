#!/usr/bin/env python3
"""Validate Lab 17 - awareness programme and the capstone board report.

SYNTHETIC course material. Standard library only. Deterministic. Read-only.
Run from the repository root:

  python labs/resources/lab17/check_lab17.py
  python labs/resources/lab17/check_lab17.py --pack labs/work/northstar-security-pack

Part 1: awareness_programme.md and awareness_metrics.csv.
Part 2: evidence_status.csv and board_report.md - every missing or incomplete folder from
        Labs 1-16 must be declared as an open gap and never presented as evidence.
Part 3: board_qa_log.md, and the Lab 17 row in the pack README.md index.
A pack with missing earlier folders can still pass, provided every gap is declared.
Each failure is named without giving away the value it expects. Exit code 0 = PASS, 1 = FAIL.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from awareness_metrics import COLUMNS as METRIC_COLUMNS, compute  # noqa: E402
from build_board_evidence import CAPSTONE, COLUMNS as EVIDENCE_COLUMNS, folder_status, scan  # noqa: E402

AP_HEADINGS = ["## Audience and training types", "## Delivery mechanisms", "## Training topics",
               "## Metrics and reporting", "## 90-day plan"]
BR_HEADINGS = ["## Bottom line", "## Posture by domain", "## Top risks", "## Improvements", "## Open gaps",
               "## Decisions requested", "## Evidence index"]
TOPICS = [r"social engineering", r"business email compromise|\bBEC\b", r"password", r"remote|hybrid|telework",
          r"\bBYOD\b|bring your own device", r"removable media", r"situational awareness",
          r"operational security|\bOPSEC\b", r"emerging"]
PACK_PATH = re.compile(r"\b\d\d-[a-z0-9-]+/[\w.-]+")


class Checker:
    def __init__(self):
        self.n, self.failures = 0, []

    def check(self, ok, label):
        self.n += 1
        print(("PASS  " if ok else "FAIL  ") + label)
        if not ok:
            self.failures.append(label)
        return ok


def sections(text):
    out, current = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            current = line.strip()
            out[current] = []
        elif current:
            out[current].append(line)
    return {k: "\n".join(v) for k, v in out.items()}


def words(text):
    return len(re.findall(r"[A-Za-z0-9$%.,/-]+", re.sub(r"\(.*?\)", "", text))) if text else 0


def has(text, pattern):
    return re.search(pattern, text or "", re.I) is not None


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        r = csv.DictReader(fh)
        return r.fieldnames or [], [{k: (v or "").strip() for k, v in row.items() if k} for row in r]


def part1(c, cap):
    path = cap / "awareness_programme.md"
    if not c.check(path.is_file(), "awareness_programme.md exists in 17-awareness-capstone"):
        return
    sec = sections(path.read_text(encoding="utf-8"))
    for h in AP_HEADINGS:
        c.check(h in sec and words(sec[h]) >= 40, f"awareness_programme.md section '{h[3:]}' is present with at least 40 words")
    aud = sec.get("## Audience and training types", "")
    c.check(all(has(aud, p) for p in (r"onboarding|initial", r"ongoing", r"targeted", r"corrective")),
            "all four types of training are assigned to audiences")
    dm = sec.get("## Delivery mechanisms", "")
    c.check(all(has(dm, p) for p in (r"\bLMS\b|learning management", r"self-service", r"one-to-one", r"one-to-many")),
            "all four delivery mechanisms are used")
    tp = sec.get("## Training topics", "")
    c.check(sum(has(tp, p) for p in TOPICS) >= 8, "at least eight of the nine common training topics are covered")
    mr = sec.get("## Metrics and reporting", "")
    c.check(has(mr, r"behaviou?r risk scor") and has(mr, r"managerial report|manager"),
            "metrics and reporting cover managerial reports and personnel behaviour risk scoring")
    expected = compute()
    mpath = cap / "awareness_metrics.csv"
    ok = False
    if mpath.is_file():
        header, rows = read_csv(mpath)
        ok = header == METRIC_COLUMNS and len(rows) == len(expected) and all(
            all(str(e[k]) == r.get(k, "") for k in METRIC_COLUMNS) for e, r in zip(expected, rows))
    c.check(ok, "awareness_metrics.csv exists and matches awareness_metrics.py (re-run it if you edited the file)")
    c.check(expected[0]["department"].lower() in aud.lower(),
            "targeted training names the department with the highest behaviour risk score in awareness_metrics.csv")
    plan = sec.get("## 90-day plan", "")
    c.check(all(w in plan for w in ("0-30", "31-60", "61-90")), "the 90-day plan uses the windows 0-30, 31-60 and 61-90")


def part2(c, pack, cap):
    live = scan(pack)
    status = folder_status(live)
    gaps = [f for f, s in status.items() if s != "COMPLETE"]
    complete = [f for f, s in status.items() if s == "COMPLETE"]
    epath = cap / "evidence_status.csv"
    ok = False
    if epath.is_file():
        header, rows = read_csv(epath)
        key = lambda r: (r["folder"], r["primary_file"], r["folder_status"], r["file_status"], r["data_rows"])
        ok = header == EVIDENCE_COLUMNS and [key(r) for r in rows] == [key(r) for r in live]
    c.check(ok, "evidence_status.csv exists and reflects the pack as it is now (re-run build_board_evidence.py)")
    path = cap / "board_report.md"
    if not c.check(path.is_file(), "board_report.md exists in 17-awareness-capstone"):
        return
    text = path.read_text(encoding="utf-8")
    sec = sections(text)
    for h in BR_HEADINGS:
        c.check(h in sec and words(sec[h]) >= 25, f"board_report.md section '{h[3:]}' is present with at least 25 words")
    c.check(words(sec.get("## Bottom line", "")) <= 120, "the bottom line is no more than 120 words")
    pos = sec.get("## Posture by domain", "")
    c.check(all(re.search(rf"\b{d}\.0\b|domain {d}\b", pos, re.I) for d in range(1, 6)), "posture is reported for all five SY0-801 domains")
    og = sec.get("## Open gaps", "")
    undeclared = [f for f in gaps if f not in og]
    c.check(not undeclared, f"every MISSING or INCOMPLETE folder is declared in Open gaps ({len(undeclared)} not declared)")
    outside = [l for h, body in sec.items() if h != "## Open gaps" for l in body.splitlines()]
    invented = [f for f in gaps for l in outside if f in l and not has(l, r"\bgap|missing|incomplete|not available")]
    c.check(not invented, "no missing or incomplete folder is presented as evidence outside Open gaps")
    ei = sec.get("## Evidence index", "")
    uncited = [f for f in complete if f not in ei and f not in og]
    c.check(not uncited, f"every COMPLETE folder is cited in the Evidence index ({len(uncited)} not cited)")
    tr = sec.get("## Top risks", "")
    if status.get("15-risk-management") == "COMPLETE":
        _, reg = read_csv(pack / "15-risk-management" / "risk_register.csv")
        ids = {r.get("risk_id", "") for r in reg}
        named = set(re.findall(r"RISK-\d\d", tr))
        c.check(len(named & ids) >= 3 and not named - ids, "top risks name at least three risk_ids that exist in the Lab 15 register")
    else:
        c.check("15-risk-management" in tr and has(tr, r"gap|missing|incomplete"), "top risks state that the Lab 15 register is a gap")
    c.check(has(sec.get("## Improvements", ""), r"awareness_metrics\.csv"), "improvements cite the awareness baseline from part 1")
    decisions = [l for l in sec.get("## Decisions requested", "").splitlines()
                 if l.strip().startswith("- Decision:") and "Recommendation:" in l]
    c.check(len(decisions) >= 2, "at least two decisions are requested, each with a recommendation")


def part3(c, pack, cap):
    path = cap / "board_qa_log.md"
    rows = []
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            cells = [x.strip() for x in line.strip().strip("|").split("|")] if line.strip().startswith("|") else []
            if len(cells) >= 5 and cells[0].isdigit():
                rows.append(cells)
    askers = {r[1] for r in rows if r[1]}
    c.check(len(rows) >= 3 and len(askers) >= 3, "board_qa_log.md logs at least three questions from three different committee members")
    bad = []
    for r in rows:
        ev = r[-1]
        paths = PACK_PATH.findall(ev)
        if not paths and "GAP" not in ev:
            bad.append(r[0])
        bad += [r[0] for p in paths if not (pack / p).exists() and "GAP" not in ev]
    c.check(rows != [] and not bad, "every answer cites an existing pack file or declares GAP" + (f" (check question {bad[0]})" if bad else ""))


def main():
    ap = argparse.ArgumentParser(description="Validate Lab 17 (synthetic Northstar evidence pack).")
    ap.add_argument("--pack", default="labs/work/northstar-security-pack", help="evidence pack root")
    a = ap.parse_args()
    pack = Path(a.pack)
    cap = pack / CAPSTONE
    c = Checker()
    if c.check(cap.is_dir(), f"{CAPSTONE}/ exists in the pack"):
        print("-- Part 1: awareness programme")
        part1(c, cap)
        print("-- Part 2: security programme report")
        part2(c, pack, cap)
        print("-- Part 3: board briefing")
        part3(c, pack, cap)
    readme = pack / "README.md"
    c.check(readme.is_file() and re.search(r"^\|\s*17\s*\|\s*17-awareness-capstone\s*\|", readme.read_text(encoding="utf-8"), re.M) is not None,
            "README.md index lists Lab 17 (run pack_index.py add)")
    if c.failures:
        print(f"\nRESULT: FAIL - {len(c.failures)} failure(s) in {c.n} checks")
        return 1
    print(f"\nRESULT: PASS - 0 failure(s) in {c.n} checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
