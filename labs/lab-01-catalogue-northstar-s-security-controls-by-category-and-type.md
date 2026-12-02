# Lab 1 — Catalogue Northstar's Security Controls by Category and Type

- **Course:** CompTIA Security+ Certification (SY0-801 V8)
- **Version:** v4.0 (30 November 2026)
- **Topic 1:** General Security Concepts
- **Maps to:** SY0-801 objective 1.1: create the Northstar evidence pack and catalogue the controls in the scenario brief by control category and control type, mapped to CIA goals, status and owner, with notes on defence in depth, AAA, non-repudiation, Zero Trust and least privilege
- **Tools:** Python 3.10+, labs/resources/lab01 (pack_index.py, check_lab01.py, CSV template), scenario_brief.md, a text editor

**Duration:** 40 minutes

---

> **Lab Simulator - try it first.** [One Phished Password, One Thin Layer: Defence in Depth](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=1) (SY0-801 objective 1.1). Answer the exam-style question, press **Simulate it** to watch the trap, then **Proceed** to the fix. It runs in your browser; nothing to install.

## Goal

A validated control_catalogue.csv of at least 14 Northstar controls covering all four categories and all six types, control_notes.md, and a pack README index, with check_lab01.py reporting RESULT: PASS.

## What You Will Do

You are Northstar's new security lead, and the board wants to see its security posture improve. You start the evidence pack every later lab extends, then catalogue the 12 controls the scenario brief describes - firewall, WAF, MFA, SIEM, EDR, CCTV, backups, the vendor VPN account and more. Each one gets a category, a type, the CIA goal it serves, an honest status and an owner from the brief. You add the controls Northstar is missing, including a compensating control for an unprotected legacy server, and explain the gaps in AAA, non-repudiation and Zero Trust.

## What You Will Build

northstar-security-pack/ with README.md (the evidence index) and 01-controls/ containing control_catalogue.csv and control_notes.md

## Prerequisites

- Python 3.10 or later: from the repository root, `python --version` prints 3.10 or higher.
- You have read labs/resources/scenario_brief.md in full, including the people table and the four course rules.
- A text editor or spreadsheet that saves plain UTF-8 CSV with commas as the separator.

> **Data note.** Use only the synthetic Northstar files supplied in labs/resources/. Every attack, scan and log exercise runs against local, deterministic practice files only - never scan, probe or test a system you are not explicitly authorised to test.

## Steps

**1. From the repository root, create the evidence pack. The script makes labs/work/northstar-security-pack/ with a README.md evidence index and copies the control catalogue template into 01-controls/control_catalogue.csv. It never overwrites an existing file, so it is safe to re-run, and labs/work/ is git-ignored, so the pack stays on your machine.**

```text
python labs/resources/lab01/pack_index.py init
```

**2. Open 01-controls/control_catalogue.csv. The template already lists CTL-01 to CTL-12 with an implementation sentence taken from the scenario brief. Re-read 'The estate', 'Third parties' and 'Security operations' in the brief so you know where each control sits. Keep the header row exactly as it is: the checker reads the ten columns by name and order.**

**3. Fill category for every row with one of technical, managerial, operational or physical (lower case). Ask who or what performs the control: a system is technical, a document or management decision is managerial, people doing a routine task is operational, and something tangible is physical. ManagedSOC Partners watching alerts out of hours is a good test of the difference.**

**4. Fill control_type with the control's primary type: preventive, deterring, detective, corrective, compensating or directive. Classify by what the control mainly does in Northstar's situation, not everything it could do. A firewall mainly stops traffic; a SIEM mainly finds events; a backup mainly restores. Where two types are defensible, pick one and explain your choice in the notes.**

**5. Fill cia_goal with one or more of confidentiality, integrity and availability, separated by '; '. Then set status to in-place, partial, gap or planned. Be honest: the implementation sentences reveal which controls are only partly deployed, such as MFA that covers administrators but not all staff, or backups whose restores have not been tested in 14 months.**

**6. Fill owner with a name from the brief's people table, matching each person to what they care about, or OWNER_TO_CONFIRM where the brief names nobody. Put '-' in linked_control unless the row compensates for another control. In evidence_source, cite the brief section, for example 'scenario_brief: security operations'. Every claim in the pack must trace back to a source.**

**7. Add at least two new controls as CTL-13 onwards with status planned and evidence_source starting 'proposed'. Together, all rows must use all four categories and all six types. Include a compensating control for LEGACY01, which EDR does not cover, and set its linked_control to the control it compensates for. The brief's missing approved-use policy for public AI chatbots suggests a directive control.**

**8. Ask an approved AI chat assistant to challenge your classification. Paste only your catalogue rows - they are synthetic - never real data. Accept a change only if you can point to the brief or to an SY0-801 definition that supports it: the brief, not the assistant, is the source of truth, and the assistant can be confidently wrong about categories and types.**

```text
You are reviewing a fictional security control catalogue for a training exercise. All data is synthetic.
For each row below, challenge my classification using CompTIA Security+ SY0-801 definitions:
1. Is the control category (technical, managerial, operational, physical) right, and why?
2. Is the primary control type (preventive, deterring, detective, corrective, compensating, directive) right?
3. Is the status (in-place, partial, gap, planned) justified by the implementation text?
4. Which single row is most likely wrong, and what evidence would settle it?
Do not invent facts that are not in the rows. Write 'not stated' where the rows are silent.
<paste your CSV rows here>
```

**9. Create control_notes.md in 01-controls/ with exactly three headings, each followed by at least 40 words: '## Defence in depth' (which layers are thin), '## CIA and AAA' (including what the shared ConveyTech password, CTL-10, does to accounting and non-repudiation) and '## Zero Trust and least privilege'. Cite control IDs as evidence for each claim.**

**10. Record Lab 1 in the pack index. Every later lab adds its own row the same way, so README.md becomes the table of contents for the whole evidence pack. Run the command from the repository root and keep the folder name exactly as shown.**

```text
python labs/resources/lab01/pack_index.py add --lab 1 --folder 01-controls --files "control_catalogue.csv; control_notes.md" --proves "Northstar's controls are catalogued by category, type, CIA goal, status and owner"
```

**11. Validate the folder. The checker runs 56 checks and names each failure without revealing the expected value. Fix every FAIL by re-reading that control in the brief or the category and type definitions, then re-run until it reports RESULT: PASS.**

```text
python labs/resources/lab01/check_lab01.py labs/work/northstar-security-pack/01-controls
```

## Test It

Run `python labs/resources/lab01/check_lab01.py labs/work/northstar-security-pack/01-controls`. It must end with RESULT: PASS - 0 failure(s) in 56 checks. That means the ten-column header is intact; CTL-01 to CTL-12 plus at least two planned additions are present with no blank cells or TODO text; every value uses the allowed vocabulary; owners come from the brief; all four categories and all six types are used; every compensating control links to a partial or gap control; the facts the brief states are consistent; control_notes.md has three sections of 40+ words that discuss non-repudiation; and README.md lists Lab 1.

## Checkpoint for the Next Lab

Keep 01-controls/ and README.md at the same paths. Lab 2 turns the CTL-11 guest Wi-Fi gap into a change request, Lab 11 hardens the assets these controls protect, and the Lab 17 capstone reads control_catalogue.csv to show the board which gaps have closed. Every later lab adds its own row to README.md with pack_index.py add.

## Troubleshooting

- **The header check fails although the columns look right:** A spreadsheet may have renamed a column or saved with semicolons. Re-copy the header row from labs/resources/lab01/control_catalogue_template.csv and save as plain CSV with commas.
- **'controlled vocabularies respected' fails:** The message names the cell. Values are lower case (technical, not Technical), status uses in-place with a hyphen, and CIA goals are separated by '; '.
- **The compensating control check fails:** linked_control must hold the exact control_id of an existing row whose status is partial or gap, not a description and not the compensating row itself.
- **pack_index.py add says the folder does not exist:** Run from the repository root and run pack_index.py init first. --folder is relative to the pack, so write 01-controls, not the full path.

## Challenge

For each partial or gap control in your catalogue, write one sentence in control_notes.md naming the smallest change that would move it to in-place, and order those changes by how much each reduces the risk shown by last quarter's phishing incident.

## Reflection

Northstar has strong preventive technical controls at the perimeter. Which missing detective or corrective control would have shortened the two days the attacker spent reading the finance clerk's mailbox?

---

[← Labs index](README.md) · [Lab 2 →](lab-02-write-a-cab-ready-change-request-to-segment-guest-wi-fi.md)
