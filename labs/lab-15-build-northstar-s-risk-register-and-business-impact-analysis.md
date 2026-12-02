# Lab 15 — Build Northstar's Risk Register and Business Impact Analysis

- **Course:** CompTIA Security+ Certification (SY0-801 V8)
- **Version:** v4.0 (30 November 2026)
- **Topic 5:** Security Program Management and Oversight
- **Maps to:** SY0-801 5.1 and 5.2: classify Northstar's governance documents by GRC artifact type, then identify, score, analyse and treat its key risks in a register with SLE, ARO and ALE, and write a business impact analysis with MTD, RTO and RPO
- **Tools:** Python 3.10+, labs/resources/lab15 (risk_calc.py, check_lab15.py, templates, loss and BIA inputs, risk_appetite.md)

**Duration:** 45 minutes

---

> **Lab Simulator - try it first.** [High, Medium, Low Funds the Wrong Control: Price the Risk](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=15) (SY0-801 objective 5.2). Answer the exam-style question, press **Simulate it** to watch the trap, then **Proceed** to the fix. It runs in your browser; nothing to install.

## Goal

A 15-risk-management folder holding a classified document library with gaps, eight scored and treated risks (three priced with SLE and ALE) and a BIA for the critical processes, with check_lab15.py reporting RESULT: PASS.

## What You Will Do

The board wants to see Northstar's security posture improving, and that starts with knowing which risks matter most and what they would cost. You first classify Northstar's document library as policies, standards, procedures, guidelines and plans, and record the artifacts that are missing. You then score eight risks drawn from the scenario and earlier labs against the approved risk appetite, decide a treatment for each, price three of them with SLE, ARO and ALE, and write a business impact analysis that shows whether recovery targets can really be met.

## What You Will Build

15-risk-management/ with grc_artifacts.csv (12 classified documents and the gaps), risk_register.csv (8 scored, owned and treated risks, 3 priced) and bia.md (critical processes, MTD, RTO and RPO)

## Prerequisites

- The pack exists: python labs/resources/lab01/pack_index.py show lists your earlier labs.
- Folders 10-data-protection-resilience to 14-incident-response are in the pack, or you have the trainer's reference copies.
- You have read the people, estate and third-party sections of labs/resources/scenario_brief.md.

> **Rejoin path.** If a prerequisite artifact is missing, use the Rejoin Path in [the labs index](README.md), reconstruct the named checkpoint, and verify it before continuing.

> **Data note.** Use only the synthetic Northstar files supplied in labs/resources/. Every attack, scan and log exercise runs against local, deterministic practice files only - never scan, probe or test a system you are not explicitly authorised to test.

## Steps

**1. From the repository root, create the Lab 15 folder. The helper makes 15-risk-management/ in the pack and copies three templates into it: grc_artifacts.csv, risk_register.csv and bia.md. It never overwrites a file that already exists, so it is safe to run again if you are interrupted.**

```text
python labs/resources/lab15/risk_calc.py init
```

**2. Open labs/resources/lab15/document_library.csv and classify each of the twelve documents in grc_artifacts.csv. Set artifact_type to policy, standard, procedure, guideline or plan, and write a subtype using the SY0-801 term, such as benchmark, baseline, SOP, runbook, advisory, reference architecture, BCP or DRP. Decide from what the description says the document does, not from its title: a downloaded benchmark is advice, while the baseline derived from it is mandatory.**

**3. Add a gap_note to every document with a weakness the description reveals, such as a plan never exercised, a policy that ignores AI tools, or a missing owner. Then add at least two rows with doc_id GAP-01, GAP-02 and so on for artifacts Northstar needs but does not have, each with an artifact_type, a title and a one-sentence gap_note that cites the brief, for example the unapproved use of public AI chatbots.**

**4. Read labs/resources/lab15/risk_appetite.md, then fill category, owner, likelihood and impact for RISK-01 to RISK-08 in risk_register.csv. Use only the owner names in the brief's people table, or OWNER_TO_CONFIRM. Apply the scale rule: an event that has already happened at Northstar in the last twelve months cannot be rated below Possible. Score honestly against the impact table rather than guessing what looks reasonable.**

**5. For each risk, fill current_mitigations with controls the brief or an earlier lab shows are in place today, then choose a treatment: mitigate, transfer, avoid or accept. Use at least three different options. Record the residual likelihood and impact you expect once the treatment is complete. Acceptance must follow the appetite statement: only a Low risk may be accepted, and its residual score stays equal to its inherent score.**

**6. Price the three risks listed in labs/resources/lab15/loss_estimates.csv. Copy the asset value, then calculate the exposure factor as expected loss per event divided by asset value, and the ARO as events observed divided by years observed. Write n/a in all five quantitative columns of every other risk: some risks, such as reputational harm from StarHelp, are better ranked qualitatively than priced with weak numbers.**

**7. Let the helper fill the calculated columns: inherent and residual scores, SLE (asset value x EF) and ALE (SLE x ARO). It also prints a residual heat map, the total ALE of the priced risks and flags for rows that break the appetite rules. Fix every FLAG it prints, then run it again until it reports zero flags.**

```text
python labs/resources/lab15/risk_calc.py labs/work/northstar-security-pack/15-risk-management/risk_register.csv --write
```

**8. Fill review_date (YYYY-MM-DD) and evidence_source for every risk. Cite the brief section, and for at least three risks cite the earlier pack file that supports the risk as folder/file, for example 14-incident-response/incident_report.md for the ConveyTech account. If that folder is missing from your pack, keep the citation but note the gap: never invent evidence.**

**9. Write bia.md from labs/resources/lab15/bia_inputs.csv. In the Critical processes table give at least four processes, including e-commerce, store payments and warehouse fulfilment, each with impact per hour in S$, MTD, RTO and RPO in hours, where RTO is never longer than MTD. Under Recovery gaps, state whether the targets can be met today given the untested restores, and link each gap to a risk_id in the register.**

**10. Record Lab 15 in the pack index so the capstone in Lab 17 can find it. Run the command from the repository root after the folder and its three files exist. The --folder value is relative to the pack, and the --proves sentence is what the board report will quote when it cites this folder as evidence.**

```text
python labs/resources/lab01/pack_index.py add --lab 15 --folder 15-risk-management --files "grc_artifacts.csv; risk_register.csv; bia.md" --proves "Northstar's GRC artifacts are classified, key risks are scored, owned, treated and priced, and critical processes have recovery targets"
```

**11. Validate the lab. The checker runs 50 checks across the three files and the index, and names each failure without revealing the expected value. WARN lines only tell you that a cited earlier file is not in your pack. Fix each FAIL and re-run until it reports RESULT: PASS.**

```text
python labs/resources/lab15/check_lab15.py
```

## Test It

Run `python labs/resources/lab15/check_lab15.py`. It must end with RESULT: PASS - 0 failure(s) in 50 checks. That means every document is classified with the right artifact type and SY0-801 subtype and at least two missing artifacts are recorded; all eight risks have a category, a real owner, scores that multiply correctly, a residual score no higher than the inherent score, treatments that respect the appetite statement and dated reviews; the three priced risks derive EF and ARO correctly and SLE and ALE add up; bia.md has all five sections, at least four processes with RTO no longer than MTD, and links its recovery gaps to the register; and README.md lists Lab 15.

## Checkpoint for the Next Lab

Keep 15-risk-management/ at the same path. Lab 16 cites the register in its compliance map, and the Lab 17 board report takes its top risks from risk_register.csv by risk_id, so do not renumber the risks.

## Troubleshooting

- **risk_calc.py prints a FLAG for an accepted risk:** Only a risk with an inherent score of 8 or less may be accepted, and its residual score must equal the inherent score. Choose another treatment, or re-check the likelihood and impact against the tables in risk_appetite.md.
- **A priced risk fails although SLE and ALE look right:** The checker compares EF and ARO with values derived from loss_estimates.csv. EF is expected loss per event divided by asset value, and ARO is events observed divided by years observed. Use plain numbers without S$ or commas.
- **A DOC row fails the artifact type check:** Re-read the description, not the title. Advice published by someone else is a guideline; a mandatory, measurable rule is a standard; step-by-step instructions are a procedure; a document for one kind of event is a plan.
- **The BIA table is not recognised:** Keep the header row and the |---| separator from bia_template.md, put one process per row, and write numbers only in the impact, MTD, RTO and RPO cells (for example 8, not '8 hours').

## Challenge

Price RISK-02 as well: estimate an asset value and loss per event for a warehouse stoppage from bia_inputs.csv, justify an ARO from the incident in Lab 14, and compare the resulting ALE with the yearly cost of named accounts and MFA for the vendor.

## Reflection

Which risk would you rank differently if you used only the quantitative ALE figures, and what does that tell you about relying on one method of analysis?

---

[← Lab 14](lab-14-investigate-the-conveytech-vendor-account-incident.md) · [Lab 16 →](lab-16-assess-conveytech-map-pci-dss-and-pdpa-and-scope-a-pen-test.md)
