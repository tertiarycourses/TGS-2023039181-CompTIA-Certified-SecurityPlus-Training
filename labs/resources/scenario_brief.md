# Scenario Brief - Northstar Retail Group

> All names, systems, addresses, data and events in this brief are **fictional**. Every
> lab in this course works on this one scenario, and every file you produce goes into
> one evidence pack: `labs/work/northstar-security-pack/`.

## The organisation

**Northstar Retail Group Pte Ltd** ("Northstar") is a Singapore-headquartered retailer of
home electronics and household goods, with about 900 staff, **24 stores** in Singapore
and Malaysia, one **distribution warehouse** in Tuas, an **e-commerce website**
(shop.northstar.example) and the **StarRewards** mobile loyalty app.

Northstar accepts card payments in stores and online, so it must comply with
**PCI DSS**. It processes customer and employee personal data under Singapore's
**PDPA** and Malaysia's **PDPA 2010**. Revenue is about S$380 million a year; the
e-commerce site takes about 30% of it, and peak season (the November-December sales)
brings about 3x normal traffic.

Last quarter Northstar suffered a **credential-phishing incident**: a finance clerk
entered her password on a fake login page, and an attacker read her mailbox for two
days before a supplier queried a changed bank account. No money was lost. The board
has asked for one thing: **show us our security posture, and show us it is improving.**
You have been brought in as the security lead to build that evidence.

## The people

| Role | Name | What they care about |
|---|---|---|
| Chief Information Security Officer (CISO) | Hannah Lee | Accountable for the security programme; reports to the Board Audit & Risk Committee |
| Chief Information Officer (CIO) | Vikram Nair | Owns IT delivery, budget and the change advisory board (CAB) |
| IT Infrastructure Manager | Jason Tan | Network, servers, cloud tenancy, backups |
| Security Operations Lead | Farah Aziz | SIEM, alert triage, incident response; leads a team of four analysts |
| E-commerce Product Owner | Daniel Wong | Business owner of the website and the StarRewards app |
| Warehouse Operations Manager | Kumar Selvam | Warehouse management system, conveyors and handheld scanners |
| Data Protection Officer (DPO) | Mei Ling Goh | PDPA compliance, data subject requests, breach notification |
| Head of Procurement | Rachel Ong | Vendor contracts and third-party due diligence |
| Head of Internal Audit | Ahmad Ismail | Independent assurance to the Board Audit & Risk Committee |
| HR Director | Siti Rahman | Onboarding, offboarding, training records |

Where this brief names no owner for something, write `OWNER_TO_CONFIRM` rather than guessing.

## The estate

### Network and sites
- **Head office** (Singapore): about 350 staff on a flat office network `10.10.0.0/16`. Staff
  Wi-Fi and guest Wi-Fi are separate SSIDs, but guest Wi-Fi currently routes to the same core switch.
- **Stores** (24): each store has point-of-sale (POS) terminals, a store PC and CCTV on one
  store VLAN, connected to head office over a site-to-site VPN. POS terminals send card
  transactions to the payment processor **PayLink Asia**.
- **Warehouse** (Tuas): a warehouse management system (WMS) server, 60 Wi-Fi handheld
  scanners, and conveyor controllers (programmable logic controllers, PLCs) managed by the
  integrator **ConveyTech Automation**, who connect remotely through a vendor VPN account.
- **Data centre** (co-located rack): domain controllers (`DC01`, `DC02`), a file server
  (`FS01`), the ERP database server (`ERPDB01`, Windows Server 2016), the WMS server
  (`WMS01`), the backup server (`BKP01`) and a legacy Windows Server 2012 R2 server
  (`LEGACY01`) that still runs an old store-pricing application.
- **Perimeter**: one next-generation firewall cluster at the data centre, a web application
  firewall (WAF) in front of the e-commerce site, and an email security gateway.

### Cloud and SaaS (hybrid estate)
- The **e-commerce website** and **StarRewards API** run in a public cloud (IaaS + managed
  containers + a managed database) in a dedicated Northstar tenancy. Infrastructure is
  defined in infrastructure-as-code templates, but some changes are still made by hand in the console.
- Staff email, files and chat use a **SaaS productivity suite**. Single sign-on (SSO) is in
  place for the suite only; MFA is enforced for administrators but **not yet for all staff**.
- **StarHelp** is a customer-service **AI chat assistant** on the website and app. It uses a
  hosted large language model from the provider **Lumen AI**, retrieves answers from product
  manuals and FAQs, and can call a read-only `order_status` API for logged-in customers.
  Staff also use public AI chatbots for drafting work, without an approved-use policy.

### Data
| Data set | Where it lives | Notes |
|---|---|---|
| Cardholder data | POS terminals, PayLink Asia | Northstar does not store full card numbers; tokens only |
| Customer accounts (about 1.2 million) | Cloud managed database | Names, emails, phone numbers, addresses, order history, loyalty points |
| Employee records | HR SaaS, FS01 | Includes NRIC numbers, salaries and bank details |
| Supplier and pricing data | ERPDB01 | Commercially sensitive |
| CCTV footage | Store recorders | Kept 30 days |
| Backups | BKP01 + a cloud storage bucket | Nightly; restores have not been tested in 14 months |

### Third parties
| Vendor | Service | Access |
|---|---|---|
| PayLink Asia | Card payment processing | Receives card data from POS and the website payment page |
| ConveyTech Automation | Warehouse conveyor PLCs | Persistent vendor VPN account with a shared password |
| Lumen AI | Hosted LLM for StarHelp | Receives customer chat text |
| SwiftShip Couriers | Last-mile delivery | API access to order addresses |
| ManagedSOC Partners | Out-of-hours alert monitoring | Read access to the SIEM |

### Security operations
- A **SIEM** collects firewall, domain controller, VPN and email gateway logs. Cloud, WAF and
  POS logs are **not yet** onboarded. Endpoint detection and response (EDR) covers laptops and
  servers but not POS terminals or `LEGACY01`.
- A vulnerability scanner runs monthly against the data centre; the cloud estate is scanned ad hoc.
- There is an incident response plan from 2023 that has never been exercised.

## The rules this course runs on

1. **Synthetic data only.** Everything in `labs/resources/` is fictional. Never paste real
   customer, employee or production data into a lab or an AI tool.
2. **Authorised targets only.** Every scan, attack and log exercise runs against local practice
   files supplied with the course. Never scan or probe a system you are not explicitly authorised to test.
3. **Evidence, not opinion.** Every claim in the pack names its source: this brief, a resource
   file, an earlier lab folder, or an SY0-801 objective.
4. **One pack.** Each lab writes one numbered folder in `labs/work/northstar-security-pack/`
   and adds a row to the pack's `README.md` index with `labs/resources/lab01/pack_index.py add`.
