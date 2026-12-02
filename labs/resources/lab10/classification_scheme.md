# Lab 10 - Northstar data classification scheme and register vocabulary

> Fictional. Northstar is a commercial retailer, so it uses a commercial scheme.

## Classification labels (sensitivity)

| Label | Meaning at Northstar | Examples of handling |
|---|---|---|
| Public | Approved for anyone; disclosure causes no harm | No restriction; integrity still matters |
| Sensitive | Internal information; limited harm if exposed | Staff only; no posting outside Northstar |
| Confidential | Significant harm to people or the business if exposed | Need-to-know access, encryption at rest and in transit |
| Restricted | Severe harm; regulated or highly damaging data | Named roles only, encryption, masking, logging of access |

**Critical** is recorded separately (`critical` = yes/no): data whose loss or unavailability
would stop a business service, whatever its sensitivity.

Secret and Top secret are government and military labels. Northstar does not use them.

A data set takes the label of the **most sensitive data it contains**. Copies (exports,
test databases, backups) inherit the label of their source.

## Register columns and allowed values (data_classification.csv)

| Column | Allowed values |
|---|---|
| dataset_id, dataset | Keep as given (DS-01 to DS-09) |
| data_type | `structured` or `unstructured` |
| classification | `Public`, `Sensitive`, `Confidential`, `Restricted` |
| critical | `yes` or `no` |
| states | `'; '`-separated list from `at-rest`, `in-transit`, `in-use` |
| protection_methods | `'; '`-separated list from `encryption`, `hashing`, `tokenization`, `masking`, `filtering`, `deidentification`, `obfuscation`, `data-transpose` |
| owner | The accountable business role from the brief's people table (role title), or `OWNER_TO_CONFIRM` |
| custodian | Who operates the controls day to day (a role or a vendor) - not the same as the owner |
| compliance | `'; '`-separated list from `standards`, `personal-information`, `health`, `financial`, `child-minor`, `intellectual-property`, `legal`, `none` (`none` stands alone) |
| retention | How long it is kept, with a number (for example `30 days`, `7 years`) or `until ...` |
| disposal | How it is destroyed at end of life (for example `crypto-erase`, `secure overwrite`, `shred`) |

Role titles in the brief: CISO, CIO, IT Infrastructure Manager, Security Operations Lead,
E-commerce Product Owner, Warehouse Operations Manager, Data Protection Officer (DPO),
Head of Procurement, Head of Internal Audit, HR Director.
