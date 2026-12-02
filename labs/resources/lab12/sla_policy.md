# Northstar Vulnerability Remediation Standard (extract) - fictional

Owner: Hannah Lee (CISO). Applies to every finding from the vulnerability scanner, cloud security
posture management (CSPM) and penetration tests.

## 1. Severity inputs

- **CVSS base score** from the scanner or the penetration test report.
- **CSPM findings** have no CVSS score. Use this equivalent: critical = 9.5, high = 7.5,
  medium = 5.0, low = 2.0. CSPM findings count as exploit_available = no and known_exploited = no.
- **Penetration test findings**: a finding the testers actually exploited counts as exploit_available = yes.
- **known_exploited = yes** means the vulnerability is on a known-exploited vulnerabilities catalogue.
- **Asset criticality and exposure** come from `asset_criticality.csv`.

## 2. Priority rules (apply in order - the first rule that matches wins)

| Priority | Rule | Remediation SLA |
|---|---|---|
| P1 | known_exploited = yes AND (exposure = internet OR criticality = critical) | 7 days |
| P2 | known_exploited = yes, OR CVSS >= 9.0, OR (CVSS >= 7.0 AND exploit_available = yes), OR (CVSS >= 7.0 AND criticality = critical) | 14 days |
| P3 | CVSS >= 4.0 | 30 days |
| P4 | CVSS < 4.0 | 90 days |

The due date is `first_seen` plus the SLA in calendar days.

## 3. Remediation options

- `patch` - apply the vendor fix.
- `configure` - change a setting or remove the vulnerable component.
- `compensate` - the fix is not possible yet; reduce the risk with other controls (segmentation,
  allow listing, WAF rule, monitoring) and record them.
- `exception` - the business accepts the risk for a fixed period; needs CISO sign-off and an expiry date.
- `false-positive` - only after validation proves the finding is not real.

## 4. Verification

A finding is closed only when a validation rescan shows it is gone. For every P1 and P2 finding
record the rescan result and its rescan reference (`vuln_tool.py rescan --id ...`).

## 5. Reporting

- **Internal**: a monthly report to the CISO and CIO with counts by priority, overdue items and exceptions.
- **External**: Northstar publishes a responsible disclosure policy and is planning a bounty program.
  Reports from outside researchers are acknowledged within 3 business days and triaged like any other finding.
