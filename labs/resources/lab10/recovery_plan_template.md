# Lab 10 - Recovery plan

> Fictional scenario. Sources: labs/resources/scenario_brief.md and labs/resources/lab10/
> (business_impact.csv, backup_job_report.csv, backup_report.py output).
> Guidance sits in <!-- comments --> (the checker ignores them). Replace every TODO. Keep every heading and both table header rows exactly as they are.

## Recovery targets

tier is 1, 2 or 3. rto_hours must be shorter than the service's maximum tolerable downtime and
rpo_hours no longer than its maximum tolerable data loss (business_impact.csv). Numbers only.

| service_id | service | tier | rto_hours | rpo_hours | justification |
|---|---|---|---|---|---|
| SVC-01 | E-commerce website and StarRewards API | TODO | TODO | TODO | TODO |
| SVC-02 | Store card payments | TODO | TODO | TODO | TODO |
| SVC-03 | ERP (finance and procurement) | TODO | TODO | TODO | TODO |
| SVC-04 | Warehouse management | TODO | TODO | TODO | TODO |
| SVC-05 | Store pricing | TODO | TODO | TODO | TODO |
| SVC-06 | Identity and authentication | TODO | TODO | TODO | TODO |
| SVC-07 | File services | TODO | TODO | TODO | TODO |

## Backup strategy

<!-- 60+ words. Backup scope (which systems, including any missing today), frequency against
each RPO, retention, the 3-2-1 rule, an offsite copy and immutability for Northstar. -->
TODO


## Gap findings

<!-- Run backup_report.py and write one bullet per gap ID (- BG-01: ...) with the action
you will take and the owner (a role or name from the brief, or OWNER_TO_CONFIRM). -->
TODO


## Restore test plan

test_type is one of: restoration, failover, simulation, parallel-processing.
success_criteria must be measurable (contain a number, such as a time or a record count).

| test_id | system | test_type | frequency | success_criteria | owner |
|---|---|---|---|---|---|
| RT-01 | TODO | TODO | TODO | TODO | TODO |

## Site and redundancy

<!-- 60+ words. Which recovery site type (hot, warm or cold) fits which services and why;
power (UPS, generator, redundant power supplies); load balancing, clustering or autoscaling
for peak season. -->
TODO


## Metrics and capacity

<!-- 40+ words. How you will measure MTTR and MTBF, and the capacity planning needed
(people, technology, infrastructure) to recover within the RTOs. -->
TODO
