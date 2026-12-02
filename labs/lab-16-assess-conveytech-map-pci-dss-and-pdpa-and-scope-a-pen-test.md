# Lab 16 — Assess ConveyTech, Map PCI DSS and PDPA, and Scope a Pen Test

- **Course:** CompTIA Security+ Certification (SY0-801 V8)
- **Version:** v4.0 (30 November 2026)
- **Topic 5:** Security Program Management and Oversight
- **Maps to:** SY0-801 5.3, 5.4 and 5.5: build a vendor registry, assess ConveyTech against its questionnaire, contract and service-level data, map PCI DSS and PDPA obligations to Northstar's controls and evidence, and draft penetration test rules of engagement
- **Tools:** Python 3.10+, labs/resources/lab16 (sla_monitor.py, check_lab16.py, contracts, SLA data, questionnaire, obligations, templates)

**Duration:** 90 minutes

---

> **Lab Simulator - try it first.** [Signed on the Sales Pitch: Due Diligence Before Vendor Access](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=16) (SY0-801 objective 5.3). Answer the exam-style question, press **Simulate it** to watch the trap, then **Proceed** to the fix. It runs in your browser; nothing to install.

## Goal

A 16-third-party-compliance folder holding a vendor registry, a ConveyTech vendor assessment, a 13-obligation compliance map and draft rules of engagement ready for sign-off, with check_lab16.py reporting RESULT: PASS.

## What You Will Do

The ConveyTech vendor account you investigated in Lab 14 is a third-party risk problem, not only an incident. You register all five Northstar vendors, run a service-level monitor against each contract, and assess ConveyTech from its own questionnaire answers and a contract extract with no right to audit and no SLA. You then map PCI DSS and PDPA obligations to Northstar's controls, marking each met, partial, not met or not assessed with evidence. Finally you draft the rules of engagement for a partially known environment penetration test of the vendor access path that keeps the warehouse PLCs safe.

## What You Will Build

16-third-party-compliance/ with vendor_registry.csv (5 vendors), vendor_assessment.md (ConveyTech), compliance_map.csv (13 PCI DSS and PDPA obligations) and rules_of_engagement.md

## Prerequisites

- 15-risk-management/ is complete and check_lab15.py reports RESULT: PASS.
- 14-incident-response/ is in the pack, or you have the trainer's reference copy, so the vendor review can cite it.
- You have read the third parties and people sections of labs/resources/scenario_brief.md.

> **Rejoin path.** If a prerequisite artifact is missing, use the Rejoin Path in [the labs index](README.md), reconstruct the named checkpoint, and verify it before continuing.

> **Data note.** Use only the synthetic Northstar files supplied in labs/resources/. Every attack, scan and log exercise runs against local, deterministic practice files only - never scan, probe or test a system you are not explicitly authorised to test.

## Steps

**1. From the repository root, create the Lab 16 folder. The helper makes 16-third-party-compliance/ in the pack and copies four templates into it: vendor_registry.csv, compliance_map.csv, vendor_assessment.md and rules_of_engagement.md. It never overwrites an existing file, so it is safe to run again if you are interrupted between steps.**

```text
python labs/resources/lab16/sla_monitor.py init
```

**2. Build the vendor registry. For each of the five vendors in vendor_registry.csv, use the brief and labs/resources/lab16/vendor_contracts.csv to fill business_owner (a name from the people table or OWNER_TO_CONFIRM), data_access, criticality (critical, high, medium or low), agreements exactly as the contract register lists them, right_to_audit (yes, no or unknown) and the attestation held.**

**3. Run service-level monitoring. The script compares each vendor's monthly report with the SLO in its SLA and prints MET, BREACHED or NO SLA. Copy the result into sla_status (met, breached or no-sla), then fill data_role (processor, controller or not-applicable) and a next_review date for every vendor. Note which vendor breached its objective and in which months.**

```text
python labs/resources/lab16/sla_monitor.py
```

**4. Read labs/resources/lab16/conveytech_questionnaire.md and conveytech_contract_extract.md, and re-read your Lab 14 incident report. In vendor_assessment.md write Scope and access, then Due diligence findings: one bullet per finding with the questionnaire answer it comes from. Treat every answer as an assertion and say what evidence would confirm it. Cite 14-incident-response by folder name.**

**5. Complete the assessment. Under Agreement gaps, compare the MSA and SOW with what a critical vendor needs: right to audit, an SLA, breach notification, data handling and subcontractor approval. Under Service-level monitoring, state what the contract lets Northstar measure. Then write 'Overall rating:' with Critical, High, Medium or Low, and recommend the conditions for continuing, including how vendor accounts must change.**

**6. Open compliance_map.csv. For each obligation in labs/resources/lab16/obligations.csv, describe the Northstar control that addresses it, or its absence, and set status to met, partial, not-met or not-assessed. Decide from evidence, not hope: the brief states facts about MFA, logging, vendors and the incident response plan that rule out 'met' for several obligations. Use not-assessed where the brief is silent.**

**7. Fill evidence_ref, owner and gap_action for every obligation. evidence_ref names a pack file as folder/file, a lab resource file or the brief; a row marked met must cite evidence. The owner is a named person or OWNER_TO_CONFIRM; Mei Ling Goh owns PDPA obligations. Every row that is not met needs a specific gap_action that someone could start next week.**

**8. Draft rules_of_engagement.md for a penetration test of the ConveyTech remote access path. Fill Purpose and authorisation (who signs for Northstar and for ConveyTech), Scope and targets (the vendor VPN entry point, WMS01 and the data centre paths) and Out of scope and safety limits. The conveyor PLCs are operational technology: exclude active probing of them and say what testers do if they reach one.**

**9. Complete the rules of engagement. Under Test type and approach, name the environment knowledge level, the team model (offensive, defensive or integrated) and the order of passive then active reconnaissance. Under Timing and communication, give a dated window with times, daily check-ins and an emergency stop arrangement. Finish Data handling and reporting with how test data is protected and destroyed.**

**10. Ask an approved AI assistant to review your rules of engagement for missing safeguards. Paste only your own synthetic document. Accept a suggestion only if it fits the brief and the SY0-801 objectives, and never let it widen the scope: the authorisers, not the assistant, decide what may be tested.**

```text
You are reviewing DRAFT penetration test rules of engagement for a FICTIONAL retailer.
All names and systems are synthetic. Do not add targets or widen the scope.
1. List any missing safeguard for operational technology (PLCs) or production systems.
2. Is the environment knowledge level stated, and does it fit the stated objective?
3. Is written authorisation required from every party that owns an in-scope system?
4. What is missing from timing, emergency stop or data handling?
<paste rules_of_engagement.md here>
```

**11. Record Lab 16 in the pack index. Run the command from the repository root after all four files exist. The index row tells the Lab 17 capstone that third-party and compliance evidence is available, and its --proves sentence is what the board report quotes when it cites this folder.**

```text
python labs/resources/lab01/pack_index.py add --lab 16 --folder 16-third-party-compliance --files "vendor_registry.csv; vendor_assessment.md; compliance_map.csv; rules_of_engagement.md" --proves "Northstar's vendors are registered and monitored, ConveyTech is assessed, PCI DSS and PDPA obligations are mapped to evidence, and a safe penetration test is scoped"
```

**12. Validate the lab. The checker runs 54 checks across the four files and the index and names each failure without revealing the expected value. WARN lines only mean that a cited earlier file is not in your pack. Fix each FAIL and re-run until it reports RESULT: PASS.**

```text
python labs/resources/lab16/check_lab16.py
```

## Test It

Run `python labs/resources/lab16/check_lab16.py`. It must end with RESULT: PASS - 0 failure(s) in 54 checks. That means all five vendors are registered with valid values, agreements and audit rights that match the contract register and SLA status that matches sla_monitor.py; the ConveyTech assessment has five substantial sections, covers the shared credential, MFA, audit rights, SLA and breach notification, cites Lab 14 and carries a rating consistent with its findings; every obligation is mapped with an owner, evidence for anything marked met and a gap action otherwise, and the obligations the brief shows as unmet are not marked met; the rules of engagement have six sections, protect the PLCs, name the authorisers and an emergency stop; and README.md lists Lab 16.

## Checkpoint for the Next Lab

Keep 16-third-party-compliance/ at the same path. The Lab 17 board report reads vendor_assessment.md and compliance_map.csv as evidence for Domain 5 and turns the ConveyTech conditions into a decision for the board.

## Troubleshooting

- **'agreements match the contract register' fails:** Copy the agreement types exactly as vendor_contracts.csv lists them, separated by '; ', for example MSA; SOW. Do not add agreements you think the vendor should have - those belong in the assessment's Agreement gaps.
- **An obligation fails 'status is supported by the scenario brief':** Re-read the brief's estate, security operations and third parties sections. If the brief says a control is missing, untested or only partly deployed, that obligation cannot be met yet.
- **A section is reported as too short although you wrote text:** Text inside round brackets is treated as a leftover placeholder and not counted. Delete the template's bracketed guidance and write full sentences under each heading.
- **The rating check fails:** Write the line exactly as 'Overall rating: High' (or Critical, Medium, Low) under Rating and recommendation, and make sure the rating matches the seriousness of the findings above it.

## Challenge

Write a two-row addendum to vendor_registry.csv for a vendor Northstar might add next year, such as a payment terminal maintenance firm, and list the RFI questions, due diligence evidence and agreement clauses you would require before it connects to the store network.

## Reflection

ConveyTech's contract gives Northstar no right to audit. Which of your findings could you still prove without the vendor's cooperation, and which depend entirely on what ConveyTech chooses to tell you?

---

[← Lab 15](lab-15-build-northstar-s-risk-register-and-business-impact-analysis.md) · [Lab 17 →](lab-17-run-the-awareness-programme-and-brief-the-northstar-board.md)
