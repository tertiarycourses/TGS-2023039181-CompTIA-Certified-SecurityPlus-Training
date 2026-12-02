#!/usr/bin/env python3
"""Validate Lab 15 - GRC artifacts, risk register and business impact analysis.

SYNTHETIC course material. Standard library only. Deterministic. Read-only.
Run from the repository root:

  python labs/resources/lab15/check_lab15.py
  python labs/resources/lab15/check_lab15.py --pack labs/work/northstar-security-pack

Checks 15-risk-management/grc_artifacts.csv, risk_register.csv and bia.md, plus the
Lab 15 row in the pack README.md index. Each failure is named without giving away
the value it expects. Exit code 0 = PASS, 1 = FAIL.
"""
import argparse
import csv
import datetime
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = "15-risk-management"
PEOPLE = {"Hannah Lee", "Vikram Nair", "Jason Tan", "Farah Aziz", "Daniel Wong", "Kumar Selvam",
          "Mei Ling Goh", "Rachel Ong", "Ahmad Ismail", "Siti Rahman", "OWNER_TO_CONFIRM"}
GRC_HEADER = ["doc_id", "title", "artifact_type", "subtype", "gap_note"]
TYPES = {"policy", "standard", "procedure", "guideline", "plan"}
# Classification implied by each document's description in document_library.csv
DOC_RULES = {
    "DOC-01": ("policy", r"information security"),
    "DOC-02": ("plan", r"incident response"),
    "DOC-03": ("guideline", r"benchmark"),
    "DOC-04": ("standard", r"baseline"),
    "DOC-05": ("standard", r"password"),
    "DOC-06": ("procedure", r"\bSOP\b|standard operating"),
    "DOC-07": ("procedure", r"runbook"),
    "DOC-08": ("plan", r"continuity|\bBCP\b"),
    "DOC-09": ("plan", r"disaster|\bDRP\b"),
    "DOC-10": ("policy", r"acceptable use|\bAUP\b"),
    "DOC-11": ("guideline", r"reference architecture"),
    "DOC-12": ("guideline", r"advisor"),
}
RISK_HEADER = ["risk_id", "risk", "asset", "category", "owner", "likelihood", "impact", "inherent_score",
               "current_mitigations", "treatment", "residual_likelihood", "residual_impact", "residual_score",
               "asset_value_sgd", "exposure_factor", "aro", "sle_sgd", "ale_sgd", "review_date", "evidence_source"]
RISK_IDS = [f"RISK-{n:02d}" for n in range(1, 9)]
CATEGORIES = {"operational", "technical", "compliance", "financial", "strategic", "third-party"}
TREATMENTS = {"mitigate", "transfer", "avoid", "accept"}
QUANT = ["asset_value_sgd", "exposure_factor", "aro", "sle_sgd", "ale_sgd"]
BIA_HEADINGS = ["## Scope and method", "## Critical processes", "## Impact over time",
                "## Dependencies and single points of failure", "## Recovery gaps and residual risk"]
PACK_REF = re.compile(r"\b(0[1-9]|1[0-4])-[a-z0-9-]+/[\w.-]+")


class Checker:
    def __init__(self):
        self.n, self.failures, self.warnings = 0, [], []

    def check(self, ok, label):
        self.n += 1
        print(("PASS  " if ok else "FAIL  ") + label)
        if not ok:
            self.failures.append(label)
        return ok

    def warn(self, msg):
        self.warnings.append(msg)
        print("WARN  " + msg)


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        r = csv.DictReader(fh)
        return r.fieldnames or [], [{k: (v or "").strip() for k, v in row.items() if k} for row in r]


def num(v):
    try:
        return float(str(v).replace(",", "").replace("S$", "").strip())
    except ValueError:
        return None


def whole(v):
    x = num(v)
    return int(x) if x is not None and x == int(x) else None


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


def check_grc(c, folder):
    path = folder / "grc_artifacts.csv"
    if not c.check(path.is_file(), "grc_artifacts.csv exists in 15-risk-management"):
        return
    header, rows = read_csv(path)
    if not c.check(header == GRC_HEADER, "grc_artifacts.csv header matches the template"):
        return
    by_id = {r["doc_id"]: r for r in rows}
    c.check(all(d in by_id for d in DOC_RULES), "all twelve DOC rows from document_library.csv are present")
    bad = [r["doc_id"] for r in rows if r["artifact_type"] not in TYPES]
    c.check(not bad, "artifact_type uses policy | standard | procedure | guideline | plan" + (f" (check {', '.join(bad)})" if bad else ""))
    for doc, (kind, sub) in DOC_RULES.items():
        r = by_id.get(doc, {})
        ok = r.get("artifact_type") == kind and re.search(sub, r.get("subtype", ""), re.I) is not None
        c.check(ok, f"{doc}: artifact_type and subtype fit the document's description")
    gaps = [r for r in rows if r["doc_id"].startswith("GAP-")]
    c.check(len(gaps) >= 2 and all(r["artifact_type"] in TYPES and len(r["title"]) > 3 and len(r["gap_note"]) >= 15 for r in gaps),
            "at least two GAP-nn rows record missing artifacts with a type, title and gap_note")
    c.check(len(by_id.get("DOC-02", {}).get("gap_note", "")) >= 15 and len(by_id.get("DOC-10", {}).get("gap_note", "")) >= 15,
            "gap_note explains the weaknesses the library describes for DOC-02 and DOC-10")


def check_register(c, folder, pack):
    path = folder / "risk_register.csv"
    if not c.check(path.is_file(), "risk_register.csv exists in 15-risk-management"):
        return
    header, rows = read_csv(path)
    if not c.check(header == RISK_HEADER, "risk_register.csv header matches the template"):
        return
    ids = [r["risk_id"] for r in rows]
    c.check(all(i in ids for i in RISK_IDS) and len(ids) == len(set(ids)), "RISK-01 to RISK-08 present with unique IDs")
    required = [k for k in RISK_HEADER if k not in QUANT]
    blanks = [f"{r['risk_id']}.{k}" for r in rows for k in required if not r.get(k) or "TODO" in r.get(k, "").upper()]
    c.check(not blanks, "no blank or TODO cells outside the quantitative columns" + (f" (first: {blanks[0]})" if blanks else ""))
    by_id = {r["risk_id"]: r for r in rows}
    c.check(all(r["category"] in CATEGORIES for r in rows), "category uses the vocabulary in risk_appetite.md")
    c.check(by_id.get("RISK-02", {}).get("category") == "third-party", "RISK-02 category reflects who holds the access")
    c.check(all(r["owner"] in PEOPLE for r in rows), "every owner is a named person from the brief or OWNER_TO_CONFIRM")
    scores_ok = all(all(whole(r.get(k)) in range(1, 6) for k in ("likelihood", "impact", "residual_likelihood", "residual_impact")) for r in rows)
    c.check(scores_ok, "likelihood, impact and residual likelihood/impact are whole numbers 1-5")
    math_ok = scores_ok and all(whole(r["inherent_score"]) == whole(r["likelihood"]) * whole(r["impact"]) and
                                whole(r["residual_score"]) == whole(r["residual_likelihood"]) * whole(r["residual_impact"]) for r in rows)
    c.check(math_ok, "inherent_score and residual_score equal likelihood x impact")
    c.check(math_ok and all(whole(r["residual_score"]) <= whole(r["inherent_score"]) for r in rows), "no residual score exceeds its inherent score")
    treats = {r["treatment"] for r in rows}
    c.check(treats <= TREATMENTS and len(treats) >= 3, "treatment uses mitigate | transfer | avoid | accept, with at least three different options used")
    accept_ok = all(r["treatment"] != "accept" or (whole(r["inherent_score"]) is not None and whole(r["inherent_score"]) <= 8
                    and r["residual_score"] == r["inherent_score"]) for r in rows)
    c.check(accept_ok, "accepted risks respect the appetite statement in risk_appetite.md")
    c.check((whole(by_id.get("RISK-01", {}).get("likelihood")) or 0) >= 3, "RISK-01 likelihood reflects the scale rule for events seen in the last 12 months")
    estimates = {r["risk_id"]: r for r in read_csv(HERE / "loss_estimates.csv")[1]}
    for rid, e in estimates.items():
        r = by_id.get(rid, {})
        av, loss = num(e["asset_value_sgd"]), num(e["expected_loss_per_event_sgd"])
        ef, aro = loss / av, num(e["events_observed"]) / num(e["years_observed"])
        ok = (num(r.get("asset_value_sgd", "")) == av and num(r.get("exposure_factor", "")) is not None
              and abs(num(r["exposure_factor"]) - ef) < 0.0005 and num(r.get("aro", "")) is not None and abs(num(r["aro"]) - aro) < 0.005)
        c.check(ok, f"{rid}: asset value, exposure factor and ARO are derived correctly from loss_estimates.csv")
    arith = []
    priced = 0
    for r in rows:
        vals = [num(r.get(k, "")) for k in QUANT]
        if all(v is None for v in vals):
            continue
        priced += 1
        av, ef, aro, sle, ale = vals
        if None in vals or abs(sle - av * ef) > 1 or abs(ale - sle * aro) > 1:
            arith.append(r["risk_id"])
    c.check(not arith and priced >= 3, "SLE = asset value x EF and ALE = SLE x ARO on every priced row" + (f" (check {', '.join(arith)})" if arith else ""))
    qual = [r for r in rows if all(r.get(k, "").lower() in ("n/a", "na") for k in QUANT)]
    c.check(len(qual) >= 2, "at least two risks stay qualitative, with n/a in every quantitative column")

    def is_date(s):
        try:
            datetime.date.fromisoformat(s)
            return True
        except ValueError:
            return False
    c.check(all(is_date(r["review_date"]) for r in rows), "review_date is a YYYY-MM-DD date on every row")
    cited = [r for r in rows if PACK_REF.search(r["evidence_source"])]
    c.check(len(cited) >= 3, "at least three risks cite evidence from an earlier pack folder (01-14) as folder/file")
    for r in cited:
        for m in PACK_REF.finditer(r["evidence_source"]):
            if not (pack / m.group(0)).exists():
                c.warn(f"{r['risk_id']}: cited evidence {m.group(0)} is not in the pack yet - rebuild that lab or record the gap")


def check_bia(c, folder):
    path = folder / "bia.md"
    if not c.check(path.is_file(), "bia.md exists in 15-risk-management"):
        return
    text = path.read_text(encoding="utf-8")
    sec = sections(text)
    for h in BIA_HEADINGS:
        c.check(h in sec and words(sec[h]) >= 30, f"bia.md section '{h[3:]}' is present with at least 30 words")
    table = [l for l in sec.get("## Critical processes", "").splitlines() if l.strip().startswith("|")]
    rows = []
    for line in table[2:]:
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(cells) >= 7:
            rows.append(cells)
    numeric = [r for r in rows if all(num(r[k]) is not None for k in (2, 3, 4, 5))]
    c.check(len(numeric) >= 4 and len(numeric) == len(rows), "the critical processes table has at least four rows with numeric impact, MTD, RTO and RPO")
    c.check(bool(numeric) and all(num(r[4]) <= num(r[3]) for r in numeric), "every RTO is no longer than its MTD")
    names = " ".join(r[0] for r in rows).lower()
    c.check(all(re.search(p, names) for p in (r"e-?commerce|online", r"store|pos", r"warehouse|wms")),
            "the table covers e-commerce, store payments and warehouse fulfilment")
    gaps = sec.get("## Recovery gaps and residual risk", "")
    c.check("14 months" in gaps and re.search(r"RISK-0[1-8]", gaps) is not None,
            "recovery gaps state the backup restore evidence from the brief and link to a register risk_id")


def main():
    ap = argparse.ArgumentParser(description="Validate Lab 15 (synthetic Northstar evidence pack).")
    ap.add_argument("--pack", default="labs/work/northstar-security-pack", help="evidence pack root")
    a = ap.parse_args()
    pack = Path(a.pack)
    folder = pack / FOLDER
    c = Checker()
    if c.check(folder.is_dir(), f"{FOLDER}/ exists in the pack"):
        check_grc(c, folder)
        check_register(c, folder, pack)
        check_bia(c, folder)
    readme = pack / "README.md"
    c.check(readme.is_file() and re.search(r"^\|\s*15\s*\|\s*15-risk-management\s*\|", readme.read_text(encoding="utf-8"), re.M) is not None,
            "README.md index lists Lab 15 (run pack_index.py add)")
    if c.failures:
        print(f"\nRESULT: FAIL - {len(c.failures)} failure(s) in {c.n} checks")
        return 1
    print(f"\nRESULT: PASS - 0 failure(s) in {c.n} checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
