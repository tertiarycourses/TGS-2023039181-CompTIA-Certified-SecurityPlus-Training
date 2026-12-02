# Lab 14 — Investigate the ConveyTech Vendor Account Incident

- **Course:** CompTIA Security+ Certification (SY0-801 V8)
- **Version:** v4.0 (30 November 2026)
- **Topic 4:** Security Operations
- **Maps to:** SY0-801 4.6, 4.7 and 4.8: apply a SOAR-style triage playbook, build a timeline from VPN, firewall, Windows event and EDR artifacts, preserve evidence integrity and report by incident response phase
- **Tools:** Python 3.10+, labs/resources/lab14 (triage_playbook.py, hash_evidence.py, artifacts/, threat_intel.csv)

**Duration:** 45 minutes

---

> **Lab Simulator - try it first.** [Contain First and the Evidence Is Gone](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=14) (SY0-801 objective 4.7, 4.8, 4.6). Answer the exam-style question, press **Simulate it** to watch the trap, then **Proceed** to the fix. It runs in your browser; nothing to install.

## Goal

A chronological incident_timeline.csv in SGT citing real evidence references, and an incident_report.md written phase by phase with hashed evidence and the playbook run, with check_lab14.py reporting RESULT: PASS.

## What You Will Do

At 02:29 on Saturday 14 November 2026 EDR blocked a credential-dumping attempt on WMS01. The account in use was ConveyTech's vendor VPN account - the one with a shared password and no MFA. This is a different incident from the phishing case in Lab 6. You hash the evidence first, run a SOAR-style triage playbook that enriches and scores the alert and stops for approval before disruptive actions, then rebuild the intrusion from four artifacts, converting UTC VPN times to SGT. You finish with a report organised by incident response phase.

## What You Will Build

14-incident-response/ with incident_timeline.csv (12+ events, SGT, evidence references) and incident_report.md (eight IR phase sections, evidence register with SHA-256 hashes, playbook run)

## Prerequisites

- Lab 13 complete, or the trainer's reference 13-monitoring-iam/ copied into your pack.
- Topic 4 teaching on 4.6 automation guardrails, 4.7 incident response phases and 4.8 data sources and log parsing.
- You know that Singapore time (SGT) is UTC+8 with no daylight saving.

> **Rejoin path.** If a prerequisite artifact is missing, use the Rejoin Path in [the labs index](README.md), reconstruct the named checkpoint, and verify it before continuing.

> **Data note.** Use only the synthetic Northstar files supplied in labs/resources/. Every attack, scan and log exercise runs against local, deterministic practice files only - never scan, probe or test a system you are not explicitly authorised to test.

## Steps

**1. Create the Lab 14 folder. The script writes an incident_timeline.csv header and an incident_report.md skeleton with the ten report sections into 14-incident-response/, and never overwrites existing files. Do not open the files in labs/resources/lab14/artifacts in an editor that saves automatically: you are about to hash them as evidence.**

```text
python labs/resources/lab14/triage_playbook.py skeleton
```

**2. Preserve before you analyse. Hash the four evidence files in labs/resources/lab14/artifacts with SHA-256 and copy each hash into the Evidence register table with who collected it, when and custody notes. If anyone later changes a file, its hash will no longer match: that is how file and log integrity is proved.**

```text
python labs/resources/lab14/hash_evidence.py
```

**3. Run the triage playbook for the alert that started the incident. It enriches the alert with the asset, the account type, the VPN session that was active and threat intelligence for its source address, scores it, and prints an ordered response. Copy the run ID. Note which steps run automatically and which wait for approval, and why.**

```text
python labs/resources/lab14/triage_playbook.py run --alert EDR-0901
```

**4. Parse the VPN log first. Open artifacts/vpn_sessions.csv: its timestamps are in UTC, while every other artifact is in SGT. Compare the vendor's normal sessions (office address, weekday daytime) with the session on the night of 13-14 November, and convert each relevant event to SGT by adding eight hours before it goes on the timeline.**

**5. Build incident_timeline.csv from all four artifacts. Each row needs seq, timestamp_sgt (YYYY-MM-DD HH:MM:SS), source (vpn, firewall, windows or edr), host, account, a short event summary and the exact evidence reference, such as FW-2201. Cover the session from the failed VPN logon to the logoff: RDP access, enumeration, the new local account, the EDR alerts, the lateral movement attempts, the blocked outbound connection and the log clearing. Sort by time.**

**6. Write Summary, Preparation and Identification in incident_report.md, each at least 40 words. Preparation states what Northstar had before the incident (an unexercised 2023 plan, EDR, default-deny firewall rules) and what was missing. Identification explains how the incident was detected, what the playbook decided and what threat hunting and advisories added.**

**7. Write Investigation and Containment. Investigation covers the system images you collect (memory dump, snapshot, bit-level copy), chain of custody and log integrity after the Security log was cleared. Containment lists the actions in order with who approved each one: capture memory before you isolate WMS01, and name the vendor account and the attacker's address.**

**8. Write Eradication and recovery, Notification and Post-incident. Eradication removes the persistence the attacker created (check the Windows events). Notification covers internal stakeholders, ConveyTech and the DPO's decision on PDPA notification. Post-incident states the root cause, lessons learned and the actions for the post-incident report.**

**9. Ask an approved AI chat assistant to review the order of your containment actions. Paste only your synthetic Containment section. Keep a change only if it preserves evidence and respects the playbook's approval guardrails; an assistant that suggests wiping WMS01 first has missed the order of volatility.**

```text
You are reviewing a fictional incident report for a training exercise. All data is synthetic.
Below is my containment section for a compromised vendor account and one affected server.
1. Is any action ordered so that it would destroy volatile evidence? Which one?
2. Which actions should wait for human approval, and why?
3. What is missing before the server can be rebuilt?
Do not invent facts that are not in my text. Write 'not stated' where it is silent.
<paste your Containment section here>
```

**10. Complete the Playbook run section: the run ID, the score and priority, which actions ran automatically and which waited for approval, and why that guardrail matters for warehouse operations during peak season. Then re-read the whole report from Summary to Post-incident, check that every claim cites a timeline event or artifact, and remove every TODO line.**

**11. Record Lab 14 in the pack index from the repository root. The row names both evidence files and states, in one sentence, what they prove. Lab 16 reads this folder for the ConveyTech vendor assessment, so keep the folder name exactly as shown.**

```text
python labs/resources/lab01/pack_index.py add --lab 14 --folder 14-incident-response --files "incident_timeline.csv; incident_report.md" --proves "The ConveyTech vendor-account incident is reconstructed from hashed evidence and reported by IR phase"
```

**12. Validate your work. The checker reads the artifacts itself, so it knows every real evidence reference and its time in SGT, and it re-hashes the files. Fix every FAIL and re-run until it reports RESULT: PASS. If only the VPN rows have the wrong time, revisit the UTC conversion.**

```text
python labs/resources/lab14/check_lab14.py labs/work/northstar-security-pack/14-incident-response
```

## Test It

Run `python labs/resources/lab14/check_lab14.py labs/work/northstar-security-pack/14-incident-response`. It must end with RESULT: PASS - 0 failure(s) in 27 checks. That means the timeline has 12 or more chronological rows in SGT, uses all four sources, cites only real evidence references and includes the 12 key events at their correct SGT times; the report has all ten sections with no TODO text; the evidence register holds the correct SHA-256 hash of every artifact; chain of custody, system images and log integrity are covered; a real playbook run ID and the approval guardrail are recorded; containment captures memory before isolation and names the account and the attacker's address; eradication removes the backdoor account; notification and root cause are complete; and README.md lists Lab 14.

## Checkpoint for the Next Lab

Keep 14-incident-response/ at this path. Lab 16 reuses this incident as the main finding in the ConveyTech vendor assessment, Lab 15 records the vendor-access risk it proved, and the Lab 17 capstone summarises the incident and its lessons learned for the Board Audit and Risk Committee.

## Troubleshooting

- **'key event times are correct in SGT' fails only for VPN rows:** The VPN log is the one source recorded in UTC. Add eight hours to each VPN timestamp; the failed logon at 17:58 UTC on 13 November happened at 01:58 SGT on 14 November.
- **'evidence register records the correct SHA-256' fails:** Copy each 64-character hash from hash_evidence.py into the same table row as its file name. If you opened and saved an artifact in an editor, it changed: restore the original file and hash it again.
- **'containment preserves volatile evidence before isolating the host' fails:** The checker reads the Containment section in order. Describe the memory capture before the isolation step, as the playbook does: isolating or rebooting first can lose what was in memory.
- **'timeline is in chronological order' fails although the times look sorted:** Make sure every timestamp uses the same format (YYYY-MM-DD HH:MM:SS, 24-hour clock) and that UTC rows were converted before sorting. Two events with the same second may appear in either order.

## Challenge

Run the playbook for EDR-0903 as well and compare its score and actions with EDR-0901. Then write a playbook improvement: one automated check that would have alerted at 02:02 when the vendor account logged in out of hours from an address outside ConveyTech's known range, and the guardrail it would need.

## Reflection

The firewall stopped every lateral movement attempt and EDR blocked the credential dump, yet the incident still happened. Which single change to the vendor account would have prevented it, and why had it not been made?

---

[← Lab 13](lab-13-write-siem-detections-and-run-northstar-s-access-review.md) · [Lab 15 →](lab-15-build-northstar-s-risk-register-and-business-impact-analysis.md)
