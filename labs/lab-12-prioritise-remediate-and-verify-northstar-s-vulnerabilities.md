# Lab 12 — Prioritise, Remediate and Verify Northstar's Vulnerabilities

- **Course:** CompTIA Security+ Certification (SY0-801 V8)
- **Version:** v4.0 (30 November 2026)
- **Topic 4:** Security Operations
- **Maps to:** SY0-801 4.3: combine scanner, CSPM and penetration test findings, prioritise them by CVSS, exploitation and asset criticality, assign SLAs, verify fixes by rescanning and report internally and externally
- **Tools:** Python 3.10+, labs/resources/lab12 (vuln_tool.py, scanner, CSPM and pen test inputs, sla_policy.md)

**Duration:** 90 minutes

---

> **Lab Simulator - try it first.** [Highest CVSS First? Severity Is Not Risk](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=12) (SY0-801 objective 4.3). Answer the exam-style question, press **Simulate it** to watch the trap, then **Proceed** to the fix. It runs in your browser; nothing to install.

## Goal

A vulnerability_plan.csv covering all 21 findings with policy-correct priorities, SLAs, due dates, actions, owners and rescan evidence, and a vulnerability_summary.md for internal and external reporting, with check_lab12.py reporting RESULT: PASS.

## What You Will Do

The monthly scanner, a cloud security posture management tool and an external penetration test have each produced findings, and the CIO wants one plan. You merge 21 findings, apply Northstar's remediation standard - CVSS base score, exploit availability, known exploitation and asset criticality - and give each a priority, SLA and due date. Then you verify: simulated rescans show which fixes really worked, which failed and which alarming result was a false positive. Finally you report internally and answer a researcher who emailed about the StarRewards API.

## What You Will Build

12-vulnerability-management/ with vulnerability_plan.csv (21 prioritised findings with rescan evidence) and vulnerability_summary.md (internal report, overdue items, identification gaps, external reporting)

## Prerequisites

- Lab 11 complete, or the trainer's reference 11-hardening-assets/ copied into your pack.
- Topic 4 teaching on 4.3: identification methods, severity assessment, remediation, verification and reporting.
- A spreadsheet or text editor that saves plain UTF-8 CSV with commas as the separator.

> **Rejoin path.** If a prerequisite artifact is missing, use the Rejoin Path in [the labs index](README.md), reconstruct the named checkpoint, and verify it before continuing.

> **Data note.** Use only the synthetic Northstar files supplied in labs/resources/. Every attack, scan and log exercise runs against local, deterministic practice files only - never scan, probe or test a system you are not explicitly authorised to test.

## Steps

**1. Create the Lab 12 folder. The script writes a vulnerability_plan.csv header and a vulnerability_summary.md skeleton into 12-vulnerability-management/ and never overwrites existing files. The plan has sixteen columns, one row per finding; keep the header exactly as written, because the checker reads the columns by name and order.**

```text
python labs/resources/lab12/vuln_tool.py skeleton
```

**2. Read labs/resources/lab12/sla_policy.md carefully. Section 2 is the priority table: apply the rules in order and the first rule that matches wins. Note how CSPM findings, which have no CVSS score, use the equivalent scores in section 1, and that a finding closes only when a rescan proves it is gone. Then open asset_criticality.csv to see which assets are critical or internet-facing.**

**3. Merge the three sources. The tool joins the scanner export, the CSPM findings and the penetration test excerpt with asset criticality and prints the inputs to prioritisation for every finding. Look at the detection_method column in scanner_export.csv too: a result inferred from a banner or file name is more likely to be a false positive than a credentialed check.**

```text
python labs/resources/lab12/vuln_tool.py merge
```

**4. Review the penetration test report excerpt and the researcher email in labs/resources/lab12. For each pen test finding note the CVSS score, whether the testers actually exploited it and the recommended fix. Read the researcher email and decide whether it describes a new vulnerability or one you already have.**

**5. Fill the first twelve columns of vulnerability_plan.csv for all 21 findings: finding_id, source (scanner, cspm or pentest), host, cve_or_rule, cvss, exploit_available, known_exploited, criticality, exposure, then priority (P1-P4), sla_days (7, 14, 30 or 90) and due_date, which is first_seen plus the SLA in calendar days as YYYY-MM-DD. Work through the priority table one rule at a time for each row.**

**6. Choose remediation_action and owner for each finding. Use patch, configure, compensate, exception or false-positive, but use false-positive only after a rescan proves it. An unsupported operating system has no patch. Owners must be people named in the scenario brief, or OWNER_TO_CONFIRM; think about who owns the e-commerce site, the warehouse system and the servers.**

**7. Verify the fixes. Run a validation rescan for every P1 and P2 finding, one at a time, replacing V-001 with each ID. Each result prints a status (verified-fixed, still-open or false-positive), a detail line and a rescan reference that starts with RS-. Some fixes the infrastructure team reported as done will not have worked.**

```text
python labs/resources/lab12/vuln_tool.py rescan --id V-001
```

**8. Record verification in the plan. For P1 and P2 rows, validation_status is exactly the rescan result and validation_evidence contains the RS- reference with the date and detail. For P3 and P4 rows use pending with a note such as 'scheduled with the December scan'. Update remediation_action to false-positive where the rescan proved it, and check which P1 item is now past its due date.**

**9. Ask an approved AI chat assistant to challenge your prioritisation of the P1 and P2 rows. Paste only the synthetic rows and the priority table from sla_policy.md. If it disagrees, re-apply the policy yourself: the written standard, not the assistant, decides Northstar's priorities.**

```text
You are reviewing a fictional vulnerability plan for a training exercise. All data is synthetic.
Below are a priority policy and my prioritised findings.
1. For each row, does my priority follow the policy rules applied in order? Show the rule that matches.
2. Which finding is most likely to be exploited first in practice, and why?
3. Which row would you challenge as a possible false positive, and what evidence would settle it?
Do not invent facts that are not in the rows. Write 'not stated' where they are silent.
<paste section 2 of sla_policy.md and your P1/P2 rows here>
```

**10. Write vulnerability_summary.md. Internal report (60+ words): counts by priority, what was verified fixed, what is still open, what you need from the CIO. Overdue and exceptions (40+ words): name the overdue P1 and the exception for LEGACY01. Identification gaps (40+ words): what scanning, CSPM, IPAM and source code review each add. External reporting (60+ words): your response to the researcher, the duplicate, responsible disclosure and the planned bounty program.**

**11. Record Lab 12 in the pack index from the repository root. The row names both evidence files and states, in one sentence, what they prove. Later labs and the capstone read the index rather than guessing folder names, so keep the folder name exactly as shown.**

```text
python labs/resources/lab01/pack_index.py add --lab 12 --folder 12-vulnerability-management --files "vulnerability_plan.csv; vulnerability_summary.md" --proves "Vulnerabilities are prioritised by policy, remediated and verified by rescan, and reported internally and externally"
```

**12. Validate your work. The checker applies sla_policy.md itself and replays the rescans, so it can tell you which rows disagree without printing the answers. Fix every FAIL and re-run until it reports RESULT: PASS. When a priority differs, walk that row through the rules again in order rather than guessing.**

```text
python labs/resources/lab12/check_lab12.py labs/work/northstar-security-pack/12-vulnerability-management
```

## Test It

Run `python labs/resources/lab12/check_lab12.py labs/work/northstar-security-pack/12-vulnerability-management`. It must end with RESULT: PASS - 0 failure(s) in 30 checks. That means all 21 findings are in the plan with facts matching the inputs; every priority follows sla_policy.md, with no P1 missed or invented; SLA days and due dates are consistent; false-positive is used exactly where a rescan proved it and the unsupported OS is compensated or excepted; every P1 and P2 row records the real rescan result and its RS- reference; the summary covers P1 and P2 counts, the overdue P1, IPAM or source code review, the duplicate researcher report, responsible disclosure and a bounty program; and README.md lists Lab 12.

## Checkpoint for the Next Lab

Keep 12-vulnerability-management/ at this path. Lab 15 uses the overdue P1 and the LEGACY01 exception as risk register entries, Lab 16 reuses the penetration test excerpt when you draft rules of engagement, and the Lab 17 capstone quotes your counts by priority as evidence that vulnerability management is improving.

## Troubleshooting

- **'priority follows sla_policy.md' fails for CSPM rows:** CSPM findings have no CVSS score: use the equivalent from section 1 of the policy (critical 9.5, high 7.5, medium 5.0, low 2.0) in the cvss column, with exploit_available and known_exploited set to no.
- **'due_date is first_seen plus the SLA' fails:** Use the first_seen date of each source: the scanner, CSPM and penetration test have different dates. Count calendar days, not business days, and write the date as YYYY-MM-DD.
- **'every P1 and P2 finding cites its rescan reference' fails:** Run vuln_tool.py rescan --id for each P1 and P2 finding and paste the whole RS- reference, such as RS-V-008-..., into validation_evidence. A reference copied from another row will not match.
- **The CSV looks right in a spreadsheet but the header check fails:** Some spreadsheets save with semicolons or rename columns. Save as plain CSV (UTF-8, comma separated) and keep the header row exactly as vuln_tool.py skeleton wrote it.

## Challenge

Draft a one-page responsible disclosure policy for Northstar in your summary's appendix: scope (which domains and apps), what researchers must not do, response times, safe-harbour wording and how a future bounty program would decide rewards and handle duplicates such as the StarRewards report.

## Reflection

Two findings scored CVSS 10.0: one was the most urgent item on the list and one was not real. What does that tell you about using a base score alone to run a vulnerability programme?

---

[← Lab 11](lab-11-harden-northstar-s-servers-and-reconcile-the-asset-inventory.md) · [Lab 13 →](lab-13-write-siem-detections-and-run-northstar-s-access-review.md)
