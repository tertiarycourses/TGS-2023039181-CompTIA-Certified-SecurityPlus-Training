# Lab 11 — Harden Northstar's Servers and Reconcile the Asset Inventory

- **Course:** CompTIA Security+ Certification (SY0-801 V8)
- **Version:** v4.0 (30 November 2026)
- **Topic 4:** Security Operations
- **Maps to:** SY0-801 4.1 and 4.2: compare server configurations with a hardening baseline, choose remediation or compensating controls, and reconcile hardware assets across the CMDB, discovery scan and EDR console
- **Tools:** Python 3.10+, labs/resources/lab11 (compare_baseline.py, baseline, server snapshots, three asset sources)

**Duration:** 45 minutes

---

> **Lab Simulator - try it first.** [The CMDB Says All Is Well: Reconcile Before You Trust](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=11) (SY0-801 objective 4.2, 4.1). Answer the exam-style question, press **Simulate it** to watch the trap, then **Proceed** to the fix. It runs in your browser; nothing to install.

## Goal

A hardening_report.md with every baseline deviation decided and LEGACY01's compensating controls, and an asset_inventory.csv that reconciles 15 assets across three sources, with check_lab11.py reporting RESULT: PASS.

## What You Will Do

Northstar's servers were built by different people over ten years, and nobody is sure what the estate even contains. You compare configuration snapshots of the seven data centre servers with a written hardening baseline, then decide for each deviation whether to remediate, compensate or accept a time-limited exception. LEGACY01 cannot be fixed by changing settings, so you design its compensating controls. Finally you reconcile the asset inventory: a CMDB export, a network discovery scan and the EDR console disagree, and every disagreement is a security finding with an action and an owner.

## What You Will Build

11-hardening-assets/ with hardening_report.md (deviation register, LEGACY01 compensating controls, reconciliation notes) and asset_inventory.csv (15 reconciled assets)

## Prerequisites

- Python 3.10 or later, run from the repository root.
- The evidence pack exists (pack_index.py init from Lab 1). Folders 08-10 help but are not required by the checker.
- Topic 4 teaching on 4.1 mitigating controls and the 4.2 asset management life cycle.

> **Rejoin path.** If a prerequisite artifact is missing, use the Rejoin Path in [the labs index](README.md), reconstruct the named checkpoint, and verify it before continuing.

> **Data note.** Use only the synthetic Northstar files supplied in labs/resources/. Every attack, scan and log exercise runs against local, deterministic practice files only - never scan, probe or test a system you are not explicitly authorised to test.

## Steps

**1. From the repository root, confirm that your evidence pack exists and see which labs are already indexed. If the command reports that README.md is missing, run pack_index.py init first. Security operations build on the architecture work in folders 08-10, so if you are rejoining, copy the trainer's reference folders into the pack before you continue.**

```text
python labs/resources/lab01/pack_index.py show
```

**2. Create the Lab 11 folder. The script writes a hardening_report.md skeleton and an asset_inventory.csv header into 11-hardening-assets/ and never overwrites an existing file, so it is safe to re-run. Open both files now: the report has four sections to complete, and the inventory header has eleven columns that you must not rename or reorder.**

```text
python labs/resources/lab11/compare_baseline.py --skeleton
```

**3. Open labs/resources/lab11/hardening_baseline.csv and read the eleven settings and their rationale, then run the comparison. Each line is one deviation with a stable ID such as DEV-FS01-B01, the required and actual values, and the SY0-801 technique the setting supports. Note which servers have the most deviations and which deviations help an attacker move towards the domain controllers.**

```text
python labs/resources/lab11/compare_baseline.py
```

**4. Look at LEGACY01 on its own. Its operating system is end of life and the EDR agent is not installed, so some deviations cannot be fixed by changing a setting. Decide which of its five deviations you can still remediate (for example disabling SMBv1) and which need compensating controls or a time-limited exception.**

```text
python labs/resources/lab11/compare_baseline.py --server LEGACY01
```

**5. Fill the deviation register in hardening_report.md: one row per deviation ID, with the server, the setting, an action (remediate, compensate or exception), the mitigating control in a few words, an owner and a target date in YYYY-MM-DD format. Owners must be people named in the scenario brief; where the brief names no owner, write OWNER_TO_CONFIRM. Prioritise the shared local administrator passwords and SMBv1.**

**6. Write the 'Compensating controls for LEGACY01' section in at least 60 words. Use 4.1 techniques by name - segmentation, firewall rules, an application allow list, host-based intrusion prevention, monitoring, a jump host - and say how and when the server will be replaced or decommissioned. A compensating control reduces risk; it does not make an unsupported OS acceptable for ever.**

**7. Merge the three asset sources. The output shows, for each hostname or IP address, whether the CMDB, the network discovery scan and the EDR console know about it. It does not decide anything: that is your job. Look for an unknown device, an unregistered laptop, a decommissioned server that still answers and a disposed laptop that is still checking in.**

```text
python labs/resources/lab11/compare_baseline.py --assets
```

**8. Fill asset_inventory.csv with one row per asset (15 in total). in_cmdb, in_discovery and in_edr are yes or no. finding uses ok, not-in-cmdb, rogue-device, decommissioned-but-live, disposed-but-active, missing-edr or edr-not-applicable; action uses none, register, investigate, quarantine, decommission, deploy-edr, compensate or verify-disposal. Assets missing from the CMDB get an asset_id starting PENDING. A firewall appliance or PLC that cannot run an agent is edr-not-applicable, not missing-edr.**

**9. Ask an approved AI chat assistant to challenge your LEGACY01 compensating controls. Paste only your synthetic report section, never real configuration data. Keep a suggestion only if you can tie it to a named 4.1 technique and to a fact in the scenario brief or a lab file; the assistant does not know Northstar and can be confidently wrong.**

```text
You are reviewing a fictional training exercise. All data is synthetic.
A Windows Server 2012 R2 server (end of life, no EDR agent) runs one old store-pricing application.
Below are my compensating controls until it is replaced.
1. Which control does the most to reduce the risk of exploitation, and why?
2. Which important gap remains (network, host, identity or monitoring)?
3. What evidence would prove each control is actually working?
Do not invent facts that are not in my text. Write 'not stated' where it is silent.
<paste your 'Compensating controls for LEGACY01' section here>
```

**10. Finish the report: write the Summary (at least 30 words: how many deviations, the worst servers, what you fix first) and the Asset reconciliation notes (at least 60 words: what each disagreement means for security and which stage of the asset life cycle failed). Remove every TODO line.**

**11. Record Lab 11 in the pack index so that later labs and the capstone can find your evidence. Run the command exactly as shown from the repository root. It adds or replaces the Lab 11 row in README.md, keeps the rows sorted by lab number and refuses to run if the 11-hardening-assets folder does not exist.**

```text
python labs/resources/lab01/pack_index.py add --lab 11 --folder 11-hardening-assets --files "hardening_report.md; asset_inventory.csv" --proves "Server deviations from the hardening baseline are decided and the asset inventory is reconciled"
```

**12. Validate your work. The checker recomputes the deviations and the asset sources itself and names each failure without revealing the expected value. Fix every FAIL and re-run until it reports RESULT: PASS. If an asset check fails, go back to the merged view from compare_baseline.py --assets and re-read that row.**

```text
python labs/resources/lab11/check_lab11.py labs/work/northstar-security-pack/11-hardening-assets
```

## Test It

Run `python labs/resources/lab11/check_lab11.py labs/work/northstar-security-pack/11-hardening-assets`. It must end with RESULT: PASS - 0 failure(s) in 33 checks. That means the four report sections are complete with no TODO text; all 12 baseline deviations are in the register with valid actions, owners and dates; the end-of-life OS is handled as compensate or exception; the LEGACY01 section names at least three 4.1 techniques and a replacement plan; all 15 assets are in the inventory with presence flags that match the three sources; the rogue device, unregistered laptop, decommissioned server, disposed laptop and LEGACY01 each have an appropriate finding and action; and README.md lists Lab 11.

## Checkpoint for the Next Lab

Keep 11-hardening-assets/ at this path. Lab 12 meets the same servers again in the vulnerability scan (the print spooler on DC01, SMBv1 on LEGACY01), Lab 13 reviews the shared local administrator account you found here, Lab 15 turns LEGACY01 and the unknown warehouse device into risk register entries, and the Lab 17 capstone reads both files.

## Troubleshooting

- **The checker says deviation IDs are missing although the table looks complete:** Each row's first cell must be the exact ID from compare_baseline.py, such as DEV-WMS01-B04, and the header row must stay as the skeleton wrote it. Check for spaces inside the ID or a missing leading pipe.
- **'in_cmdb / in_discovery / in_edr agree with the three sources' fails:** Re-run compare_baseline.py --assets and copy the presence for each asset exactly. The disposed laptop has no IP address and is not in the discovery scan; the unknown device is matched by its IP address.
- **An owner check fails for a laptop or ERPDB01:** Owners must be people named in the scenario brief. A department name such as 'Finance department' is not a person: write OWNER_TO_CONFIRM where the brief names nobody.
- **pack_index.py add says the folder does not exist:** Run compare_baseline.py --skeleton first, and run every command from the repository root. --folder is relative to the pack, so write 11-hardening-assets, not the full path.

## Challenge

Write a Group Policy and SELinux note for the remediations: list which of the 12 deviations a single Group Policy Object could fix across all Windows servers, and explain how you would roll it out in audit mode first so that a change to SMB or RDP settings does not break the warehouse or the store-pricing clients.

## Reflection

Which of your asset findings would have stayed invisible if Northstar trusted only its CMDB, and what does that tell you about relying on a single source of truth for security decisions?

---

[← Lab 10](lab-10-classify-data-and-plan-resilient-tested-recovery.md) · [Lab 12 →](lab-12-prioritise-remediate-and-verify-northstar-s-vulnerabilities.md)
