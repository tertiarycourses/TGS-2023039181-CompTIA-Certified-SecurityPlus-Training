# CompTIA Security+ Certification (SY0-801 V8) — Hands-On Labs

17 labs across 5 topics · 5 days · 37.5 instructional hours · 40 clock hours including tea breaks · 18 hours 10 minutes hands-on labs

Work through the labs in order — each one builds on the artifacts you produced in the labs before it.

Every lab has a browser simulation on the **[Lab Simulator](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/)**: answer an exam-style question, watch the trap, then run the fix. Do it before the full lab.


## Rejoin Path

If you join after Lab 1 or resume after a gap, do not skip the connected inputs. Reconstruct and verify the smallest baseline below before starting the target lab. The supplied starter files reduce setup time but do not replace the required checks.

| Rejoin point | Minimum verified baseline |
|---|---|
| Before Lab 4 | Your pack needs 01-controls/, 02-change-management/ and 03-cryptography/. If you missed Labs 1-3, ask the trainer for the reference copies and place them in labs/work/northstar-security-pack/. |
| Before Lab 8 | The architecture labs use the threat profile and attack-surface work in 04-threat-landscape/ to 07-ai-threats/. Rejoin with the trainer's reference copies of those folders. |
| Before Lab 11 | Security operations labs build on the network zones, data classification and recovery targets in 08-architecture-models/ to 10-data-protection-resilience/. Copy the reference folders if yours are incomplete. |
| Before Lab 15 | Governance and risk work reads the vulnerability, monitoring, identity and incident evidence in 11-hardening-assets/ to 14-incident-response/. Confirm those folders exist before you start. |
| Before Lab 17 | The capstone integrates folders 01-16. List any missing folder in your board report as an open gap rather than inventing its content. |

## Topic 1 — General Security Concepts

| # | Lab | Simulator | Tools | You Build |
|---|-----|-----------|-------|-----------|
| 1 | [Catalogue Northstar's Security Controls by Category and Type](lab-01-catalogue-northstar-s-security-controls-by-category-and-type.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=1) | Python 3.10+, labs/resources/lab01 (pack_index.py, check_lab01.py, CSV template), scenario_brief.md, a text editor | northstar-security-pack/ with README.md (the evidence index) and 01-controls/ containing control_catalogue.csv and control_notes.md |
| 2 | [Write a CAB-Ready Change Request to Segment Guest Wi-Fi](lab-02-write-a-cab-ready-change-request-to-segment-guest-wi-fi.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=2) | Python 3.10+, labs/resources/lab02 (cr_tool.py, check_lab02.py, CSV inputs, SOP, template), a text editor | 02-change-management/change_request.md in the evidence pack, with the Lab 2 row added to the pack README.md index |
| 3 | [Prove Integrity and Trust in the Nightly Price-File Transfer](lab-03-prove-integrity-and-trust-in-the-nightly-price-file-transfer.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=3) | Python 3.10+ standard library (hashlib, hmac, secrets), labs/resources/lab03 (crypto_tool.py, check_lab03.py, synthetic files) | 03-cryptography/crypto_evidence.md in the evidence pack, with the Lab 3 row added to the pack README.md index |

## Topic 2 — Threats, Vulnerabilities, and Attacks

| # | Lab | Simulator | Tools | You Build |
|---|-----|-----------|-------|-----------|
| 4 | [Build Northstar's Threat Profile from Intelligence and Advisories](lab-04-build-northstar-s-threat-profile-from-intelligence-and-advisories.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=4) | Python 3.10+, text editor, threat_kit.py, cvss_calc.py, threat_intel_notes.md, advisories.json, estate_software.csv, check_lab04.py | 04-threat-landscape/threat_profile.md: sources, life cycle, actors, vectors, CVSS-scored advisories, likelihood x impact ranking, top three threats |
| 5 | [Map Northstar's Attack Surface and Vulnerability Types](lab-05-map-northstar-s-attack-surface-and-vulnerability-types.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=5) | Python 3.10+, text editor or spreadsheet saved as CSV, surface_scan.py, discovery_export.json, check_lab05.py | 05-attack-surface/ containing attack_surface_register.csv (23 classified, scored and owned observations) and surface_summary.md |
| 6 | [Analyse Indicators of the Phishing Incident and Credential Attacks](lab-06-analyse-indicators-of-the-phishing-incident-and-credential-attacks.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=6) | Python 3.10+, text editor, log_query.py, findings_kit.py, five synthetic logs in labs/resources/lab06, check_lab06.py | 06-malicious-indicators/indicator_findings.md: summary, timeline, IoC table, VPN and web analysis, attack classification, detections and limitations |
| 7 | [Review StarHelp for AI Threats with a Local Deterministic Mock](lab-07-review-starhelp-for-ai-threats-with-a-local-deterministic-mock.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=7) | Python 3.10+, text editor, starhelp_mock.py, starhelp_config.json, approved AI assistant (synthetic data only), check_lab07.py | 07-ai-threats/ai_threat_review.md: scope, findings for 11 probes with evidence references, analysis sections, recommendations and limitations |

## Topic 3 — Security Architecture

| # | Lab | Simulator | Tools | You Build |
|---|-----|-----------|-------|-----------|
| 8 | [Compare Architecture Models for Replacing LEGACY01](lab-08-compare-architecture-models-for-replacing-legacy01.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=8) | Python 3.10+, labs/resources/lab08 (architecture_options.md, score_options.py, iac_drift.py, check_lab08.py) | 08-architecture-models/ containing architecture_comparison.md: workload, models, a weighted comparison of 15 considerations, recommendation, responsibility, OT decision and IaC drift findings |
| 9 | [Simulate Zone Firewall Rules and Design Segmentation](lab-09-simulate-zone-firewall-rules-and-design-segmentation.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=9) | Python 3.10+, labs/resources/lab09 (zones.csv, flow_requirements.csv, segmentation_policy.md, fw_sim.py, check_lab09.py) | 09-network-security/ containing firewall_rules.csv (zone rule set ending in a logged default deny) and segmentation_design.md (zones, placement, Zero Trust, vendor access, failure modes, identity) |
| 10 | [Classify Data and Plan Resilient, Tested Recovery](lab-10-classify-data-and-plan-resilient-tested-recovery.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=10) | Python 3.10+, labs/resources/lab10 (data_inventory.csv, business_impact.csv, backup_report.py, check_lab10.py) | 10-data-protection-resilience/ containing data_classification.csv (9 classified data sets) and recovery_plan.md (targets, backup strategy, gap findings, restore tests, sites, metrics) |

## Topic 4 — Security Operations

| # | Lab | Simulator | Tools | You Build |
|---|-----|-----------|-------|-----------|
| 11 | [Harden Northstar's Servers and Reconcile the Asset Inventory](lab-11-harden-northstar-s-servers-and-reconcile-the-asset-inventory.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=11) | Python 3.10+, labs/resources/lab11 (compare_baseline.py, baseline, server snapshots, three asset sources) | 11-hardening-assets/ with hardening_report.md (deviation register, LEGACY01 compensating controls, reconciliation notes) and asset_inventory.csv (15 reconciled assets) |
| 12 | [Prioritise, Remediate and Verify Northstar's Vulnerabilities](lab-12-prioritise-remediate-and-verify-northstar-s-vulnerabilities.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=12) | Python 3.10+, labs/resources/lab12 (vuln_tool.py, scanner, CSPM and pen test inputs, sla_policy.md) | 12-vulnerability-management/ with vulnerability_plan.csv (21 prioritised findings with rescan evidence) and vulnerability_summary.md (internal report, overdue items, identification gaps, external reporting) |
| 13 | [Write SIEM Detections and Run Northstar's Access Review](lab-13-write-siem-detections-and-run-northstar-s-access-review.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=13) | Python 3.10+, labs/resources/lab13 (detect.py, siem_events.jsonl, accounts, HR roster, role matrix) | 13-monitoring-iam/ with detections.md (4+ tuned rules, tuning notes, monitoring coverage) and access_review.csv (16 accounts with finding, decision and justification) |
| 14 | [Investigate the ConveyTech Vendor Account Incident](lab-14-investigate-the-conveytech-vendor-account-incident.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=14) | Python 3.10+, labs/resources/lab14 (triage_playbook.py, hash_evidence.py, artifacts/, threat_intel.csv) | 14-incident-response/ with incident_timeline.csv (12+ events, SGT, evidence references) and incident_report.md (eight IR phase sections, evidence register with SHA-256 hashes, playbook run) |

## Topic 5 — Security Program Management and Oversight

| # | Lab | Simulator | Tools | You Build |
|---|-----|-----------|-------|-----------|
| 15 | [Build Northstar's Risk Register and Business Impact Analysis](lab-15-build-northstar-s-risk-register-and-business-impact-analysis.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=15) | Python 3.10+, labs/resources/lab15 (risk_calc.py, check_lab15.py, templates, loss and BIA inputs, risk_appetite.md) | 15-risk-management/ with grc_artifacts.csv (12 classified documents and the gaps), risk_register.csv (8 scored, owned and treated risks, 3 priced) and bia.md (critical processes, MTD, RTO and RPO) |
| 16 | [Assess ConveyTech, Map PCI DSS and PDPA, and Scope a Pen Test](lab-16-assess-conveytech-map-pci-dss-and-pdpa-and-scope-a-pen-test.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=16) | Python 3.10+, labs/resources/lab16 (sla_monitor.py, check_lab16.py, contracts, SLA data, questionnaire, obligations, templates) | 16-third-party-compliance/ with vendor_registry.csv (5 vendors), vendor_assessment.md (ConveyTech), compliance_map.csv (13 PCI DSS and PDPA obligations) and rules_of_engagement.md |
| 17 | [Run the Awareness Programme and Brief the Northstar Board](lab-17-run-the-awareness-programme-and-brief-the-northstar-board.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=17) | Python 3.10+, labs/resources/lab17 (awareness_metrics.py, build_board_evidence.py, check_lab17.py, outline, data) | 17-awareness-capstone/ with awareness_programme.md, awareness_metrics.csv, evidence_status.csv/.md, board_report.md (seven sections) and board_qa_log.md |

---

> Use only the synthetic Northstar files supplied in labs/resources/. Every attack, scan and log exercise runs against local, deterministic practice files only - never scan, probe or test a system you are not explicitly authorised to test.


_Tertiary Infotech Academy Pte Ltd · TGS-2023039181 · v4.0 (30 November 2026)_
