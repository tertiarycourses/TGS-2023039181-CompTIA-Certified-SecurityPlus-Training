#!/usr/bin/env python3
"""Validate the Lab 4 threat profile (04-threat-landscape/threat_profile.md).

Run from the repository root. Standard library only. Deterministic.

  python labs/resources/lab04/check_lab04.py
  python labs/resources/lab04/check_lab04.py path/to/04-threat-landscape
  python labs/resources/lab04/check_lab04.py --pack labs/work/northstar-security-pack

Checks the sections, the intelligence-source classification, the life-cycle
phases, the actor and vector tables (controlled vocabularies, attributes and
cross-references), the vulnerability table (CVSS scores recalculated from each
vector), the likelihood x impact arithmetic and ranking, the top three threats,
the limitations and, when the folder sits inside a pack, the README index row.
Failures name the problem without giving the expected value.
Exit code 0 = PASS, 1 = FAIL.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cvss_calc import base_score, severity  # noqa: E402

DEFAULT_PACK = os.path.join("labs", "work", "northstar-security-pack")
FOLDER = "04-threat-landscape"
LAB = 4
SECTIONS = ["## Intelligence sources", "## Intelligence life cycle", "## Threat actors", "## Threat vectors",
            "## Vulnerability intelligence", "## Likelihood and impact", "## Top three threats", "## Limitations"]
SOURCE_TYPES = {"osint", "commercial", "government", "isac", "dark-web", "internal"}
# Source categories that fit each note's stated origin.
SOURCE_FIT = {"TI-01": {"government"}, "TI-02": {"isac"}, "TI-03": {"commercial"},
              "TI-04": {"dark-web", "commercial"}, "TI-05": {"internal"}, "TI-06": {"osint"},
              "TI-07": {"osint", "internal"}, "TI-08": {"internal"}, "TI-09": {"government"}, "TI-10": {"osint"}}
ACTOR_TYPES = {"organized-crime", "state-sponsored", "terrorist", "hacktivist", "unskilled-attacker",
               "insider", "accidental", "competitor"}
ACTOR_ALIASES = {"organised-crime": "organized-crime", "crime-syndicate": "organized-crime",
                 "unskilled": "unskilled-attacker", "accidental-unintentional": "accidental",
                 "unintentional": "accidental", "nation-state": "state-sponsored"}
MOTIVATIONS = {"financial", "influence", "intellectual-property", "notoriety", "espionage", "fear-chaos",
               "extortion", "general-curiosity", "revenge", "ideological", "political", "ethical"}
LEVELS = {"low", "medium", "high"}
FAMILIES = {"message", "image", "attachment", "browser", "network", "remote-access", "endpoint",
            "supply-chain", "external-media", "human", "iot", "ot", "physical", "signal"}
REQUIRED_FAMILIES = ["message", "browser", "remote-access", "supply-chain", "ot"]
PHASES = [("requirements / planning", r"requirement|planning|direction"), ("collection", r"collect"),
          ("processing", r"process"), ("analysis", r"analy[sz]"), ("dissemination", r"disseminat"),
          ("feedback", r"feedback")]
ASSET_FIT = {"ADV-01": r"vpngw01", "ADV-02": r"legacy01", "ADV-03": r"shop-web|shop\.northstar", "ADV-04": r"plc-gw01"}


def norm(value):
    return re.sub(r"[\s_/]+", "-", value.strip().lower()).strip("-")


def section(text, heading):
    if heading not in text:
        return ""
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def table(body, first_col_re):
    rows = []
    for ln in body.splitlines():
        s = ln.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if cells and re.fullmatch(first_col_re, cells[0]):
            rows.append(cells)
    return rows


def words(s):
    return len(re.findall(r"[A-Za-z]{2,}", s))


def main():
    ap = argparse.ArgumentParser(description="Validate the Lab 4 threat profile.")
    ap.add_argument("folder", nargs="?", help=f"lab folder (default: <pack>/{FOLDER})")
    ap.add_argument("--pack", default=DEFAULT_PACK, help="pack folder (default: %(default)s)")
    args = ap.parse_args()
    folder = args.folder or os.path.join(args.pack, FOLDER)
    results = []

    def check(name, ok, why=""):
        results.append((name, bool(ok), why))

    path = os.path.join(folder, "threat_profile.md")
    exists = os.path.isfile(path)
    check("threat_profile.md exists", exists, f"not found in {folder} - run threat_kit.py init")
    text = open(path, encoding="utf-8").read() if exists else ""

    for h in SECTIONS:
        check(f"section '{h[3:]}' present", h in text, "restore the heading from the skeleton")
    check("no TODO placeholders remain", exists and "TODO" not in text, f"{text.count('TODO')} TODO(s) left")

    # --- intelligence sources
    src = table(section(text, "## Intelligence sources"), r"TI-\d\d")
    ids = [r[0] for r in src]
    check("all ten intelligence notes classified once each", sorted(ids) == sorted(SOURCE_FIT),
          f"{len(set(ids))} distinct TI rows")
    bad_type, misfit, bad_rel, thin = [], [], [], []
    for r in src:
        if len(r) < 4:
            thin.append(r[0])
            continue
        st = norm(r[1])
        if st not in SOURCE_TYPES:
            bad_type.append(r[0])
        elif r[0] in SOURCE_FIT and st not in SOURCE_FIT[r[0]]:
            misfit.append(r[0])
        if norm(r[2]) not in LEVELS:
            bad_rel.append(r[0])
        if words(r[3]) < 4:
            thin.append(r[0])
    check("source_type uses the allowed values", src and not bad_type, ", ".join(bad_type))
    check("source_type fits each note's stated origin", src and not misfit,
          "re-read the origin line of: " + ", ".join(misfit))
    check("reliability is high, medium or low", src and not bad_rel, ", ".join(bad_rel))
    check("relevance_to_northstar explained (4+ words) for every note", src and not thin, ", ".join(thin))
    check("at least 5 different source types used", len({norm(r[1]) for r in src} & SOURCE_TYPES) >= 5,
          "see the intelligence sources taught in 2.1")

    # --- life cycle
    lc = section(text, "## Intelligence life cycle")
    steps = [ln for ln in lc.splitlines() if re.match(r"\s*\d+\. ", ln)]
    check("life cycle has at least six numbered steps", len(steps) >= 6, f"{len(steps)} found")
    positions = []
    for label, pat in PHASES:
        m = re.search(pat, lc, re.I)
        positions.append(m.start() if m else -1)
    missing = [PHASES[i][0] for i, p in enumerate(positions) if p < 0]
    check("life cycle names all six phases", not missing, "missing: " + ", ".join(missing))
    check("life-cycle phases appear in the correct order",
          not missing and positions == sorted(positions), "check the sequence taught in 2.1")

    # --- actors
    actors = table(section(text, "## Threat actors"), r"A-\d\d")
    aids = [r[0] for r in actors]
    check("at least 5 threat actors", len(actors) >= 5, f"{len(actors)} found")
    check("actor IDs are unique", aids and len(aids) == len(set(aids)), "duplicate actor_id")
    types, mots, problems = set(), set(), []
    for r in actors:
        if len(r) < 7:
            problems.append(f"{r[0]}: {len(r)} cells")
            continue
        t = ACTOR_ALIASES.get(norm(r[1]), norm(r[1]))
        if t not in ACTOR_TYPES:
            problems.append(f"{r[0]}: actor_type")
            continue
        types.add(t)
        ie = norm(r[2])
        if ie not in {"internal", "external"}:
            problems.append(f"{r[0]}: internal_external")
        elif (t in {"insider", "accidental"}) != (ie == "internal"):
            problems.append(f"{r[0]}: internal_external does not fit the actor type")
        if norm(r[3]) not in LEVELS or norm(r[4]) not in LEVELS:
            problems.append(f"{r[0]}: resources_funding/sophistication must be low, medium or high")
        if t == "unskilled-attacker" and norm(r[4]) != "low":
            problems.append(f"{r[0]}: sophistication does not fit the actor type")
        if t == "state-sponsored" and norm(r[3]) != "high":
            problems.append(f"{r[0]}: resources_funding does not fit the actor type")
        ms = [norm(m) for m in re.split(r"[;,]", r[5]) if m.strip()]
        if not ms or any(m not in MOTIVATIONS for m in ms):
            problems.append(f"{r[0]}: motivations must use the SY0-801 list")
        mots.update(m for m in ms if m in MOTIVATIONS)
        if not re.search(r"TI-\d\d|ADV-\d\d|brief|lab\s?\d", r[6], re.I):
            problems.append(f"{r[0]}: evidence must cite a TI note, the brief or a lab")
    check("every actor row is complete and well formed", actors and not problems, "; ".join(problems[:4]))
    check("at least 5 different actor types", len(types) >= 5, f"{len(types)} found")
    for need, why in (("organized-crime", "last quarter's phishing crew"), ("insider", "see TI-08"),
                      ("accidental", "staff and shadow IT"), ("hacktivist", "see TI-06")):
        check(f"actor types include {need}", need in types, why)
    check("at least 6 different motivations used", len(mots) >= 6, f"{len(mots)} found")

    # --- vectors
    vectors = table(section(text, "## Threat vectors"), r"V-\d\d")
    vids = [r[0] for r in vectors]
    check("at least 10 threat vectors", len(vectors) >= 10, f"{len(vectors)} found")
    check("vector IDs are unique", vids and len(vids) == len(set(vids)), "duplicate vector_id")
    fams, problems = set(), []
    for r in vectors:
        if len(r) < 6:
            problems.append(f"{r[0]}: {len(r)} cells")
            continue
        f = re.sub(r"-based$", "", norm(r[1]))
        if f not in FAMILIES:
            problems.append(f"{r[0]}: vector_family")
        fams.add(f)
        refs = set(re.findall(r"A-\d\d", r[4]))
        if not refs or refs - set(aids):
            problems.append(f"{r[0]}: actor_id must reference rows in Threat actors")
        if words(r[2]) < 2 or words(r[3]) < 1 or not r[5]:
            problems.append(f"{r[0]}: specific_vector, entry point and existing_control must be filled")
    check("every vector row is complete and well formed", vectors and not problems, "; ".join(problems[:4]))
    check("at least 9 different vector families", len(fams & FAMILIES) >= 9, f"{len(fams & FAMILIES)} found")
    for need in REQUIRED_FAMILIES:
        check(f"vector families include {need}", need in fams, "the scenario brief describes one")

    # --- vulnerability intelligence
    with open(os.path.join(HERE, "advisories.json"), encoding="utf-8") as fh:
        advs = {a["id"]: a for a in json.load(fh)["advisories"]}
    vbody = section(text, "## Vulnerability intelligence")
    vrows = table(vbody, r"ADV-\d\d")
    listed = [r[0] for r in vrows]
    check("every advisory that affects a Northstar asset is listed once", sorted(listed) == sorted(ASSET_FIT),
          "compare products and affected versions with estate_software.csv")
    check("an advisory for a product Northstar does not run is not listed as affecting it", vrows and "ADV-05" not in listed,
          "re-check the estate")
    check("the excluded advisory is named with a reason", re.search(r"ADV-05", vbody) and words(vbody) > 20,
          "add a sentence under the table")
    problems = []
    for r in vrows:
        a = advs.get(r[0])
        if not a or len(r) < 8:
            problems.append(f"{r[0]}: unknown advisory or missing cells")
            continue
        if r[1] != a["cve"]:
            problems.append(f"{r[0]}: cve does not match the advisory")
        if r[2].strip("` ") != a["cvss_vector"]:
            problems.append(f"{r[0]}: cvss_vector does not match the advisory")
        expected = base_score(a["cvss_vector"])
        try:
            score_ok = abs(float(r[3]) - expected) < 0.05
        except ValueError:
            score_ok = False
        if not score_ok:
            problems.append(f"{r[0]}: base_score does not match its vector")
        if norm(r[4]) != severity(expected):
            problems.append(f"{r[0]}: severity band does not match the score")
        if r[0] in ASSET_FIT and not re.search(ASSET_FIT[r[0]], r[5], re.I):
            problems.append(f"{r[0]}: northstar_asset does not match the estate")
        if norm(r[6]) != ("yes" if a["exploited_in_wild"] else "no"):
            problems.append(f"{r[0]}: exploited does not match the advisory")
        if r[7].upper() not in {"P1", "P2", "P3", "P4"}:
            problems.append(f"{r[0]}: priority must be P1-P4")
    check("vulnerability rows match the advisories and recalculated CVSS", vrows and not problems,
          "; ".join(problems[:4]))
    adv1 = [r for r in vrows if r[0] == "ADV-01" and len(r) >= 8]
    check("the exploited, internet-facing advisory has the top priority", adv1 and adv1[0][7].upper() == "P1",
          "prioritise by exploitation and exposure, not by score alone")

    # --- likelihood and impact
    scen = table(section(text, "## Likelihood and impact"), r"S-\d\d")
    sids = [r[0] for r in scen]
    check("at least 6 risk scenarios", len(scen) >= 6, f"{len(scen)} found")
    check("scenario IDs are unique", sids and len(sids) == len(set(sids)), "duplicate scenario_id")
    problems, risks = [], []
    for r in scen:
        if len(r) < 8:
            problems.append(f"{r[0]}: {len(r)} cells")
            risks.append(-1)
            continue
        if set(re.findall(r"A-\d\d", r[2])) - set(aids) or not re.findall(r"A-\d\d", r[2]):
            problems.append(f"{r[0]}: actor_id must reference Threat actors")
        if set(re.findall(r"V-\d\d", r[3])) - set(vids) or not re.findall(r"V-\d\d", r[3]):
            problems.append(f"{r[0]}: vector_id must reference Threat vectors")
        try:
            lk, im, rs = int(r[4]), int(r[5]), int(r[6])
            if not (1 <= lk <= 5 and 1 <= im <= 5):
                problems.append(f"{r[0]}: likelihood and impact must be 1-5")
            elif rs != lk * im:
                problems.append(f"{r[0]}: risk_score is not likelihood x impact")
            risks.append(rs)
        except ValueError:
            problems.append(f"{r[0]}: likelihood, impact and risk_score must be whole numbers")
            risks.append(-1)
        if words(r[7]) < 5:
            problems.append(f"{r[0]}: rationale needs 5+ words")
    check("every scenario row is complete and its arithmetic is correct", scen and not problems,
          "; ".join(problems[:4]))
    check("scenarios are ranked by risk_score, highest first", risks and risks == sorted(risks, reverse=True),
          "use threat_kit.py rank")
    check("a scenario covers the credential-phishing threat",
          any(re.search(r"phish", " ".join(r[1:2] + r[7:8]), re.I) for r in scen), "the board asked about it")

    # --- top three
    top = [ln for ln in section(text, "## Top three threats").splitlines() if re.match(r"\s*[1-3]\. ", ln)]
    check("top three threats: three numbered items of 12+ words", len(top) >= 3 and all(words(t) >= 12 for t in top),
          f"{len(top)} item(s)")
    cited = [re.findall(r"S-\d\d", t) for t in top]
    check("each top threat cites a scenario ID from the table",
          len(top) >= 3 and all(c and set(c) <= set(sids) for c in cited), "cite S-xx")
    valid_risks = sorted((x for x in risks if x >= 0), reverse=True)
    third = valid_risks[2] if len(valid_risks) >= 3 else None
    rmap = {r[0]: rk for r, rk in zip(scen, risks)}
    check("top three threats are among the highest-risk scenarios",
          third is not None and all(c and rmap.get(c[0], -1) >= third for c in cited),
          "the top three should follow your own ranking")

    lim = section(text, "## Limitations")
    check("limitations section has at least 40 words", words(lim) >= 40, f"{words(lim)} words")

    # --- pack index (only when the folder sits inside a pack)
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
