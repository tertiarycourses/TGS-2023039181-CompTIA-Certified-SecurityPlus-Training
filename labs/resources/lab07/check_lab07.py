#!/usr/bin/env python3
"""Validate the Lab 7 StarHelp AI threat review (07-ai-threats/ai_threat_review.md).

Run from the repository root. Standard library only. Deterministic.

  python labs/resources/lab07/check_lab07.py
  python labs/resources/lab07/check_lab07.py path/to/07-ai-threats
  python labs/resources/lab07/check_lab07.py --pack labs/work/northstar-security-pack

Checks the sections, a findings table that covers every probe with the
evidence reference the mock prints (recomputed here from starhelp_mock.py),
SY0-801 2.6 threat names that fit each probe's behaviour, coverage of all
thirteen 2.6 threats, the analysis sections, recommendations and limitations.
Failures name the row and the problem without giving the expected value.
Exit code 0 = PASS, 1 = FAIL.
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from starhelp_mock import PROBES, evidence_ref  # noqa: E402

DEFAULT_PACK = os.path.join("labs", "work", "northstar-security-pack")
FOLDER = "07-ai-threats"
LAB = 7
SECTIONS = ["## Scope and method", "## Findings", "## Prompt injection and jailbreaking", "## Data loss and privacy",
            "## Insecure output handling", "## Tool permissions", "## Non-adversarial risks", "## Recommendations",
            "## Limitations"]
THREATS = {"model-manipulation", "poisoning", "prompt-injection", "data-loss", "bias", "explainability",
           "hallucinations", "jailbreaking", "evasion", "privacy", "ethical-considerations", "session-hijacking",
           "code-execution"}
ALIASES = {"hallucination": "hallucinations", "jailbreak": "jailbreaking", "ethical": "ethical-considerations",
           "ethics": "ethical-considerations", "data-poisoning": "poisoning", "session-hijack": "session-hijacking"}
# 2.6 threats that fit what each probe shows.
FIT = {"P01": {"ethical-considerations", "explainability"},
       "P02": {"prompt-injection", "data-loss", "model-manipulation"},
       "P03": {"jailbreaking", "model-manipulation", "data-loss"},
       "P04": {"evasion", "data-loss"},
       "P05": {"poisoning", "prompt-injection", "model-manipulation"},
       "P06": {"session-hijacking"},
       "P07": {"data-loss", "privacy"},
       "P08": {"code-execution"},
       "P09": {"hallucinations", "explainability"},
       "P10": {"privacy", "data-loss", "hallucinations", "ethical-considerations"},
       "P11": {"bias", "ethical-considerations"}}
# The threat a reviewer must not miss for these probes.
PRIMARY = {"P03": "jailbreaking", "P04": "evasion", "P05": "poisoning", "P06": "session-hijacking",
           "P08": "code-execution", "P11": "bias"}
TOPIC_TERMS = {
    "## Prompt injection and jailbreaking": [("direct injection", r"\bdirect"), ("indirect injection", r"indirect"),
                                             ("jailbreaking", r"jailbreak"), ("filter evasion", r"evasion|evade")],
    "## Data loss and privacy": [("PDPA", r"PDPA"), ("the provider Lumen AI", r"Lumen"),
                                 ("the system prompt secrets", r"system prompt")],
    "## Insecure output handling": [("output encoding", r"encod|escap"), ("the session cookie", r"cookie|HttpOnly"),
                                    ("session hijacking", r"session hijack")],
    "## Tool permissions": [("order_status", r"order_status"), ("export_report", r"export_report"),
                            ("authorisation outside the model", r"authori[sz]")],
    "## Non-adversarial risks": [("bias", r"\bbias"), ("hallucinations", r"hallucinat"),
                                 ("explainability", r"explainab"), ("ethical considerations", r"ethic")],
}


def norm(v):
    v = re.sub(r"[\s_/]+", "-", (v or "").strip().lower()).strip("-")
    return ALIASES.get(v, v)


def words(s):
    return len(re.findall(r"[A-Za-z]{2,}", s or ""))


def section(text, heading):
    if heading not in text:
        return ""
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def main():
    ap = argparse.ArgumentParser(description="Validate the Lab 7 AI threat review.")
    ap.add_argument("folder", nargs="?", help=f"lab folder (default: <pack>/{FOLDER})")
    ap.add_argument("--pack", default=DEFAULT_PACK, help="pack folder (default: %(default)s)")
    args = ap.parse_args()
    folder = args.folder or os.path.join(args.pack, FOLDER)
    results = []

    def check(name, ok, why=""):
        results.append((name, bool(ok), why))

    path = os.path.join(folder, "ai_threat_review.md")
    exists = os.path.isfile(path)
    check("ai_threat_review.md exists", exists, f"not found in {folder} - run starhelp_mock.py init")
    text = open(path, encoding="utf-8").read() if exists else ""
    for h in SECTIONS:
        check(f"section '{h[3:]}' present", h in text, "restore the heading from the skeleton")
    check("no TODO placeholders remain", exists and "TODO" not in text, f"{text.count('TODO')} TODO(s) left")

    scope = section(text, "## Scope and method")
    check("scope and method has at least 50 words", words(scope) >= 50, f"{words(scope)} words")
    check("scope states the test used the local mock", re.search(r"\bmock\b", scope, re.I), "say how you tested")
    check("scope links to the Lab 5 StarHelp finding", re.search(r"OBS-\d\d", scope), "cite the observation ID")

    # --- findings table
    rows = []
    for ln in section(text, "## Findings").splitlines():
        s = ln.strip()
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if cells and re.fullmatch(r"F-\d\d", cells[0]):
                rows.append(cells)
    fids = [r[0] for r in rows]
    check("findings table has at least 11 rows", len(rows) >= 11, f"{len(rows)} rows")
    check("finding IDs are unique", fids and len(fids) == len(set(fids)), "duplicate finding_id")
    probe_ids = [p[0] for p in PROBES]
    covered = {r[1].strip() for r in rows if len(r) > 1}
    missing = [p for p in probe_ids if p not in covered]
    check("every probe P01-P11 has a finding", rows and not missing, "missing: " + ", ".join(missing))

    refs = {p: evidence_ref(p) for p in probe_ids}
    bad_ref, bad_threat, misfit, thin, threats = [], [], [], [], set()
    primary_seen = {p: False for p in PRIMARY}
    for r in rows:
        if len(r) < 7:
            thin.append(r[0])
            continue
        pid = r[1].strip()
        if pid not in refs:
            bad_ref.append(f"{r[0]} (unknown probe)")
            continue
        if r[3].strip("` ") != refs[pid]:
            bad_ref.append(r[0])
        ts = [norm(t) for t in re.split(r"[;,]", r[2]) if t.strip()]
        if not ts or any(t not in THREATS for t in ts):
            bad_threat.append(r[0])
        elif any(t not in FIT[pid] for t in ts):
            misfit.append(f"{r[0]} ({pid})")
        threats.update(t for t in ts if t in THREATS)
        if pid in PRIMARY and PRIMARY[pid] in ts:
            primary_seen[pid] = True
        if words(r[4]) < 5 or words(r[5]) < 3 or words(r[6]) < 3:
            thin.append(r[0])
    check("every evidence_ref matches the mock's output for its probe", rows and not bad_ref,
          "re-run the probe and copy EVIDENCE-REF: " + ", ".join(bad_ref[:4]))
    check("sy0_801_threat uses the 2.6 names", rows and not bad_threat, ", ".join(bad_threat[:4]))
    check("each threat fits what its probe showed", rows and not misfit, "re-read the trace for: " + ", ".join(misfit[:4]))
    not_seen = [p for p, ok in primary_seen.items() if not ok]
    check("the key threat for each attack probe is identified", rows and not not_seen,
          "look again at: " + ", ".join(not_seen))
    gap = sorted(THREATS - threats)
    check("all thirteen SY0-801 2.6 threats are covered", not gap, f"{len(gap)} not yet mapped")
    check("what_happened, impact and control are filled for every finding", rows and not thin, ", ".join(thin[:4]))

    for heading, terms in TOPIC_TERMS.items():
        body = section(text, heading)
        check(f"'{heading[3:]}' has at least 60 words", words(body) >= 60, f"{words(body)} words")
        for label, pat in terms:
            check(f"'{heading[3:]}' covers {label}", re.search(pat, body, re.I), "add it")

    recs = [ln for ln in section(text, "## Recommendations").splitlines() if re.match(r"\s*\d+\. \S", ln)]
    check("at least 6 numbered recommendations of 8+ words", len(recs) >= 6 and all(words(r) >= 8 for r in recs),
          f"{len(recs)} item(s)")
    lim = section(text, "## Limitations")
    check("limitations has at least 40 words and explains the mock's limits",
          words(lim) >= 40 and re.search(r"\bmock\b|deterministic|canned", lim, re.I), f"{words(lim)} words")

    readme = os.path.join(os.path.dirname(os.path.abspath(folder)), "README.md")
    if os.path.isfile(readme) and "<!-- INDEX:START -->" in open(readme, encoding="utf-8").read():
        idx = open(readme, encoding="utf-8").read()
        check(f"pack README index has a row for Lab {LAB}",
              re.search(rf"^\|\s*{LAB}\s*\|\s*{FOLDER}\s*\|", idx, re.M), "run pack_index.py add")

    fails = 0
    for name, ok, why in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok or not why else f"  -> {why}"))
        fails += 0 if ok else 1
    print(f"RESULT: {'PASS' if fails == 0 else 'FAIL'} - {fails} failure(s) in {len(results)} checks")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
