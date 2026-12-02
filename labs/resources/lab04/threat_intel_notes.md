# Threat Intelligence Notes - Northstar Retail Group (Lab 4)

> FICTIONAL training data. Every organisation, report, forum, product and number
> below is invented for the Northstar scenario. Do not search for these sources.

Ten items reached Farah Aziz's Security Operations team in October and November 2026.
Each note says where it came from, but not which category of intelligence source it is:
that is your job. Rate reliability yourself as high, medium or low.

---

## TI-01 - Advisory from the national cyber agency

- **Origin:** Public advisory issued by Singapore's (fictional) National Cyber Office, 2 October 2026.
- **Content:** Phishing kits imitating the sign-in page of a popular SaaS productivity suite are
  targeting finance and accounts-payable staff in Singapore companies. The kits run as an
  adversary-in-the-middle proxy, so they capture the session cookie after a user completes MFA.
  Lures use lookalike domains and "mailbox storage full" or "re-validate your account" wording.
- **Recommended action:** enforce phishing-resistant MFA, alert on new inbox rules, verify all
  bank-detail changes by phone.

## TI-02 - Retail sector sharing-group bulletin

- **Origin:** Weekly members-only bulletin from Retail-ISAC Asia, of which Northstar is a member, 16 October 2026.
- **Content:** A card-skimming crew is injecting malicious JavaScript into e-commerce checkout pages
  by compromising third-party scripts (chat widgets, analytics). Activity peaks in November and
  December. Two member retailers in the region found skimmer code that had run for six weeks.
- **Indicators supplied:** 3 domains, 2 script hashes (shared with members only).

## TI-03 - Commercial threat research report

- **Origin:** Paid subscription report from EdgeShield Labs, a security vendor, 21 October 2026.
- **Content:** A ransomware affiliate group gains initial access through VPN appliances, using
  either an unpatched authentication-bypass flaw or credentials bought from brokers, then moves
  laterally with PowerShell, WMI and remote administration tools already on the network. It
  steals data before encrypting and threatens to publish it. Recent victims include logistics
  and retail companies in South-East Asia. The group is well funded and runs a negotiation team.

## TI-04 - Listing found on a criminal forum

- **Origin:** Alert from DarkWatch, a monitoring service that watches criminal forums and paste sites, 28 October 2026.
- **Content:** A seller offers "persistent VPN access to the customers of a Singapore conveyor
  and warehouse-automation integrator", with "shared vendor credentials, never rotated". No
  company is named. Asking price: the equivalent of S$4,000.

## TI-05 - Email gateway quarantine summary

- **Origin:** Northstar's own email security gateway monthly report for October 2026.
- **Content:** 1,840 phishing emails quarantined. 38% used parcel-delivery lures, 22% invoice or
  payment lures, 11 emails carried a QR code inside a PDF attachment, and 4 carried macro-enabled
  Office invoices. Finance and procurement mailboxes received 3 times the company average.

## TI-06 - News report

- **Origin:** Article on a public regional news website, 3 November 2026.
- **Content:** An online activist group calling itself "Fair Deal Collective" announced on social media
  that it will "take down" the websites of electronics retailers it accuses of price-gouging
  during the year-end sales. Previous campaigns used rented DDoS services and website defacement.

## TI-07 - Public code repository search

- **Origin:** A Northstar developer searched a public code-hosting site for the company's domain name, 6 November 2026.
- **Content:** A public fork of an old Northstar shop theme contains a configuration file with a
  test API key for the payment gateway sandbox. The fork's owner is a former agency contractor.

## TI-08 - HR exit-interview summary

- **Origin:** Summary shared by Siti Rahman's HR team, 9 November 2026 (no personal details included).
- **Content:** A store IT technician made redundant in September said he was "owed far more" and
  knew "how weak the store systems are". His directory account was disabled 9 days after his last
  day; his store VPN token was returned but its account was not checked.

## TI-09 - Industrial control systems advisory

- **Origin:** Public advisory from the (fictional) National Cyber Office's industrial control systems team, 12 November 2026.
- **Content:** Opportunistic attackers are scanning for programmable logic controllers and their
  gateways reachable through remote-access services, and halting them with publicly available
  tools. Most victims had default or shared credentials. Physical safety incidents were reported
  at two overseas sites.

## TI-10 - Community blocklist feed

- **Origin:** A free, community-maintained feed of malicious IP addresses and domains, updated hourly, consumed by the SIEM since September 2026.
- **Content:** About 2,400 indicators. In October, 31 indicators matched Northstar firewall logs;
  27 of those were IP addresses belonging to a large cloud provider and were removed from the feed
  within a week as false positives. Entries carry no confidence rating and no expiry date.
