# Board report outline - Northstar security programme

> Fictional scenario. The Board Audit & Risk Committee asked for one thing: show us our security
> posture, and show us it is improving. This outline gives the headings check_lab17.py expects.

Write `board_report.md` in `17-awareness-capstone/` with these seven headings, in this order:

1. `## Bottom line` - at most 120 words, no jargon: where Northstar stands, the one or two things that
   matter most, and what you need from the committee.
2. `## Posture by domain` - one line or table row per SY0-801 domain (1.0 to 5.0): what the evidence
   shows, and the pack folders it comes from. Where a folder is a gap, say "gap" on that line.
3. `## Top risks` - three to five risks from `15-risk-management/risk_register.csv`, by risk_id, with
   current and target residual score and owner. If Lab 15 is a gap, say so here.
4. `## Improvements` - what has improved, with a measure: for example, the awareness baseline in
   `17-awareness-capstone/awareness_metrics.csv`, the vendor actions from Lab 16, or the incident lessons.
5. `## Open gaps` - every folder that `build_board_evidence.py` reports as MISSING or INCOMPLETE, by
   folder name, with its effect on assurance and how it will be closed. Never invent its content.
6. `## Decisions requested` - two or more decisions, each on its own line starting `- Decision:` and
   containing `Recommendation:` (for example, formal acceptance of a residual risk with an owner and a
   review date, the ConveyTech conditions, MFA for all staff, budget for restore testing).
7. `## Evidence index` - every COMPLETE folder you rely on, by folder name and primary file. The
   committee must be able to open each file.

## The briefing (part 3)

Present for 10 minutes to the committee, played by peers: the committee chair (OWNER_TO_CONFIRM -
the brief does not name the chair), Ahmad Ismail (Head of Internal Audit) and Vikram Nair (CIO).
Each must ask at least one evidence question, such as "show me the file that proves this".
Log each question in `board_qa_log.md` as a table:

| # | Asked by | Question | Answer given | Evidence |
|---|---|---|---|---|

The Evidence cell holds a pack path such as `15-risk-management/risk_register.csv`, or `GAP` with the
folder name when the honest answer is that the evidence does not exist yet.
