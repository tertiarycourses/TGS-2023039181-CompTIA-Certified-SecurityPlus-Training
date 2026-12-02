# Lab 13 — Write SIEM Detections and Run Northstar's Access Review

- **Course:** CompTIA Security+ Certification (SY0-801 V8)
- **Version:** v4.0 (30 November 2026)
- **Topic 4:** Security Operations
- **Maps to:** SY0-801 4.4 and 4.5: write and tune SIEM detection rules against a day of logs, document monitoring coverage, and review 16 accounts against HR records and a role matrix
- **Tools:** Python 3.10+, labs/resources/lab13 (detect.py, siem_events.jsonl, accounts, HR roster, role matrix)

**Duration:** 45 minutes

---

> **Lab Simulator - try it first.** [Yesterday's Attacker IP Is Not a Detection](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=13) (SY0-801 objective 4.4, 4.5). Answer the exam-style question, press **Simulate it** to watch the trap, then **Proceed** to the fix. It runs in your browser; nothing to install.

## Goal

A detections.md with four or more tuned rules that catch four planted attacks without alerting on look-alike benign events, and an access_review.csv with a justified decision for all 16 accounts, with check_lab13.py reporting RESULT: PASS.

## What You Will Do

Farah Aziz's SOC has a SIEM full of logs but almost no rules, and nobody has reviewed who can access what since the phishing incident. In part one you write detection rules in a simple format, run them against a day of VPN, domain controller, email gateway and firewall events, and tune them until they catch a password-spraying run, a Domain Admins change, a service account used over RDP and a spoofed email - without firing on normal mistakes. In part two you review 16 accounts against HR records and a role matrix, from leavers to the break-glass account.

## What You Will Build

13-monitoring-iam/ with detections.md (4+ tuned rules, tuning notes, monitoring coverage) and access_review.csv (16 accounts with finding, decision and justification)

## Prerequisites

- Lab 11 complete, or the trainer's reference 11-hardening-assets/ copied into your pack.
- Topic 4 teaching on 4.4 monitoring activities and tools, and 4.5 account types, access models and access review.
- Read the rule format in the docstring at the top of labs/resources/lab13/detect.py.

> **Rejoin path.** If a prerequisite artifact is missing, use the Rejoin Path in [the labs index](README.md), reconstruct the named checkpoint, and verify it before continuing.

> **Data note.** Use only the synthetic Northstar files supplied in labs/resources/. Every attack, scan and log exercise runs against local, deterministic practice files only - never scan, probe or test a system you are not explicitly authorised to test.

## Steps

**1. Create the Lab 13 folder. The script writes a detections.md skeleton with one empty rule block and an access_review.csv header into 13-monitoring-iam/, and never overwrites existing files. Rules go inside fenced blocks that open with three backticks and the word rule, one key per line, exactly as the skeleton shows.**

```text
python labs/resources/lab13/detect.py skeleton
```

**2. Explore the logs before writing rules. The command lists each source in siem_events.jsonl with its field names and sample values. Note which fields identify the actor (user, account, src_ip) and which describe the outcome (action, result, dmarc). All times are in Singapore time.**

```text
python labs/resources/lab13/detect.py fields
```

**3. Write DET-01 for VPN password spraying: match failed VPN logins, group them, and set a threshold and a window. Start with a deliberately low threshold such as 3, run it, and look at what fires. You should see a real attack and an innocent member of staff who mistyped a password. Think about whether to group by user or by source address.**

```text
python labs/resources/lab13/detect.py run
```

**4. Tune DET-01 until it fires on every event of the spraying run and on nothing else. Do not hard-code the attacker's IP address in match: an IP block list catches one attacker once, while a threshold catches the behaviour next time too. Record the first version and your change for the tuning notes.**

```text
python labs/resources/lab13/detect.py run
```

**5. Write DET-02 to DET-04: an account added to Domain Admins (event 4728), a service account (svc_*) used for an interactive RDP logon (event 4624, logon type 10), and an email that failed DMARC but was delivered. Each rule needs a severity, a response of at least eight words that an outsourced analyst could follow, and a false_positives line explaining what benign activity could trigger it.**

**6. Run all rules together and read the summary line. Every planted attack must alert, the look-alike benign events (a change to a normal group, nightly service logons, already-quarantined spoofed mail) must not, and the total alert volume must stay within a budget of 25 events, because an alert queue analysts cannot clear is a monitoring failure.**

```text
python labs/resources/lab13/detect.py run
```

**7. Write the Alert tuning notes (60+ words: what was too noisy or too narrow and what you changed) and the Monitoring coverage section (50+ words). The scenario brief says which sources reach the SIEM and which do not yet: name the cloud, WAF and POS gaps and what an attacker could do unseen.**

**8. Start the access review. The command joins the account export with the HR roster and the role matrix, and prints for each account its HR status, days since last logon, rights outside its role and the conditions the role matrix sets. It states facts; you make the decisions.**

```text
python labs/resources/lab13/detect.py access
```

**9. Fill access_review.csv for all 16 accounts. finding uses ok, leaver-active, excess-privilege, privilege-creep, shared-account, no-mfa, dormant or orphaned (several allowed, separated by '; '); decision uses retain, modify, disable, revoke or investigate. Justify each in six or more words, name a reviewer from the brief and date the review. Read the emergency account's conditions before you decide.**

**10. Ask an approved AI chat assistant to suggest false-positive scenarios for your four rules. Paste only your synthetic rule blocks. Add a suggestion to a rule's false_positives line only if it is plausible for Northstar's estate as the scenario brief describes it.**

```text
You are reviewing fictional SIEM detection rules for a training exercise. All data is synthetic.
For each rule below:
1. Describe one benign activity that could trigger it and how an analyst would tell it apart.
2. Describe one way an attacker could evade it.
3. Suggest one change that reduces false positives without missing the attack.
Do not invent log fields that are not in the rules.
<paste your four rule blocks here>
```

**11. Record Lab 13 in the pack index from the repository root. The row names both evidence files and states, in one sentence, what they prove. Lab 14 and the capstone rely on this index to find your monitoring and identity evidence, so keep the folder name exactly as shown.**

```text
python labs/resources/lab01/pack_index.py add --lab 13 --folder 13-monitoring-iam --files "detections.md; access_review.csv" --proves "Tuned SIEM detections catch the planted attacks and every account has a justified access decision"
```

**12. Validate your work. The checker runs your rules with the same engine as detect.py and compares your access decisions with the account, HR and role-matrix facts. Fix every FAIL and re-run until it reports RESULT: PASS. A failed detection check tells you which behaviour is missed or which benign event still alerts.**

```text
python labs/resources/lab13/check_lab13.py labs/work/northstar-security-pack/13-monitoring-iam
```

## Test It

Run `python labs/resources/lab13/check_lab13.py labs/work/northstar-security-pack/13-monitoring-iam`. It must end with RESULT: PASS - 0 failure(s) in 37 checks. That means four or more complete rules run without errors; together they alert on the password spraying, the Domain Admins change, the service account RDP logon and the delivered DMARC failure; the spraying rule uses a threshold rather than the attacker's IP; none of the four benign look-alikes alerts; the total stays within 25 events; tuning and coverage notes are complete; all 16 accounts have valid, justified decisions, including the leaver, the mover, the service and vendor accounts, the shared local administrator, the dormant account and the emergency account; and README.md lists Lab 13.

## Checkpoint for the Next Lab

Keep 13-monitoring-iam/ at this path. Lab 14 investigates an incident through the ConveyTech vendor account you flagged here, Lab 15 records the shared-account and leaver findings as risks, and the Lab 17 capstone uses your monitoring coverage gaps and access review results in the board report.

## Troubleshooting

- **detect.py run prints RULE ERROR for a rule:** Every match condition must be field=value, separated by commas, and threshold and window_minutes must be whole numbers. Check the field name against detect.py fields: names are case-sensitive in the JSON.
- **The spraying rule fires on the member of staff who mistyped a password:** Group by src_ip rather than user and raise the threshold above the number of mistakes a person makes. The attack hits many accounts from one address in a few minutes.
- **'does not alert on: a change to a non-privileged group' fails:** Your group-change rule matches every event 4728. Add group=Domain Admins to its match so only the privileged group alerts.
- **The emergency access check fails:** breakglass01 has not been used since a recovery test because it is sealed for emergencies. That is correct behaviour, not dormancy: retain it and explain the monitoring that makes it safe.

## Challenge

Add DET-05 for the account creation event (4720) that happened minutes before the Domain Admins change, and a correlation note explaining how a SIEM could link the two events into one higher-severity alert. Then propose a just-in-time process that would make standing membership of Domain Admins unnecessary.

## Reflection

Your first spraying rule probably alerted on an innocent typo. How would an analyst's trust in the SIEM change after a month of alerts like that, and how does alert tuning protect against that loss of trust?

---

[← Lab 12](lab-12-prioritise-remediate-and-verify-northstar-s-vulnerabilities.md) · [Lab 14 →](lab-14-investigate-the-conveytech-vendor-account-incident.md)
