# Lab 9 - Segmentation design

> Fictional scenario. Sources: labs/resources/scenario_brief.md, labs/resources/lab09/
> (zones.csv, flow_requirements.csv, segmentation_policy.md) and your firewall_rules.csv.
> Guidance sits in <!-- comments --> (the checker ignores them). Replace every TODO. Keep every heading. Each section needs 40+ words.

## Zones and trust levels

<!-- List all eleven zones from zones.csv with their trust level and what lives there,
and say what changes from today's flat design (guest Wi-Fi, store VLAN, head office). -->
TODO


## Device placement

<!-- Where do the firewall cluster, the WAF, IDS/IPS sensors, the jump hosts and the
out-of-band management network sit, and which flows must pass each one? -->
TODO


## Zero Trust and secure access

<!-- How do user authentication (MFA, SSO), device management (inventory and health)
and application access control apply to staff and remote users? Where would SSE or ZTNA help?
Cover the store site-to-site VPN tunnels and secure file transfer of price files. -->
TODO


## Vendor access

<!-- Replace ConveyTech's persistent vendor VPN account and shared password. Which rule
limits the vendor, and what identity and time controls apply? -->
TODO


## Failure modes

<!-- For the POS segment, the data centre firewall cluster and the e-commerce path,
choose fail-open or fail-closed and justify each choice. -->
TODO


## Identity management

<!-- Where do gMSAs, least privilege access accounts and reviews against privilege creep
apply at Northstar? -->
TODO
