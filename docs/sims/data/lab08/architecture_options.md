# Lab 8 - Architecture options for the store-pricing service

> Fictional and synthetic. Everything here is consistent with
> `labs/resources/scenario_brief.md`; where this file adds detail (costs,
> power figures, timings), that detail is invented for the exercise.

## The workload

`LEGACY01` is a Windows Server 2012 R2 server in the co-located data centre rack. It runs
the old **store-pricing application**: it reads supplier and pricing data from `ERPDB01`,
calculates store prices and promotions, and sends a **price file to the POS terminals in all
24 stores** every night. The operating system is out of support, the server has no EDR, and
the application vendor no longer exists.

| Fact | Value (synthetic unless noted) |
|---|---|
| Users | 6 pricing analysts at head office |
| Data | Supplier and pricing data - commercially sensitive (brief). No personal data, no card data |
| Normal load | One nightly price run, about 40 minutes |
| Peak season | November-December sales: up to 6 price runs a day, triggered by promotions |
| If it fails | Stores keep trading on the previous day's prices; wrong promotions cost margin |
| Maximum tolerable downtime | 48 hours |
| Recovery today | Restore LEGACY01 from BKP01 - never tested (restores untested for 14 months, brief) |
| Co-location rack power budget | 6.0 kVA, currently drawing 5.1 kVA |

## Option A - On-premises rebuild

- Two new Windows Server 2022 virtual machines on a new physical host in the co-located rack.
- A **proprietary** commercial pricing package replaces the old application (vendor support,
  closed source, annual licence).
- Cost: capex S$85,000 (host, licences, implementation) plus S$12,000 a year support.
- Power: the new host adds about 0.9 kVA, taking the rack to 6.0 of 6.0 kVA - no headroom.
- Compute: sized for peak; scaling further means buying and racking more hardware.
- Recovery: rebuild and restore from BKP01, estimated 12 hours if the backups work.
- Responsibility and ownership: Northstar owns and secures every layer from power to application.
- Data location: stays in the Singapore co-location rack.
- Usability: the IT team already runs Windows servers and knows the tooling.

## Option B - Public cloud: serverless microservices

- Rewrite as three **microservices** (price import, price calculation, price publish) running as
  **serverless** functions, with a managed database, in Northstar's existing **public cloud**
  tenancy, Singapore region.
- Deployed only through **Infrastructure as Code (IaC)** templates and the existing pipeline.
- Cost: one-off build S$60,000, then about S$2,400 a month (S$28,800 a year) at peak usage.
- Compute and scalability: scales automatically for peak season; no hardware to buy.
- Power and environmental: the provider's data centres; nothing added to the co-location rack.
- Recovery: redeploy from IaC in under an hour plus a point-in-time database restore.
- Proprietary vs open source: the provider's function runtime and event services are proprietary,
  creating some lock-in.
- Responsibility: the provider patches the platform and runtime; Northstar still owns the code,
  function permissions, secrets, data, configuration and logging.
- Usability: the team has limited serverless experience and needs training.

## Option C - Hybrid multicloud with open-source containers

- An **open-source** container platform on a small **private cloud** cluster in the co-located rack,
  with a second public cloud provider's **Malaysia** region as an active-standby site
  (**hybrid** and **multicloud**).
- Open-source pricing engine, customised in-house.
- Cost: capex S$40,000 plus about S$3,000 a month.
- Power: about 0.6 kVA added to the rack (5.7 of 6.0 kVA).
- Resilience: two providers and two locations; failover to Malaysia in about 15 minutes if maintained.
- Data sovereignty: pricing data replicas sit in Malaysia and become subject to Malaysian law as well.
- Complexity: two consoles, two identity systems, two logging pipelines and two baselines;
  nobody at Northstar has run a container platform before.

## Considered and rejected

- **Community cloud**: a retail payments community cloud offered by PayLink Asia hosts only
  card-payment workloads for its merchants. The pricing service is out of its scope.
- **Lift and shift LEGACY01 unchanged**: moving an unsupported operating system to another
  host does not remove the risk.

## Considerations to weigh (SY0-801 3.1)

Technical: Availability, Resilience, Proprietary vs open source, Usability, Responsibility,
Compute, Power requirements, Ease of recovery.

Business: Data sovereignty, Data classification, Cost, Ownership, Environmental requirements,
Scalability, Risk.
