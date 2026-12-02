# Lab 6 — Analyse Indicators of the Phishing Incident and Credential Attacks

- **Course:** CompTIA Security+ Certification (SY0-801 V8)
- **Version:** v4.0 (30 November 2026)
- **Topic 2:** Threats, Vulnerabilities, and Attacks
- **Maps to:** SY0-801 2.5 - given a scenario, analyse indicators of malicious activity across social engineering, credential and application attacks
- **Tools:** Python 3.10+, text editor, log_query.py, findings_kit.py, five synthetic logs in labs/resources/lab06, check_lab06.py

**Duration:** 45 minutes

---

> **Lab Simulator - try it first.** [42 Failed Logins, No Alert: Catching a Password Spray](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=6) (SY0-801 objective 2.5). Answer the exam-style question, press **Simulate it** to watch the trap, then **Proceed** to the fix. It runs in your browser; nothing to install.

## Goal

A 06-malicious-indicators folder whose indicator_findings.md passes every check in check_lab06.py.

## What You Will Do

Last quarter a finance clerk entered her password on a fake login page and an attacker read her mailbox for two days. You reconstruct that incident from synthetic email-gateway, SaaS sign-in and mailbox-audit logs, then turn to two other threats hidden in the same week's data: a password-spraying run and a brute-force run against the VPN, and SQL injection and directory traversal attempts against the e-commerce site. You build a chronological timeline, an indicator table using SY0-801 indicator names, and classify every finding - citing a log line for each claim.

## What You Will Build

06-malicious-indicators/indicator_findings.md: summary, timeline, IoC table, VPN and web analysis, attack classification, detections and limitations

## Prerequisites

- Labs 4-5 complete: 04-threat-landscape/threat_profile.md describes the phishing scenario you are now investigating.
- Rejoining? Copy the trainer's reference 04- and 05- folders into labs/work/northstar-security-pack/.
- Python 3.10+ runs from the repository root. The logs are local, fictional and use documentation IP ranges.
- Read labs/resources/lab06/README.md for what each log contains and its time window.

> **Rejoin path.** If a prerequisite artifact is missing, use the Rejoin Path in [the labs index](README.md), reconstruct the named checkpoint, and verify it before continuing.

> **Data note.** Use only the synthetic Northstar files supplied in labs/resources/. Every attack, scan and log exercise runs against local, deterministic practice files only - never scan, probe or test a system you are not explicitly authorised to test.

## Steps

**1. Create the Lab 6 findings skeleton and print the allowed indicator types and attack names. Every indicator you record must use one of the twelve SY0-801 indicator names, and every classification one of the 2.5 attack names, so keep this output visible while you work.**

```text
python labs/resources/lab06/findings_kit.py init
```

**2. Start where the attack started: the email gateway. Search for the lookalike domain that imitates Northstar's support desk. Note the quarantined attachment and its hash, how many finance staff received the delivered message, how old the sender domain was, and who clicked the link and when.**

```text
python labs/resources/lab06/log_query.py gateway --match northstar-support
```

**3. Follow the clerk who clicked into the SaaS sign-in log. Compare source IP, country, user agent and session ID across her sign-ins. Two SY0-801 account indicators should stand out within minutes of the click; note also that MFA was not required, and look for sign-ins at unusual hours over the next three days and for the containment action.**

```text
python labs/resources/lab06/log_query.py signin --where user=nurul.huda@northstar.example
```

**4. Search the mailbox audit log for activity from the attacker's IP address you found in the sign-in log. Read the inbox rule's conditions and actions carefully - what would it hide from the clerk? Total the messages read, find the email sent to the supplier and the attempt to delete the evidence.**

```text
python labs/resources/lab06/log_query.py mailbox --where client_ip=198.51.100.77
```

**5. Write the Incident summary (60+ words) and the Phishing timeline: at least ten rows in chronological order, times as YYYY-MM-DD HH:MM SGT, each naming its source log, from the first campaign email to the password reset and rule removal. Then fill the Indicators of compromise table with at least eight rows and six different indicator types, each with its source log.**

**6. Turn to the VPN. Count failed attempts by source address: two sources stand out for different reasons. One fails against many usernames once each; the other fails many times against one username. Decide which is password spraying and which is brute force before reading further.**

```text
python labs/resources/lab06/log_query.py vpn --where result=fail --count-by src
```

**7. For the source that tried many users, count its distinct usernames and the reasons returned. The difference between unknown_user and bad_password responses is itself a weakness - user enumeration. For the other source, find the lockout event. Write the VPN credential attacks section with both sources, the counts and what each pattern looks like.**

```text
python labs/resources/lab06/log_query.py vpn --where src=203.0.113.45 --count-by reason
```

**8. Find the web attacker by counting user agents in the web log: an automated tool announces itself in a plaintext string. Then list that source's requests and read the payloads and status codes. Most were blocked with 403, but a 500 and two 200 responses to boolean probes need follow-up. Write the Web application attacks section.**

```text
python labs/resources/lab06/log_query.py web --count-by user_agent
```

**9. Complete Attack classification with at least seven findings, each with an SY0-801 2.5 attack name and the log it came from - the phishing email, the impersonation of the clerk to the supplier, spraying, user enumeration, brute force, injection and traversal. Add at least four specific detections and a Limitations section of 40+ words.**

**10. Register the folder in the pack index. Lab 13 turns your recommended detections into SIEM rules and Lab 14 contrasts this incident with the ConveyTech intrusion, so state precisely what the findings prove and keep the claim within what the five synthetic logs actually show.**

```text
python labs/resources/lab01/pack_index.py add --lab 6 --folder 06-malicious-indicators --files "indicator_findings.md" --proves "The phishing incident, VPN spraying and brute force, and web injection attempts are reconstructed from log indicators."
```

**11. Run the checker. It recomputes the VPN counts from the log, so a guessed number fails; failure messages say what is missing, not its value. Re-query the logs rather than editing until it passes, because the habit you are building is that every claim in a finding can be reproduced from evidence.**

```text
python labs/resources/lab06/check_lab06.py
```

## Test It

Run `python labs/resources/lab06/check_lab06.py`; it must end with `RESULT: PASS - 0 failure(s)`. The checker confirms all sections with no TODO; a chronological timeline of at least ten sourced events that includes the lookalike domain, the attacker IP and first sign-in, the inbox rule, the supplier email and the containment; at least eight indicators across six SY0-801 types including hash, IP address, domain, impossible travel, concurrent sessions and account lockout; VPN analysis naming both sources with counts recomputed from the log; web analysis of the tool, injection, traversal and responses; and seven classified findings.

## Checkpoint for the Next Lab

Keep 06-malicious-indicators unchanged. Lab 13 converts your detections into alert rules and an access review, Lab 14 investigates a different incident with the same evidence discipline, and Lab 17 reports the phishing lessons to the board.

## Troubleshooting

- **'timeline is in chronological order' fails although the rows look right:** Write every time as YYYY-MM-DD HH:MM with a 24-hour clock and leading zeros; 2026-08-11 9:31 sorts after 2026-08-11 14:02 as text.
- **'every timeline source is one of the five log files' fails:** Use the file names exactly, for example saas_signin.csv or mailbox_audit, in the source column; the brief or 'analyst note' are not log sources.
- **log_query.py prints no records:** Filters combine with AND and --where needs an exact value; try --match with part of the value first, then narrow with --where. Run from the repository root.
- **'VPN analysis states how many accounts' fails:** Count distinct usernames, not attempts, for the source that tried many accounts: add --distinct user to that source's query.

## Challenge

Write the impossible-travel detection as pseudo-code: which fields from saas_signin.csv it reads, what speed threshold it uses, and how it avoids false positives from staff using a VPN service or travelling.

## Reflection

Which single control would have stopped this incident earliest in your timeline, and which indicator would have caught it if that control failed?

---

[← Lab 5](lab-05-map-northstar-s-attack-surface-and-vulnerability-types.md) · [Lab 7 →](lab-07-review-starhelp-for-ai-threats-with-a-local-deterministic-mock.md)
