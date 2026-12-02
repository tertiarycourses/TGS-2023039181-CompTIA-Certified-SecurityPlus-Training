#!/usr/bin/env python3
"""Compute weighted totals from the Lab 8 weighted comparison table.

Run from the repository root. Standard library only. Deterministic.

  python labs/resources/lab08/score_options.py \
      labs/work/northstar-security-pack/08-architecture-models/architecture_comparison.md

Reads the table under '## Weighted comparison':

  | consideration | type | weight | option_a | option_b | option_c | rationale |

and prints weight x score for every row plus the total for each option.
Rows whose weight or scores are not whole numbers 1-5 are reported and skipped.
"""
import os
import sys

COLS = ["consideration", "type", "weight", "option_a", "option_b", "option_c", "rationale"]
HEADER = "| " + " | ".join(COLS) + " |"
OPTIONS = ["option_a", "option_b", "option_c"]
LABEL = {"option_a": "Option A", "option_b": "Option B", "option_c": "Option C"}


def section(text, heading):
    if heading not in text:
        return ""
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def table_rows(text):
    """Return the weighted comparison rows as dicts (header and separator excluded)."""
    rows = []
    for ln in section(text, "## Weighted comparison").splitlines():
        s = ln.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if not cells or cells[0] == "consideration" or set(cells[0]) <= set("-: "):
            continue
        rows.append(dict(zip(COLS, cells + [""] * (len(COLS) - len(cells)))))
    return rows


def as_score(value):
    return int(value) if value.isdigit() and 1 <= int(value) <= 5 else None


def totals(rows):
    """Weighted totals per option, using only well-formed rows."""
    out = {o: 0 for o in OPTIONS}
    for r in rows:
        w = as_score(r["weight"])
        scores = [as_score(r[o]) for o in OPTIONS]
        if w is None or None in scores:
            continue
        for o, s in zip(OPTIONS, scores):
            out[o] += w * s
    return out


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else \
        "labs/work/northstar-security-pack/08-architecture-models/architecture_comparison.md"
    if not os.path.exists(path):
        sys.exit(f"ERROR: {path} not found. Run: python labs/resources/lab08/check_lab08.py --init")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if HEADER not in text:
        sys.exit("ERROR: the weighted comparison header row is missing or changed. Restore it from the template.")
    rows = table_rows(text)
    print(f"{'consideration':<28} {'w':>2}   {'A':>3} {'B':>3} {'C':>3}")
    for r in rows:
        w = as_score(r["weight"])
        scores = [as_score(r[o]) for o in OPTIONS]
        if w is None or None in scores:
            print(f"{r['consideration'][:28]:<28}  SKIPPED - weight and scores must be whole numbers 1-5")
            continue
        print(f"{r['consideration'][:28]:<28} {w:>2}   " + " ".join(f"{w * s:>3}" for s in scores))
    t = totals(rows)
    best = max(t.values())
    leaders = [o for o in OPTIONS if t[o] == best]
    print("\nWeighted totals: " + ", ".join(f"{LABEL[o]}={t[o]}" for o in OPTIONS))
    if len(leaders) == 1:
        print(f"Highest weighted total: {LABEL[leaders[0]]}")
    else:
        print("Tie at the top - adjust a weight or score, or explain the tie-break under '## Recommendation'.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
