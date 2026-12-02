# Lab 4 — Build Northstar's Threat Profile from Intelligence and Advisories

- **Course:** CompTIA Security+ Certification (SY0-801 V8)
- **Version:** v4.0 (30 November 2026)
- **Topic 2:** Threats, Vulnerabilities, and Attacks
- **Maps to:** SY0-801 2.1, 2.2 and 2.3 - characterise threats and vulnerabilities, profile threat actors and their motivations, and map threat vectors and sources to Northstar's estate
- **Tools:** Python 3.10+, text editor, threat_kit.py, cvss_calc.py, threat_intel_notes.md, advisories.json, estate_software.csv, check_lab04.py

**Duration:** 90 minutes

---

> **Lab Simulator - try it first.** [Two 9.8s, One Not Installed: Rank by Risk, Not Headline Score](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=4) (SY0-801 objective 2.1). Answer the exam-style question, press **Simulate it** to watch the trap, then **Proceed** to the fix. It runs in your browser; nothing to install.

## Goal

A 04-threat-landscape folder whose threat_profile.md passes every check in check_lab04.py.

## What You Will Do

The board wants to know who would attack Northstar, how and how badly it would hurt. Ten synthetic intelligence notes, five vendor advisories and the scenario brief are your evidence. You classify each intelligence source, describe how Northstar will run the intelligence life cycle, profile eight threat actors by motivation and attributes, map at least ten threat vectors to real entry points, decode CVSS vectors with an offline calculator to prioritise the advisories that affect Northstar, and rank risk scenarios by likelihood x impact.

## What You Will Build

04-threat-landscape/threat_profile.md: sources, life cycle, actors, vectors, CVSS-scored advisories, likelihood x impact ranking, top three threats

## Prerequisites

- Labs 1-3 complete: labs/work/northstar-security-pack/ exists with 01-controls/, 02-change-management/ and 03-cryptography/.
- Rejoining? Run python labs/resources/lab01/pack_index.py init, or copy the trainer's reference folders 01-03 into the pack.
- Python 3.10+ runs from the repository root; no internet access is needed.
- You have read labs/resources/scenario_brief.md, especially the estate, third parties and last quarter's incident.

> **Rejoin path.** If a prerequisite artifact is missing, use the Rejoin Path in [the labs index](README.md), reconstruct the named checkpoint, and verify it before continuing.

> **Data note.** Use only the synthetic Northstar files supplied in labs/resources/. Every attack, scan and log exercise runs against local, deterministic practice files only - never scan, probe or test a system you are not explicitly authorised to test.

## Steps

**1. From the repository root, create the Lab 4 folder and its threat profile skeleton. The script refuses to overwrite an existing file, so it is safe to run twice. Open threat_profile.md: it has eight sections, each table header you must keep, and TODO markers the checker will count until you replace every one.**

```text
python labs/resources/lab04/threat_kit.py init
```

**2. List the ten intelligence notes, then read the full text in labs/resources/lab04/threat_intel_notes.md. For each TI row, decide the category of intelligence source from its origin line (OSINT, commercial, government, ISAC, dark-web or internal), rate reliability high, medium or low, and write one specific sentence on why it matters to Northstar. A feed is data; ask what question it answers.**

```text
python labs/resources/lab04/threat_kit.py intel
```

**3. Write the Intelligence life cycle section as six numbered steps in the correct order, one per phase: requirements, collection, processing, analysis, dissemination and feedback. Make each step concrete for Northstar - who sets the questions, which of the ten sources are collected, how TI-10's unrated, non-expiring indicators are processed, and who receives the results, from Farah Aziz's SOC to the board.**

**4. Print the allowed column values, then fill the Threat actors table with at least five rows of different actor types. Include last quarter's phishing crew, the insider described in TI-08, accidental staff and the hacktivists in TI-06. For each actor record internal or external, resources and funding, sophistication, one or more of the twelve SY0-801 motivations and the TI note or brief section that justifies it.**

```text
python labs/resources/lab04/threat_kit.py vocab
```

**5. Fill the Threat vectors table with at least ten rows covering at least nine vector families from objective 2.3. Name a real Northstar entry point for each - the finance mailboxes, the checkout page, VPNGW01, ConveyTech's vendor account, the PLCs, store CCTV - link it to an actor ID and state the existing control. Open 01-controls/control_catalogue.csv from Lab 1 for controls; write 'None' where nothing exists.**

**6. List the five vendor advisories next to Northstar's software estate. For each advisory compare both the product and the affected version range with estate_software.csv. One advisory scores critical but affects a product Northstar does not run; another affects a version Northstar does run but is not yet known to be exploited. Note which asset each relevant advisory affects.**

```text
python labs/resources/lab04/threat_kit.py advisories
```

**7. Decode every advisory's CVSS v3.1 vector with the offline calculator. Read each metric in words - attack vector, complexity, privileges, user interaction, scope and the three impacts - and note the base score and severity band. Then try one vector of your own, for example changing AV:N to AV:L, to see how exposure alone moves the score.**

```text
python labs/resources/lab04/cvss_calc.py --advisories
```

**8. Complete the Vulnerability intelligence table for the advisories that affect a Northstar asset only: CVE, exact vector, base score, severity, asset, whether it is exploited, and a priority from P1 to P4. Prioritise on exploitation and exposure as well as score. Below the table, name the advisory you excluded and say why in one sentence.**

**9. Write at least six risk scenarios in Likelihood and impact, each linking an actor ID to vector IDs. Score likelihood and impact from 1 to 5, set risk_score to their product and justify both numbers in the rationale. Include the credential-phishing threat the board asked about. Then let the kit sort the rows by risk_score; it saves a .bak copy first.**

```text
python labs/resources/lab04/threat_kit.py rank
```

**10. Ask an approved AI assistant to challenge your scores, pasting only your synthetic scenario table. Treat its reply as a second opinion, not a source: change a score only if you can name the TI note, advisory or brief fact that justifies the change. Then write Top three threats, citing scenario IDs from the top of your ranking, and a Limitations section of at least 40 words.**

```text
You are reviewing a FICTIONAL threat profile for Northstar Retail Group, a training scenario
(synthetic data only - no real organisation).
Below is my likelihood x impact table (scores 1-5, risk = likelihood x impact).
For each row: say whether the likelihood or impact looks too high or too low, and
why, in one sentence. Do not invent facts, products or CVE numbers; if you need a
fact that is not in the table, say what fact you would need.
Then suggest which three scenarios the board should hear about first.
[paste your Likelihood and impact table here]
```

**11. Register the folder in the pack index so a reviewer can see what it proves. The index row lists the file and one sentence of proof. Lab 17's board report reads this row when it assembles the security programme report, so keep the sentence specific, true and traceable to your threat profile.**

```text
python labs/resources/lab01/pack_index.py add --lab 4 --folder 04-threat-landscape --files "threat_profile.md" --proves "Northstar's threat actors, vectors and exploited vulnerabilities are profiled and ranked by likelihood and impact."
```

**12. Run the checker. Every FAIL line names the section or row and the problem without giving the answer: fix the file and re-run until it reports RESULT: PASS. It recalculates every CVSS score from the vector, so a score typed from memory will fail. It cannot judge whether your reasoning is sound, so ask a neighbour to challenge one actor and one score.**

```text
python labs/resources/lab04/check_lab04.py
```

## Test It

Run `python labs/resources/lab04/check_lab04.py`; it must end with `RESULT: PASS - 0 failure(s)`. The checker confirms all eight sections with no TODO left; all ten notes classified with a source type that fits their origin and at least five types used; the six life-cycle phases in order; at least five actors of five types with attributes that fit each type and SY0-801 motivations; at least ten vectors across nine families including message, browser, remote access, supply chain and OT; the four relevant advisories with CVSS scores recalculated from the vector and the exploited one at P1; at least six correctly multiplied and ranked scenarios; and a top three drawn from the top of that ranking.

## Checkpoint for the Next Lab

Keep 04-threat-landscape unchanged. Lab 5 links its attack surface findings to your actor, vector and scenario IDs, Lab 6 investigates the phishing scenario in the logs, Lab 12 reuses the CVSS reasoning on a full scanner export, and Lab 15 imports the top risks into the risk register.

## Troubleshooting

- **A vulnerability row fails 'match the advisories and recalculated CVSS':** Copy the vector exactly from advisories.json, including the CVSS:3.1/ prefix, and take the score and band from cvss_calc.py rather than from memory.
- **'every advisory that affects a Northstar asset is listed once' fails:** Compare the affected version range as well as the product name with estate_software.csv. A product Northstar does not run belongs in the note under the table, not in it.
- **'source_type fits each note's stated origin' fails for one TI row:** Re-read that note's Origin line. Who produced the information - a government body, a sharing group, a paid vendor, a criminal forum, Northstar itself or the open internet?
- **The checker reports 'threat_profile.md exists' as FAIL:** Run it from the repository root. The default path is labs/work/northstar-security-pack/04-threat-landscape; pass the folder path as an argument if yours differs.

## Challenge

Add a state-sponsored actor only if you can justify it from the evidence, then write a CVSS environmental argument for ADV-04: which business factor at the warehouse should raise or lower its priority, and why?

## Reflection

Which of your likelihood scores rests on the weakest evidence, and what intelligence requirement would you add to the life cycle to strengthen it?

---

[← Lab 3](lab-03-prove-integrity-and-trust-in-the-nightly-price-file-transfer.md) · [Lab 5 →](lab-05-map-northstar-s-attack-surface-and-vulnerability-types.md)
