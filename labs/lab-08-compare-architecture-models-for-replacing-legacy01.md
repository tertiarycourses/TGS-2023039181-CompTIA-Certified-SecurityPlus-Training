# Lab 8 — Compare Architecture Models for Replacing LEGACY01

- **Course:** CompTIA Security+ Certification (SY0-801 V8)
- **Version:** v4.0 (30 November 2026)
- **Topic 3:** Security Architecture
- **Maps to:** SY0-801 3.1: compare the security implications of on-premises, public cloud serverless microservices and hybrid multicloud options against the technical and business considerations, decide OT segmentation, and find IaC drift
- **Tools:** Python 3.10+, labs/resources/lab08 (architecture_options.md, score_options.py, iac_drift.py, check_lab08.py)

**Duration:** 90 minutes

---

> **Lab Simulator - try it first.** [Cheapest Wins and the Template Looks Clean: Trade-offs and Drift](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=8) (SY0-801 objective 3.1). Answer the exam-style question, press **Simulate it** to watch the trap, then **Proceed** to the fix. It runs in your browser; nothing to install.

## Goal

A validated architecture_comparison.md with a 15-consideration weighted comparison, a recommendation that follows the evidence, the responsibility split, an OT segmentation decision and every IaC drift finding explained, with check_lab08.py reporting RESULT: PASS.

## What You Will Do

LEGACY01 still runs the store-pricing application on unsupported Windows Server 2012 R2 with no EDR, and the CIO wants a replacement decision backed by evidence, not vendor preference. You compare three options - an on-premises rebuild, serverless microservices in the public cloud tenancy and a hybrid multicloud container platform - against all fifteen SY0-801 technical and business considerations, recommend one, split the responsibilities, decide how to segment ConveyTech's warehouse PLCs, and run a drift check that shows what hand-made console changes have done to the cloud tenancy.

## What You Will Build

08-architecture-models/ containing architecture_comparison.md: workload, models, a weighted comparison of 15 considerations, recommendation, responsibility, OT decision and IaC drift findings

## Prerequisites

- Labs 1-7 complete, or the trainer's reference folders 01-controls to 07-ai-threats copied into the pack.
- You have read labs/resources/scenario_brief.md, especially the data centre, cloud and data sections.
- Topic 3 teaching on 3.1: cloud deployment models, serverless, microservices, IaC, OT, segmentation and the considerations.

> **Rejoin path.** If a prerequisite artifact is missing, use the Rejoin Path in [the labs index](README.md), reconstruct the named checkpoint, and verify it before continuing.

> **Data note.** Use only the synthetic Northstar files supplied in labs/resources/. Every attack, scan and log exercise runs against local, deterministic practice files only - never scan, probe or test a system you are not explicitly authorised to test.

## Steps

**1. From the repository root, create the Lab 8 folder and your working copy of architecture_comparison.md. The pack index should already list Labs 1 to 7; if folders are missing, copy the trainer's reference folders in rather than inventing their content. The script copies the template, which holds every heading and the 15-row comparison table, and never overwrites an existing file. Guidance sits in HTML comments that the checker ignores.**

```text
python labs/resources/lab08/check_lab08.py --init
```

**2. Read labs/resources/lab08/architecture_options.md next to the brief's data centre, cloud and data sections. Under '## Workload and constraints' describe what LEGACY01 does, the data it handles and its classification, peak-season demand, the 48-hour maximum tolerable downtime and why staying on Windows Server 2012 R2 is not an option. Name the source of each fact: the brief or the options file.**

**3. Under '## Architecture models' write one short paragraph per option. Name each model precisely - on-premises, public cloud, private cloud, hybrid, multicloud, serverless, microservices, IaC - and give its main security implication, such as who patches the platform or how many identity systems Northstar would have to run. Add one line explaining why the community cloud was rejected.**

**4. Set the weight column for all 15 considerations before you score anything, using whole numbers 1-5 and at least three different values. Weights express what matters to Northstar: think about the untested backups, the rack's power budget, PDPA obligations in two countries and the 3x peak season. Writing the weights first stops the scores being bent towards a favourite option.**

**5. Score each option from 1 to 5 for every consideration. A higher score is always better for Northstar, so for Cost 5 means cheapest and for Risk 5 means lowest risk. In the rationale column cite the fact you relied on, for example the 0.9 kVA that takes the rack to its 6.0 kVA limit. Keep each row on one line and do not change the header row.**

**6. Compute the weighted totals. The script multiplies each weight by each score, prints every row and the total for each option, and lists any row it skipped because a weight or score is not a whole number from 1 to 5. Fix skipped rows before moving on: the checker uses exactly the same arithmetic.**

```text
python labs/resources/lab08/score_options.py labs/work/northstar-security-pack/08-architecture-models/architecture_comparison.md
```

**7. Complete '## Recommendation'. Keep the line 'Recommended option: Option X', quote the totals, explain the deciding considerations and name the residual risk you accept. If you choose an option that is not the highest total, add a line starting 'Deviation:' that explains why. Then, under '## Responsibility', split what the provider secures from what Northstar still owns for the option you chose.**

**8. Under '## OT and segmentation' compare an air gap, physical segmentation and logical segmentation for the warehouse conveyor PLCs that ConveyTech maintains through its vendor VPN account. Remember that the PLCs exchange data with WMS01 and that the vendor needs remote support. Finish with one line that starts 'Decision:'. Lab 9 turns that decision into zone firewall rules.**

**9. Run the IaC drift check. It compares the version-controlled templates for part of the cloud tenancy with a console export and prints every drift finding with an ID. Under '## IaC drift findings' write one bullet per ID: what was changed by hand, why it matters - attack surface, logging, immutability or data sovereignty - and the fix: redeploy the template, or update it through change management.**

```text
python labs/resources/lab08/iac_drift.py
```

**10. Ask an approved AI chat assistant to challenge your weighting. Paste only your weighted comparison table - it is synthetic. Change a weight or score only if you can point to a fact in the brief or the options file that supports the change; the assistant can be confidently wrong, and the evidence decides.**

```text
You are reviewing a fictional architecture decision for a training exercise. All data is synthetic.
Below is a weighted comparison of three options for replacing an unsupported pricing server.
1. Which two weights look least justified for a retailer with untested backups and a 3x peak season?
2. Which score looks most optimistic, and what evidence would confirm or correct it?
3. What residual risk does the highest-scoring option leave?
Do not invent facts that are not in the table. Write 'not stated' where it is silent.
<paste your weighted comparison table here>
```

**11. Record Lab 8 in the pack index so that later labs and the capstone can find this evidence. Run the command from the repository root; the folder name is relative to the pack. The script adds or replaces the Lab 8 row in README.md and refuses to run if the folder does not exist, which catches a misspelt folder name early.**

```text
python labs/resources/lab01/pack_index.py add --lab 8 --folder 08-architecture-models --files "architecture_comparison.md" --proves "The LEGACY01 replacement and OT segmentation were chosen by weighted SY0-801 considerations, and IaC drift is explained"
```

**12. Validate the folder. The checker runs 48 checks, recomputes your weighted totals and names each failure without revealing the expected content. Fix every FAIL, re-run score_options.py if you changed the table, and repeat until it reports RESULT: PASS. Guidance inside HTML comments is ignored, so the words must be your own.**

```text
python labs/resources/lab08/check_lab08.py labs/work/northstar-security-pack/08-architecture-models
```

## Test It

Run `python labs/resources/lab08/check_lab08.py labs/work/northstar-security-pack/08-architecture-models`. It must end with RESULT: PASS - 0 failure(s) in 48 checks. That means all seven sections are present with no TODO left; the architecture models section uses every 3.1 model term; the weighted comparison lists all 15 considerations with the right type, whole-number weights and scores and a rationale per row; the recommendation follows the highest weighted total or records a Deviation; the responsibility and OT sections are complete with a Decision line; and all five IaC drift findings are explained with a fix.

## Checkpoint for the Next Lab

Keep 08-architecture-models/architecture_comparison.md at the same path. Lab 9 builds the zones and firewall rules for your OT decision, Lab 10 relies on drift DR-01 (the backup bucket's object lock) in its backup strategy, and the capstone reads your recommendation and residual risk.

## Troubleshooting

- **score_options.py skips rows or reports a missing header:** Every weight and score must be a whole number 1-5 with no decimals or text. Copy the header row back from labs/resources/lab08/architecture_comparison_template.md if it was changed.
- **'all 15 SY0-801 considerations listed exactly once' fails:** Consideration names are matched exactly, including 'Proprietary vs open source'. Do not rename, merge or duplicate rows; keep one row per consideration.
- **The recommendation check fails although your choice is sensible:** Either the line 'Recommended option: Option X' is missing, or you chose a lower total without a 'Deviation:' line of 15+ words. Re-run score_options.py and compare.
- **A drift ID check fails:** Each DR- ID needs its own bullet line that starts with '- ', says why it matters and names a fix such as redeploy, remove, delete or re-enable.

## Challenge

Add a fourth option, Option D, that moves the pricing service to a private cloud in the co-located rack, score it against the same weights, and explain in two sentences whether it changes your recommendation.

## Reflection

Which consideration did you weight highest, and would the CFO, the DPO and the IT Infrastructure Manager have chosen the same one?

---

[← Lab 7](lab-07-review-starhelp-for-ai-threats-with-a-local-deterministic-mock.md) · [Lab 9 →](lab-09-simulate-zone-firewall-rules-and-design-segmentation.md)
