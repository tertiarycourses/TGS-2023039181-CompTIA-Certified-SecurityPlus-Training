# Lab 9 — Simulate Zone Firewall Rules and Design Segmentation

- **Course:** CompTIA Security+ Certification (SY0-801 V8)
- **Version:** v4.0 (30 November 2026)
- **Topic 3:** Security Architecture
- **Maps to:** SY0-801 3.2: manage the security architecture - security zones, device placement, attack surface, Zero Trust, secure remote and vendor access, failure modes and identity management
- **Tools:** Python 3.10+, labs/resources/lab09 (zones.csv, flow_requirements.csv, segmentation_policy.md, fw_sim.py, check_lab09.py)

**Duration:** 45 minutes

---

> **Lab Simulator - try it first.** [Guest Wi-Fi Can Reach the Tills: Zones and Implicit Deny](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=9) (SY0-801 objective 3.2). Answer the exam-style question, press **Simulate it** to watch the trap, then **Proceed** to the fix. It runs in your browser; nothing to install.

## Goal

A validated firewall_rules.csv that allows all 18 required flows and denies every forbidden flow under first-match, implicit-deny evaluation, plus a segmentation_design.md, with check_lab09.py reporting RESULT: PASS.

## What You Will Do

Northstar's network is flat: guest Wi-Fi reaches the core switch, POS terminals share a VLAN with the store PC and CCTV, and ConveyTech's shared vendor account can go anywhere. You replay today's rules in a firewall simulator to see the leaks, then write a zone rule set for POS, store, guest Wi-Fi, head office, warehouse OT, data centre, cloud DMZ, vendor VPN and management. The checker replays every required business flow and a hidden set of forbidden flows with first-match ordering and implicit deny. A short design records placement, Zero Trust, vendor access, failure modes and identity.

## What You Will Build

09-network-security/ containing firewall_rules.csv (zone rule set ending in a logged default deny) and segmentation_design.md (zones, placement, Zero Trust, vendor access, failure modes, identity)

## Prerequisites

- Lab 8 complete, or the trainer's reference 08-architecture-models/ copied into the pack (its OT decision is used here).
- Topic 3 teaching on 3.2: device placement, security zones, Zero Trust, secure access, failure modes and gMSAs.
- A text editor that saves plain UTF-8 CSV with commas as the separator.

> **Rejoin path.** If a prerequisite artifact is missing, use the Rejoin Path in [the labs index](README.md), reconstruct the named checkpoint, and verify it before continuing.

> **Data note.** Use only the synthetic Northstar files supplied in labs/resources/. Every attack, scan and log exercise runs against local, deterministic practice files only - never scan, probe or test a system you are not explicitly authorised to test.

## Steps

**1. From the repository root, create the Lab 9 folder. The script copies two working files: firewall_rules.csv, which already holds the header and the final default-deny rule R99, and segmentation_design.md with six headings. It never overwrites an existing file, so it is safe to re-run if you are interrupted.**

```text
python labs/resources/lab09/check_lab09.py --init
```

**2. Before writing anything, see what today's flat network allows. current_rules.csv approximates Northstar's current rule base. Replay it: note which required flows are missing, which sample probes LEAK and which rule allowed them, and why rule C10 can never fire - C02 already allowed all guest traffic, and the first matching rule always wins.**

```text
python labs/resources/lab09/fw_sim.py --rules labs/resources/lab09/current_rules.csv
```

**3. Read zones.csv, flow_requirements.csv and segmentation_policy.md in labs/resources/lab09. The policy explains how the firewall evaluates rules and lists statements P1 to P11. Note two design changes from the brief: POS terminals move off the shared store VLAN into their own zone, and administrators use a new out-of-band management zone, MGMT.**

**4. In your firewall_rules.csv add one allow rule above R99 for each required flow RF-01 to RF-18. Use the exact zone names, one service per rule written like tcp/443 or udp/53, and a justification that cites the flow ID. Never use any as the service of an allow rule: least privilege applies to firewall rules as much as to accounts.**

**5. Decide on ordering and explicit denies. A logged deny for vendor sessions towards the data centre, placed above the allow rules, documents intent and shows up in the SIEM. Remember that a broad rule placed above a narrow one makes the narrow rule unreachable, and the checker fails shadowed rules. Keep R99 deny,any,any,any as the last line.**

**6. Replay your rule set. Every required flow should show ok and ALLOW, every sample probe ok and DENY, and the rule hygiene list should be clean. The probes are only a sample: the checker replays a larger hidden set of forbidden flows derived from P1 to P11, so read each policy statement again rather than tuning to the probes.**

```text
python labs/resources/lab09/fw_sim.py --rules labs/work/northstar-security-pack/09-network-security/firewall_rules.csv
```

**7. Test flows the policy forbids but the probes do not cover, one at a time. Try vendor access to the WMS01 API, head office RDP to the data centre, guest DNS to the domain controllers and cloud DMZ connections into the data centre. Each should be DENY; if one is ALLOW, the output names the rule to fix.**

```text
python labs/resources/lab09/fw_sim.py --rules labs/work/northstar-security-pack/09-network-security/firewall_rules.csv --src VENDOR_VPN --dst DATA_CENTRE --service tcp/8443
```

**8. In segmentation_design.md complete '## Zones and trust levels' for all eleven zones, saying what changes from today's flat design, and '## Device placement': where the firewall cluster, the WAF, IDS or IPS sensors, the jump hosts and the out-of-band management network sit, and which flows must pass through each one. Write at least 40 words per section.**

**9. Complete the other four sections. Zero Trust and secure access: MFA, device inventory and health, SSE or ZTNA, the store VPN tunnels and SFTP for price files. Vendor access: replace ConveyTech's shared account with named MFA accounts. Failure modes: fail-open or fail-closed per device, with reasons. Identity management: gMSAs, least privilege access accounts and reviews against privilege creep.**

**10. Record Lab 9 in the pack index so that the security operations labs and the capstone can find your zones and rules. Run the command from the repository root; the folder name is relative to the pack. The script adds or replaces the Lab 9 row in README.md and refuses to run if the folder does not exist.**

```text
python labs/resources/lab01/pack_index.py add --lab 9 --folder 09-network-security --files "firewall_rules.csv; segmentation_design.md" --proves "Zone firewall rules allow every required flow and deny forbidden flows, and the segmentation design covers Zero Trust, vendor access and failure modes"
```

**11. Validate the folder. The checker runs 83 checks: rule hygiene, all 18 required flows, 30 forbidden flows and the design sections. Failures name the flow or section, never the rule you should write. Fix every FAIL and re-run until it reports RESULT: PASS.**

```text
python labs/resources/lab09/check_lab09.py labs/work/northstar-security-pack/09-network-security
```

## Test It

Run `python labs/resources/lab09/check_lab09.py labs/work/northstar-security-pack/09-network-security`. It must end with RESULT: PASS - 0 failure(s) in 83 checks. That means the rule file has the exact header, valid zones and services, a justification on every rule, no allow rule with service any, no any-to-any allow, no shadowed rule and a final deny,any,any,any; all 18 required flows are allowed and all 30 forbidden flows are denied under first-match, implicit-deny evaluation; and segmentation_design.md has six complete sections covering all eleven zones, placement, Zero Trust, vendor access, failure modes and identity.

## Checkpoint for the Next Lab

Keep 09-network-security/ at the same path. The security operations labs build on these zones, and Lab 14 investigates a ConveyTech vendor VPN session that tries to reach WMS01 - exactly the flow your rule set denies and logs.

## Troubleshooting

- **A required flow is DENY although you wrote a rule for it:** Check spelling and case of the zone names against zones.csv and the service format (tcp/8443, not 8443). Also check that an earlier deny rule does not match the flow first.
- **'every rule is reachable' fails:** An earlier, broader rule matches everything the named rule matches. Delete the redundant rule or move the narrow rule above the broad one.
- **A forbidden flow is allowed by a rule that looks correct:** A source or destination of any is wider than it looks. Replace any with the specific zone, or place a specific deny above the broad allow.
- **The header or zone checks fail after editing in a spreadsheet:** Save as plain CSV with commas, no extra columns and no quotes around zone names. Re-copy the header from labs/resources/lab09/firewall_rules_template.csv.

## Challenge

Add a SCAN zone that separates the 60 handheld scanners from the conveyor PLCs, rewrite RF-11 as two flows, and show with fw_sim.py that a compromised scanner can no longer reach the PLC protocol port.

## Reflection

Which single rule in today's current_rules.csv would have done the most damage in the ConveyTech scenario, and how would you have noticed it without a simulator?

---

[← Lab 8](lab-08-compare-architecture-models-for-replacing-legacy01.md) · [Lab 10 →](lab-10-classify-data-and-plan-resilient-tested-recovery.md)
