# Lab 10 — Classify Data and Plan Resilient, Tested Recovery

- **Course:** CompTIA Security+ Certification (SY0-801 V8)
- **Version:** v4.0 (30 November 2026)
- **Topic 3:** Security Architecture
- **Maps to:** SY0-801 3.3 and 3.4: classify Northstar's data by type, state, sensitivity, roles and compliance, choose protection methods, then set RTO and RPO targets, a 3-2-1 immutable backup strategy and a restore test plan
- **Tools:** Python 3.10+, labs/resources/lab10 (data_inventory.csv, business_impact.csv, backup_report.py, check_lab10.py)

**Duration:** 45 minutes

---

> **Lab Simulator - try it first.** [The Backups Said Success: Ransomware Against Untested Backups](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=10) (SY0-801 objective 3.4). Answer the exam-style question, press **Simulate it** to watch the trap, then **Proceed** to the fix. It runs in your browser; nothing to install.

## Goal

A validated data_classification.csv for nine data sets and a recovery_plan.md with RTO/RPO targets, backup strategy, every backup gap addressed, a measurable restore test plan, site and redundancy choices and recovery metrics, with check_lab10.py reporting RESULT: PASS.

## What You Will Do

Northstar backs up nightly to BKP01 and a cloud bucket, but nobody has restored anything for 14 months. Before you can say what to recover first, you need to know what the data is worth. You classify nine data sets - from payment tokens to CCTV and StarHelp chats - by type, state, label, owner, compliance and protection method. Then you set RTO and RPO targets from a business impact table, analyse a synthetic backup job report for gaps, and write a recovery plan with a 3-2-1 immutable strategy, a measurable restore test plan, site choices and metrics.

## What You Will Build

10-data-protection-resilience/ containing data_classification.csv (9 classified data sets) and recovery_plan.md (targets, backup strategy, gap findings, restore tests, sites, metrics)

## Prerequisites

- Lab 8 complete, or the reference 08-architecture-models/ copied into the pack (drift DR-01 is used here).
- Topic 3 teaching on 3.3 data types, states, classifications, methods and roles, and 3.4 resilience and recovery.
- A text editor or spreadsheet that saves plain UTF-8 CSV with commas as the separator.

> **Rejoin path.** If a prerequisite artifact is missing, use the Rejoin Path in [the labs index](README.md), reconstruct the named checkpoint, and verify it before continuing.

> **Data note.** Use only the synthetic Northstar files supplied in labs/resources/. Every attack, scan and log exercise runs against local, deterministic practice files only - never scan, probe or test a system you are not explicitly authorised to test.

## Steps

**1. From the repository root, create the Lab 10 folder. The script copies two working files: data_classification.csv, with the nine data set IDs and names already filled in, and recovery_plan.md, with every heading and both table header rows. It never overwrites an existing file, so it is safe to re-run.**

```text
python labs/resources/lab10/check_lab10.py --init
```

**2. Read labs/resources/lab10/data_inventory.csv and classification_scheme.md. For each data set fill data_type (structured or unstructured), classification (Public, Sensitive, Confidential or Restricted) and critical (yes or no). Classify by the most sensitive data a set contains, remember that copies inherit their source's label, and note that critical is about availability, not secrecy.**

**3. Fill states (at-rest, in-transit, in-use) and protection_methods from the eight SY0-801 methods, separated by '; '. Choose by asking what must still work: tokenize what must be usable without exposure, encrypt what must be read back, mask what people only need to recognise, filter what must not leave, and deidentify copies used for testing or analytics.**

**4. Fill owner (the accountable role title from the brief, or OWNER_TO_CONFIRM), custodian (who operates the controls, which must differ from the owner), compliance (standards, personal-information, health, financial, child-minor, intellectual-property, legal or none), retention with a period, and a disposal method. CCTV retention comes straight from the brief.**

**5. Read business_impact.csv and complete the recovery targets table. For each service set a tier, an RTO shorter than its maximum tolerable downtime and an RPO no longer than its maximum tolerable data loss, then justify the numbers. Services that tolerate four hours or less of downtime are tier 1. Numbers only in the two hour columns.**

**6. Analyse the synthetic backup job report. The script compares every job with the targets in business_impact.csv and prints the backup gaps with IDs: untested restores, missing immutability, too few copies, intervals longer than the RPO, failing jobs, systems with no job and short retention. Read which systems each gap affects.**

```text
python labs/resources/lab10/backup_report.py
```

**7. Write '## Backup strategy' in 60+ words: scope (every system, including any with no job today), frequency that meets each RPO, retention, the 3-2-1 rule, an offsite copy and immutability - Lab 8's drift DR-01 showed object lock was switched off. Then, under '## Gap findings', write one bullet per gap ID with the action and an owner from the brief.**

**8. Complete the restore test plan with at least five tests. Include restoration tests for ERPDB01 and db-starrewards, plus at least one failover test, one simulation and one parallel-processing test. Every success criterion must be measurable, such as 'restored in under 2 hours with 0 integrity errors', and every test needs an owner.**

**9. Write '## Site and redundancy' (60+ words): which site type - hot, warm or cold - fits which services, power protection with UPS, generator and redundant power supplies, and load balancing or autoscaling for peak season. Then '## Metrics and capacity' (40+ words): how you will measure MTTR and MTBF, and the people, technology and infrastructure capacity a recovery needs.**

**10. Ask an approved AI chat assistant to challenge your recovery targets. Paste only the recovery targets table and the backup report output - both are synthetic. Accept a change only if it still satisfies business_impact.csv; the assistant does not know Northstar's business and can be confidently wrong.**

```text
You are reviewing a fictional recovery plan for a training exercise. All data is synthetic.
Below are RTO/RPO targets per service and a backup gap report.
1. Which target is least achievable with the backups described, and why?
2. Which gap would hurt most in a ransomware attack that reaches the backup server?
3. Which restore test should run first, and what would prove it passed?
Do not invent facts that are not in the text. Write 'not stated' where it is silent.
<paste your recovery targets table and the backup_report.py output here>
```

**11. Record Lab 10 in the pack index so that later labs and the capstone can find your classification and recovery evidence. Run the command from the repository root; the folder name is relative to the pack. The script adds or replaces the Lab 10 row in README.md and refuses to run if the folder does not exist.**

```text
python labs/resources/lab01/pack_index.py add --lab 10 --folder 10-data-protection-resilience --files "data_classification.csv; recovery_plan.md" --proves "Northstar's data is classified with owners and protection methods, and recovery targets, backups and restore tests are planned against business impact"
```

**12. Validate the folder. The checker runs 67 checks across the classification register and the recovery plan and names each failure without revealing the expected value. Fix every FAIL by re-reading the inventory, the scheme or the business impact table, then re-run until it reports RESULT: PASS.**

```text
python labs/resources/lab10/check_lab10.py labs/work/northstar-security-pack/10-data-protection-resilience
```

## Test It

Run `python labs/resources/lab10/check_lab10.py labs/work/northstar-security-pack/10-data-protection-resilience`. It must end with RESULT: PASS - 0 failure(s) in 67 checks. That means the register has all nine data sets with no blank or TODO cells, every value is in its vocabulary, owner and custodian differ, and the facts the inventory states are classified consistently; and the recovery plan's RTOs and RPOs respect business_impact.csv, the backup strategy covers scope, retention, 3-2-1, offsite and immutability, every gap from backup_report.py has an action and owner, and the restore test plan, site and metrics sections are complete and measurable.

## Checkpoint for the Next Lab

Keep 10-data-protection-resilience/ at the same path. The security operations labs use your classification labels to prioritise assets, the risk management lab can reuse your recovery targets in its business impact analysis, and the capstone reports restore-test progress to the board.

## Troubleshooting

- **A vocabulary check fails on a cell that looks right:** Values are case-sensitive (Restricted, not restricted; at-rest, not at rest) and list items are separated by '; '. The message names the data set ID.
- **A fact check such as DS-03 fails:** Re-read that row of data_inventory.csv and the scheme: a set takes the label of its most sensitive data, and every compliance type the description implies must be listed.
- **The RTO or RPO check fails:** Each RTO must be greater than zero and strictly shorter than max_tolerable_downtime_h; each RPO must not exceed max_tolerable_data_loss_h. Use plain numbers such as 0.25, not '15 min'.
- **The gap or test plan checks fail:** Each BG- ID needs its own bullet line naming an owner from the brief. Test rows need the exact test_type values and a number in success_criteria.

## Challenge

Pick one tier 1 service and calculate what a four-hour outage at peak season would cost using impact_per_hour_sgd and the 3x peak, then use that figure to justify the cost of a hot standby in two sentences.

## Reflection

Northstar believed its backups worked because the jobs reported success. What evidence would convince you, and how often would you want to see it?

---

[← Lab 9](lab-09-simulate-zone-firewall-rules-and-design-segmentation.md) · [Lab 11 →](lab-11-harden-northstar-s-servers-and-reconcile-the-asset-inventory.md)
