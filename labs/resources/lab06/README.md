# Lab 6 resources - synthetic Northstar logs

> FICTIONAL training data. Every person, account, domain, IP address and event is invented.
> IP addresses come from the documentation ranges 192.0.2.0/24, 198.51.100.0/24 and 203.0.113.0/24,
> and every domain ends in `.example`. Times are Singapore time (SGT, +08:00).

| File | What it is | Window |
|---|---|---|
| `email_gateway.log` | Email security gateway: inbound/outbound delivery, quarantine and URL click events (key=value) | 10-15 Aug 2026 |
| `saas_signin.csv` | SaaS productivity suite sign-in log: user, source IP, geolocation, result, MFA, session ID | 10-15 Aug 2026 |
| `mailbox_audit.json` | SaaS mailbox audit: inbox-rule changes, mail access counts, sends and deletions | 10-15 Aug 2026 |
| `vpn_auth.log` | VPN gateway (vpngw01) authentication and lockout events (key=value) | 10-23 Aug 2026 |
| `web_access.log` | shop.northstar.example web server access log (combined log format) | 22 Aug 2026 afternoon |

Context from the scenario brief: last quarter a finance clerk entered her password on a fake login page,
an attacker read her mailbox for two days, and a supplier then queried a changed bank account.
MFA is enforced for administrators only.

Query the logs with `python labs/resources/lab06/log_query.py SOURCE ...` (run with `-h` for examples).
Every statement in your findings must cite the log file it came from.
