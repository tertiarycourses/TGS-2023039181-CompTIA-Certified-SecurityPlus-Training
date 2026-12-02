# Lab 2 — Write a CAB-Ready Change Request to Segment Guest Wi-Fi

- **Course:** CompTIA Security+ Certification (SY0-801 V8)
- **Version:** v4.0 (30 November 2026)
- **Topic 1:** General Security Concepts
- **Maps to:** SY0-801 objective 1.2: demonstrate the impact of change management on security by writing a change request with ownership, stakeholders, impact analysis, test results, a maintenance window, SOPs, backout and fail forward, allow/deny list changes, technical implications, documentation updates and version control
- **Tools:** Python 3.10+, labs/resources/lab02 (cr_tool.py, check_lab02.py, CSV inputs, SOP, template), a text editor

**Duration:** 45 minutes

---

> **Lab Simulator - try it first.** [Pushed Straight to Production: Guest Wi-Fi Without a CAB](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=2) (SY0-801 objective 1.2). Answer the exam-style question, press **Simulate it** to watch the trap, then **Proceed** to the fix. It runs in your browser; nothing to install.

## Goal

A complete change_request.md that moves head office guest Wi-Fi to an isolated firewall segment and is ready for the CAB, with check_lab02.py reporting RESULT: PASS.

## What You Will Do

Guest Wi-Fi at Northstar's head office is a separate SSID but routes to the same core switch as staff networks, so an infected visitor laptop is one step from internal systems. As security lead you want it isolated, and Vikram Nair's CAB will only approve a change that is owned, tested and reversible. Using a synthetic dependency map, staging test results and a change calendar with a peak-season freeze, you write the change request: impact analysis, ordered allow and deny rules, a safe maintenance window, a rehearsed backout, fail forward and the documentation updates.

## What You Will Build

02-change-management/change_request.md in the evidence pack, with the Lab 2 row added to the pack README.md index

## Prerequisites

- Lab 1 complete, or the trainer's reference 01-controls/ copied into labs/work/northstar-security-pack/ with README.md.
- You have read 'Network and sites' and 'The people' in labs/resources/scenario_brief.md.
- You can explain the difference between a backout plan and fail forward, and between an allow list and a deny list.

> **Rejoin path.** If a prerequisite artifact is missing, use the Rejoin Path in [the labs index](README.md), reconstruct the named checkpoint, and verify it before continuing.

> **Data note.** Use only the synthetic Northstar files supplied in labs/resources/. Every attack, scan and log exercise runs against local, deterministic practice files only - never scan, probe or test a system you are not explicitly authorised to test.

## Steps

**1. Create the change request from its template. The helper copies change_request_template.md into 02-change-management/change_request.md inside the pack and never overwrites an existing file. Keep every heading exactly as written: the checker reads them. Replace every TODO before you finish, and keep the request factual: a CAB approves evidence, not intentions.**

```text
python labs/resources/lab02/cr_tool.py init
```

**2. Review the current and proposed network segments, then complete the Summary and 'Ownership and stakeholders'. Name a change owner from the brief, the requester, a version number, and at least four named stakeholders with one line each on why they care. Think about who owns the CAB, who runs the network and whose analysts will see the new deny events.**

```text
python labs/resources/lab02/cr_tool.py network
```

**3. List the dependency map and fill the Impact analysis table with one row per DEP ID: affected yes or no, plus the impact and your action. Decide from current_path whether the dependency actually crosses the guest network. Add a line 'Downtime: N minutes' stating how long guest users will be without service.**

```text
python labs/resources/lab02/cr_tool.py deps
```

**4. Write 'Technical implications' covering every SY0-801 implication: allow lists and deny lists, restricted activities (what the implementer may and may not touch), downtime, service restart, application restart, legacy applications and dependencies. Be specific: name the services that restart and say why LEGACY01 is or is not affected.**

**5. Fill the rule table in 'Allow list and deny list changes' with columns rule_id, action, source, destination, service and reason. Guests (172.16.50.0/24) need web and DNS access to the internet and nothing internal. Rules are evaluated top-down, so place the explicit denies for the head office, store and data centre ranges before any allow, and finish with a default deny.**

**6. List the staging test results and summarise every test ID under 'Test results', including the one that failed, how it was fixed and its retest. A failed test is not a reason to hide the evidence: the CAB needs to see that the problem was found before production and that the fix is now part of the implementation steps.**

```text
python labs/resources/lab02/cr_tool.py tests
```

**7. List the change calendar and choose a window under 'Maintenance window' with 'Window: <entry_id>' and 'Implementation time: N minutes'. Reject any window inside the change freeze or overlapping another approved change that touches one of your dependencies, and explain why. The implementation time plus your backout time must fit inside the window you choose.**

```text
python labs/resources/lab02/cr_tool.py windows
```

**8. Write 'Implementation steps' as at least five numbered steps that follow SOP-NET-04 in labs/resources/lab02/sop_net_04_wireless_vlan_change.md. Then write the 'Backout plan' with a clear trigger, the steps, who decides and 'Backout time: N minutes' no shorter than the staging rehearsal. Under 'Fail forward', say when fixing forward is acceptable and who makes that call.**

**9. Complete 'Documentation updates' (which diagrams and which policies or procedures change, and how configs and documents go into version control), 'Version history' (its latest version must match the Summary) and 'CAB approval' (the CAB chair, Status: Submitted or Pending CAB, and a decision date). You submit the request; you never approve your own change.**

**10. Ask an approved AI assistant to act as a sceptical CAB member. Paste only your synthetic change request. Treat its questions as prompts to check your evidence, not as facts: if it suggests a dependency or rule, confirm it against the lab files before you change anything.**

```text
You are a change advisory board member reviewing a fictional change request for a training exercise.
All data is synthetic. Review the change request below and list:
1. The three questions you would ask before approving it.
2. Any dependency, stakeholder or restart that seems to be missing.
3. Whether the backout trigger and timing are clear enough to act on at 3 a.m.
4. Any allow or deny rule whose order or scope looks risky.
Do not invent facts that are not in the document. Write 'not stated' where it is silent.
<paste your change_request.md here>
```

**11. Record Lab 2 in the pack index so README.md points reviewers to the change request. The add command replaces the row if you run it again, so it is safe to repeat after edits. Run it from the repository root, and keep the folder name exactly as shown because later labs read 02-change-management by path.**

```text
python labs/resources/lab01/pack_index.py add --lab 2 --folder 02-change-management --files "change_request.md" --proves "The guest Wi-Fi segmentation change is owned, tested, reversible and CAB-ready"
```

**12. Validate the change request. The checker runs 54 checks and names each failure without revealing the expected value. Fix every FAIL by re-reading the relevant lab file - the dependency map, the calendar, the staging results or the SOP - then re-run until it reports RESULT: PASS.**

```text
python labs/resources/lab02/check_lab02.py labs/work/northstar-security-pack/02-change-management
```

## Test It

Run `python labs/resources/lab02/check_lab02.py labs/work/northstar-security-pack/02-change-management`. It must end with RESULT: PASS - 0 failure(s) in 54 checks. That means all 13 sections are present with no TODO text; the owner, four stakeholders and the CAB chair come from the brief; every DEP ID is correctly marked affected or not; the technical implications are complete; the rule table denies every internal range before the allows and ends in a default deny; every staging test is reported; the window avoids the freeze and clashing changes and fits the work plus backout; and README.md lists Lab 2.

## Checkpoint for the Next Lab

Keep 02-change-management/change_request.md at the same path. Lab 9 designs the network zones and firewall rules for the whole estate, building on this guest segment, and the Lab 17 capstone cites this change as evidence that Northstar changes are controlled. Use the same template structure for any later change you propose.

## Troubleshooting

- **A DEP row keeps failing although you marked it:** Check the dep_id spelling and that the affected column holds only yes or no, with an impact note of at least a few words. Re-read current_path: does it actually cross the guest network?
- **The window check fails:** Compare your window with every row in change_calendar.csv, not just the freeze. An approved change on the same night that touches one of your dependencies is a clash.
- **The rule order check fails:** Rules are evaluated top-down. Move every guest deny for the 10.x ranges above the first allow rule, and keep the default deny as the last row.
- **The time-fit check fails:** Write 'Implementation time: N minutes' under Maintenance window and 'Backout time: N minutes' under Backout plan. Their sum must not exceed the window length.

## Challenge

Write a second, emergency version of this change for the case where a visitor device on guest Wi-Fi is already scanning the head office network: which process steps would you shorten, which would you never skip, and how would the CAB review it afterwards?

## Reflection

The change freeze delays this security improvement until after peak season. When is it right to accept that delay, and when would you argue for an emergency change instead?

---

[← Lab 1](lab-01-catalogue-northstar-s-security-controls-by-category-and-type.md) · [Lab 3 →](lab-03-prove-integrity-and-trust-in-the-nightly-price-file-transfer.md)
