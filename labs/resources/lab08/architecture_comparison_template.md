# Lab 8 - Architecture comparison: replacing LEGACY01

> Fictional scenario. Sources: labs/resources/scenario_brief.md,
> labs/resources/lab08/architecture_options.md and the output of iac_drift.py.
> Guidance sits in <!-- comments --> (the checker ignores them). Replace every TODO. Keep every heading and the table header row exactly as they are.

## Workload and constraints

<!-- In 40+ words, describe the workload LEGACY01 runs, the data it handles and its
classification, its peak-season demand, its maximum tolerable downtime and why it must move. -->
TODO


## Architecture models

<!-- One short paragraph each for Option A, Option B and Option C, naming the model
(on-premises, public cloud, private cloud, hybrid, multicloud, serverless, microservices, IaC)
and its main security implication. Add one line on why the community cloud was rejected. -->
TODO


## Weighted comparison

Weights and scores are whole numbers from 1 (low) to 5 (high). Set every weight BEFORE you
score, and use at least three different weights. A higher score always means better for Northstar
(for Cost, 5 = cheapest; for Risk, 5 = lowest risk). The rationale cites the fact you relied on.

| consideration | type | weight | option_a | option_b | option_c | rationale |
|---|---|---|---|---|---|---|
| Availability | technical | TODO | TODO | TODO | TODO | TODO |
| Resilience | technical | TODO | TODO | TODO | TODO | TODO |
| Proprietary vs open source | technical | TODO | TODO | TODO | TODO | TODO |
| Usability | technical | TODO | TODO | TODO | TODO | TODO |
| Responsibility | technical | TODO | TODO | TODO | TODO | TODO |
| Compute | technical | TODO | TODO | TODO | TODO | TODO |
| Power requirements | technical | TODO | TODO | TODO | TODO | TODO |
| Ease of recovery | technical | TODO | TODO | TODO | TODO | TODO |
| Data sovereignty | business | TODO | TODO | TODO | TODO | TODO |
| Data classification | business | TODO | TODO | TODO | TODO | TODO |
| Cost | business | TODO | TODO | TODO | TODO | TODO |
| Ownership | business | TODO | TODO | TODO | TODO | TODO |
| Environmental requirements | business | TODO | TODO | TODO | TODO | TODO |
| Scalability | business | TODO | TODO | TODO | TODO | TODO |
| Risk | business | TODO | TODO | TODO | TODO | TODO |

## Recommendation

Recommended option: TODO (write Option A, Option B or Option C)

<!-- 60+ words. Quote the weighted totals from score_options.py, explain the deciding
considerations and name the residual risk you accept. If you recommend an option that is NOT
the highest total, add a line starting 'Deviation:' that explains why in 15+ words. -->
TODO


## Responsibility

<!-- 40+ words. For the recommended option, what does the provider secure and what does
Northstar still own (code, identities, secrets, data, configuration, logging, recovery)? -->
TODO


## OT and segmentation

<!-- 60+ words on the warehouse conveyor PLCs managed by ConveyTech. Compare an air gap,
physical segmentation and logical segmentation for them, then end with one line that starts
'Decision:'. -->
TODO


## IaC drift findings

<!-- Run iac_drift.py and write one bullet per drift ID (- DR-01: ...). For each, say what
changed, why it matters (attack surface, logging, immutability, data sovereignty...) and the fix. -->
TODO
