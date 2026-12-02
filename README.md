# CompTIA Security+ (SY0-801 V8) — WSQ CompTIA Certified Security+ Training

A five-day, instructor-led WSQ course by Tertiary Infotech Academy Pte Ltd, built from CompTIA's official
**SY0-801 V8 exam objectives (document version 2.0)**. Five topics follow the five exam domains and their
27 objectives in order; seventeen connected labs build one security evidence pack for the fictional
**Northstar Retail Group**.

| Course detail | Information |
|---|---|
| Course code | `TGS-2023039181` |
| Programme | WSQ (SkillsFuture-funded) |
| Exam | CompTIA Security+ SY0-801 (V8) |
| Duration | 5 days (9:30am–6:30pm), including the WSQ assessment on Day 5 |
| Registration | [View course details and register](https://www.tertiarycourses.com.sg/wsq-comptia-certified-security-training.html) |
| Format | Instructor-led, 17 connected hands-on labs, each with a browser Lab Simulator |
| Courseware version | Trainer slides v4.1 · Lesson Plan, Learner Guide and labs v4.0 (30 November 2026) |

| Topic | SY0-801 domain | Weight | Labs |
|---|---|---|---|
| 1 | General Security Concepts | 16% | 1–3 |
| 2 | Threats, Vulnerabilities, and Attacks | 24% | 4–7 |
| 3 | Security Architecture | 19% | 8–10 |
| 4 | Security Operations | 27% | 11–14 |
| 5 | Security Program Management and Oversight | 14% | 15–17 |

## Lab Simulator

**[Run all 17 simulations in your browser](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/)**
— nothing to install, no sign-in, no API key. Each lab has a simulation (`lab.html?n=1..17`) that opens with an
original exam-style question on its SY0-801 objective. Press **Simulate it** to watch the trap play out on
Northstar's systems, then **Proceed** to run the fix, and finish with a side-by-side comparison, checks, an
explanation and an exam tip. Each lab also has a step page (`lab-01.html` … `lab-17.html`) with the full
instructions and a Copy button on every command. Do the simulation first, then the full lab.

The site is the `docs/` folder (GitHub Pages, branch `main`, folder `/docs`). Test every simulation headless with
`node docs/tools/test_sims.mjs`; rebuild the lab step pages from `labs/*.md` with
`python docs/tools/build_lab_pages.py`.

## Labs

| # | Lab | Simulator |
|---|---|---|
| 1 | [Catalogue Northstar's Security Controls by Category and Type](labs/lab-01-catalogue-northstar-s-security-controls-by-category-and-type.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=1) |
| 2 | [Write a CAB-Ready Change Request to Segment Guest Wi-Fi](labs/lab-02-write-a-cab-ready-change-request-to-segment-guest-wi-fi.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=2) |
| 3 | [Prove Integrity and Trust in the Nightly Price-File Transfer](labs/lab-03-prove-integrity-and-trust-in-the-nightly-price-file-transfer.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=3) |
| 4 | [Build Northstar's Threat Profile from Intelligence and Advisories](labs/lab-04-build-northstar-s-threat-profile-from-intelligence-and-advisories.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=4) |
| 5 | [Map Northstar's Attack Surface and Vulnerability Types](labs/lab-05-map-northstar-s-attack-surface-and-vulnerability-types.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=5) |
| 6 | [Analyse Indicators of the Phishing Incident and Credential Attacks](labs/lab-06-analyse-indicators-of-the-phishing-incident-and-credential-attacks.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=6) |
| 7 | [Review StarHelp for AI Threats with a Local Deterministic Mock](labs/lab-07-review-starhelp-for-ai-threats-with-a-local-deterministic-mock.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=7) |
| 8 | [Compare Architecture Models for Replacing LEGACY01](labs/lab-08-compare-architecture-models-for-replacing-legacy01.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=8) |
| 9 | [Simulate Zone Firewall Rules and Design Segmentation](labs/lab-09-simulate-zone-firewall-rules-and-design-segmentation.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=9) |
| 10 | [Classify Data and Plan Resilient, Tested Recovery](labs/lab-10-classify-data-and-plan-resilient-tested-recovery.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=10) |
| 11 | [Harden Northstar's Servers and Reconcile the Asset Inventory](labs/lab-11-harden-northstar-s-servers-and-reconcile-the-asset-inventory.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=11) |
| 12 | [Prioritise, Remediate and Verify Northstar's Vulnerabilities](labs/lab-12-prioritise-remediate-and-verify-northstar-s-vulnerabilities.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=12) |
| 13 | [Write SIEM Detections and Run Northstar's Access Review](labs/lab-13-write-siem-detections-and-run-northstar-s-access-review.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=13) |
| 14 | [Investigate the ConveyTech Vendor Account Incident](labs/lab-14-investigate-the-conveytech-vendor-account-incident.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=14) |
| 15 | [Build Northstar's Risk Register and Business Impact Analysis](labs/lab-15-build-northstar-s-risk-register-and-business-impact-analysis.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=15) |
| 16 | [Assess ConveyTech, Map PCI DSS and PDPA, and Scope a Pen Test](labs/lab-16-assess-conveytech-map-pci-dss-and-pdpa-and-scope-a-pen-test.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=16) |
| 17 | [Run the Awareness Programme and Brief the Northstar Board](labs/lab-17-run-the-awareness-programme-and-brief-the-northstar-board.md) | [Simulate](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=17) |

See the [lab index](labs/README.md) for tools, deliverables and the rejoin path. Labs use only the synthetic
Northstar files in `labs/resources/` and Python 3.10+ standard-library scripts.

## Contents

- `courseware/` — WSQ Master Trainer Slides v4.1 (PPTX + PDF), the v4.0 slide deck (PPTX + PDF),
  Lesson Plan and Learner Guide (DOCX + PDF)
- `LG-CompTIA Security+ (SY0-801).md` — Markdown mirror of the Learner Guide
- `labs/` — one Markdown file per lab, `labs/README.md` (line-up and rejoin path) and `labs/resources/`
  (scenario brief, synthetic logs, configurations and standard-library Python scripts)
- `docs/` — the Lab Simulator and lab step pages (GitHub Pages)
- `CompTIA-Security-Plus-SY0-801-Exam-Objectives.pdf` — the official SY0-801 objectives

WSQ assessment materials (Written Assessment and Practical Performance) and trainer reference solutions are
trainer-only and are not published here.

## Sources

Exam scope comes only from the official CompTIA objectives. Third-party "brain dump" question material is
deliberately not used: CompTIA's Authorized Materials Use Policy prohibits it. CompTIA and Security+ are
trademarks of CompTIA, Inc.; this course is not affiliated with or endorsed by CompTIA.

The previous SY0-701 courseware (v3.0, 52 Killercoda labs) remains in this repository's history.
