# Lab 17 — Run the Awareness Programme and Brief the Northstar Board

- **Course:** CompTIA Security+ Certification (SY0-801 V8)
- **Version:** v4.0 (30 November 2026)
- **Topic 5:** Security Program Management and Oversight
- **Maps to:** SY0-801 5.6 plus the capstone across domains 1.0-5.0: design a measured security awareness programme from simulation and training data, then integrate the evidence from Labs 1-16 into a board report that declares every gap, and brief the Board Audit & Risk Committee
- **Tools:** Python 3.10+, labs/resources/lab17 (awareness_metrics.py, build_board_evidence.py, check_lab17.py, outline, data)

**Duration:** 195 minutes

---

> **Lab Simulator - try it first.** [Completion Rate Is Not Behaviour: Find the Department at Risk](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=17) (SY0-801 objective 5.6). Answer the exam-style question, press **Simulate it** to watch the trap, then **Proceed** to the fix. It runs in your browser; nothing to install.

## Goal

A 17-awareness-capstone folder holding the awareness programme and its metrics, the evidence status of Labs 1-16, a seven-section board report with declared gaps, and a logged board Q&A, with check_lab17.py reporting RESULT: PASS.

## What You Will Do

This lab runs in three parts across Day 5. In part 1 you turn synthetic phishing simulation and training data into awareness metrics and personnel behaviour risk scores, and design a targeted, measured 90-day awareness programme. In part 2 you assemble the security programme report: a script checks which of the sixteen earlier folders are complete, and you write a board report whose every claim cites a file, declaring each missing folder as an open gap rather than inventing it. In part 3 you brief the Board Audit & Risk Committee, played by your peers, and log their evidence questions.

## What You Will Build

17-awareness-capstone/ with awareness_programme.md, awareness_metrics.csv, evidence_status.csv/.md, board_report.md (seven sections) and board_qa_log.md

## Prerequisites

- 15-risk-management/ and 16-third-party-compliance/ are complete and both checkers report RESULT: PASS.
- python labs/resources/lab01/pack_index.py show lists the labs you completed; missing labs become declared gaps.
- You have read labs/resources/lab17/board_report_outline.md before part 2.

> **Rejoin path.** If a prerequisite artifact is missing, use the Rejoin Path in [the labs index](README.md), reconstruct the named checkpoint, and verify it before continuing.

> **Data note.** Use only the synthetic Northstar files supplied in labs/resources/. Every attack, scan and log exercise runs against local, deterministic practice files only - never scan, probe or test a system you are not explicitly authorised to test.

## Steps

**1. Part 1 - the awareness programme. Create the Lab 17 folder. The helper makes 17-awareness-capstone/ in the pack and copies the awareness programme template into it as awareness_programme.md. It never overwrites an existing file, so you can safely re-run it at the start of part 2 or part 3 if you change machines.**

```text
python labs/resources/lab17/awareness_metrics.py init
```

**2. Compute the baseline. The script reads three quarters of synthetic phishing simulations and refresher completion for all 900 staff, prints a managerial report per department and writes awareness_metrics.csv. Note the click, credential-entry and report rates, the trend since Q1, and which department has the highest personnel behaviour risk score. Scores are per department, never per named person.**

```text
python labs/resources/lab17/awareness_metrics.py
```

**3. Write the first three sections of awareness_programme.md. Under Audience and training types, assign initial/onboarding, ongoing, targeted and corrective training, and name the highest-risk department and what it receives first. Under Delivery mechanisms, use the LMS, self-service portals, one-to-one and one-to-many sessions for the right audiences. Under Training topics, tie each common topic to a Northstar example or risk_id.**

**4. Finish part 1. Under Metrics and reporting, give a baseline and a 90-day target for each metric from awareness_metrics.csv, describe the monthly managerial report, and explain how behaviour risk scoring is used fairly and in line with the PDPA. Under 90-day plan, list actions in the windows 0-30, 31-60 and 61-90, each with an owner and a measure.**

**5. Part 2 - the security programme report. Build the evidence status. The script checks Labs 1-16 by their fixed folder and primary file names, counts CSV rows, hashes each file and writes evidence_status.csv and evidence_status.md. Every MISSING or INCOMPLETE folder it lists is an open gap you must declare in the report: never fill a gap by inventing its content.**

```text
python labs/resources/lab17/build_board_evidence.py
```

**6. Compare the evidence status with the README index you have kept since Lab 1. The two must agree: the README says what each folder proves, and the evidence status proves which files exist. If a lab you completed is not indexed, add its row now with pack_index.py add, then re-run build_board_evidence.py.**

```text
python labs/resources/lab01/pack_index.py show
```

**7. Read labs/resources/lab17/board_report_outline.md and start board_report.md with its seven headings. Write Posture by domain with one row for each SY0-801 domain, 1.0 to 5.0, citing the folders behind it. Under Top risks, take three to five risks from 15-risk-management/risk_register.csv by risk_id, in plain words. Under Improvements, cite awareness_metrics.csv and the vendor and incident evidence.**

**8. Write Open gaps, listing every MISSING or INCOMPLETE folder by name, its effect on assurance and how it will be closed. Write at least two lines starting '- Decision:' that each contain 'Recommendation:', such as the ConveyTech conditions or MFA for all staff. List every complete folder in Evidence index. Write the Bottom line last, in no more than 120 words.**

**9. Use an approved AI assistant to test the plain-language clarity of your Bottom line and Decisions sections. Paste only your synthetic text and accept wording changes only, never new facts or numbers: every claim must still trace to a file in the pack.**

```text
You are a non-technical board member of a FICTIONAL retailer. Read these two
sections of a security report. List every sentence you would not understand,
or that sounds certain without evidence, and suggest plainer wording.
Do not add facts, numbers or recommendations.
<paste the Bottom line and Decisions requested sections>
```

**10. Part 3 - brief the board. Present for 10 minutes to peers playing the committee chair, Ahmad Ismail and Vikram Nair. Each asks at least one evidence question, such as 'show me the file that proves this'. Answer from the pack, and log every question in board_qa_log.md using the outline's table: the Evidence cell holds a pack path, or GAP and the folder name when the honest answer is that the evidence does not exist.**

**11. Record Lab 17 in the pack index. If you changed any file in folders 01-16 after part 2, re-run build_board_evidence.py first so evidence_status.csv matches the pack the committee saw. The index row and the evidence status together are the record of exactly which evidence supported the briefing.**

```text
python labs/resources/lab01/pack_index.py add --lab 17 --folder 17-awareness-capstone --files "awareness_programme.md; awareness_metrics.csv; evidence_status.csv; board_report.md; board_qa_log.md" --proves "Northstar has a measured awareness programme and a board report whose every claim and gap traces to the evidence pack"
```

**12. Validate the capstone. The checker runs 34 checks across all three parts and accepts declared gaps: a pack with missing earlier folders still passes when every gap is declared and never cited as evidence. Fix each FAIL and re-run until it reports RESULT: PASS.**

```text
python labs/resources/lab17/check_lab17.py
```

## Test It

Run `python labs/resources/lab17/check_lab17.py`. It must end with RESULT: PASS - 0 failure(s) in 34 checks. That means the awareness programme has five substantial sections that use all four training types and delivery mechanisms, cover at least eight common topics, target the highest-risk department and plan in three windows; awareness_metrics.csv and evidence_status.csv match the scripts and the pack as it is now; the board report has seven sections, a bottom line of 120 words or fewer, all five domains, real risk_ids from Lab 15, at least two decisions with recommendations, every complete folder indexed, and every missing folder declared as a gap and never cited as evidence; the Q&A log holds three or more questions from three members, each answered from a pack file or declared GAP; and README.md lists Lab 17.

## Checkpoint for the Next Lab

This is the final checkpoint. Keep the whole pack together: README.md, evidence_status.csv and board_report.md are the record of what the committee saw. Re-run build_board_evidence.py and check_lab17.py whenever any evidence changes.

## Troubleshooting

- **'evidence_status.csv reflects the pack as it is now' fails:** A file in folders 01-16 changed after you ran build_board_evidence.py. Re-run it, then re-check that Open gaps and Evidence index still match the folders it reports.
- **'no missing or incomplete folder is presented as evidence' fails:** A missing folder name appears outside Open gaps on a line that does not say it is a gap. Remove the citation, or write 'gap' on that line, for example in the Posture by domain table.
- **An earlier folder is MISSING and there is no time to rebuild it:** Declare it under Open gaps with its effect on assurance and a plan to close it. A declared gap passes; an invented file or an undeclared gap does not.
- **The targeted training check fails:** Name the department with the highest behaviour_risk_score in awareness_metrics.csv in the Audience and training types section, exactly as the department is spelled in the CSV.

## Challenge

Rewrite the board report as a one-page note for an external PCI auditor instead of the board: lead with methodology, the compliance map and remediation tracking, and cite the same evidence files and declared gaps.

## Reflection

Which single file in your pack would you show first to prove that Northstar's security posture is improving, not just documented, and what evidence is still missing to make that claim convincing?

---

[← Lab 16](lab-16-assess-conveytech-map-pci-dss-and-pdpa-and-scope-a-pen-test.md) · [Labs index →](README.md)
