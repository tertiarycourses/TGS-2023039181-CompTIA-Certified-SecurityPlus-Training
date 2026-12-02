# Lab 9 - Northstar segmentation policy (target design)

> Fictional. Approved in principle by Hannah Lee (CISO) and Vikram Nair (CIO) for the
> target network design. Your `firewall_rules.csv` must satisfy every statement below
> AND allow every flow in `flow_requirements.csv`. The checker replays the required
> flows and a hidden set of forbidden flows derived from these statements.

## How the firewall evaluates rules

- Rules are read **top to bottom**. The **first rule that matches** a flow decides it
  (allow or deny); later rules are never consulted for that flow.
- A rule matches when its source zone, destination zone and service each equal the flow's,
  or the rule field is `any`.
- If **no rule matches, the flow is denied** (implicit deny). Northstar still ends the rule set
  with an explicit `deny any any any` rule so that denied traffic is logged.

## Policy statements

- **P1 Guest Wi-Fi**: guests reach the internet only, for web (tcp/80, tcp/443) and DNS (udp/53).
  Guest Wi-Fi never reaches any Northstar zone.
- **P2 POS**: POS terminals talk only to PayLink Asia (tcp/443) and to the store-pricing service
  in the data centre (tcp/8443). No zone may open a connection to POS.
- **P3 Store devices**: the store PC and CCTV reach only the data centre services they need
  (ERP web on tcp/443, DNS on udp/53). They never reach POS.
- **P4 Warehouse OT**: OT talks only to the WMS01 API (tcp/8443). The only inbound path is
  vendor maintenance on the PLC protocol (tcp/44818). OT never talks to the internet.
- **P5 Vendor VPN**: vendor sessions reach the warehouse PLC protocol port only - never the
  data centre, POS, head office or management.
- **P6 Administration**: admin protocols (SSH tcp/22, RDP tcp/3389) into the data centre are
  accepted only from the MGMT out-of-band network.
- **P7 Internet inbound**: the internet reaches only the cloud DMZ, on HTTPS (tcp/443).
- **P8 Cloud to data centre**: the cloud DMZ never opens connections into the data centre;
  the ERP pushes updates outward instead.
- **P9 Head office staff**: staff reach data centre business services (tcp/443, tcp/445) and the
  internet on HTTPS only. Staff never reach OT, POS or admin ports.
- **P10 Data centre outbound**: data centre servers reach the internet on HTTPS only, for updates.
- **P11 Rule hygiene**: every allow rule names a specific service (never `any`); no allow rule
  uses `any` as both source and destination; every rule can be reached (no rule is fully
  shadowed by an earlier one); every rule has a justification; the last rule is
  `deny,any,any,any`.
