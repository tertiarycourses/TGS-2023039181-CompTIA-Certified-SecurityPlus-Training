# Northstar risk scoring scale and risk appetite statement (synthetic)

> Fictional scenario. Approved for training use only. Scores use likelihood x impact, each 1-5.

## Likelihood (1-5)

| Score | Label | Meaning |
|---|---|---|
| 1 | Rare | Not expected in the next 5 years |
| 2 | Unlikely | Could happen once in 3-5 years |
| 3 | Possible | Could happen once in 1-3 years |
| 4 | Likely | Expected about once a year |
| 5 | Almost certain | Expected several times a year, or already happening |

An event that has already happened at Northstar in the last 12 months scores at least 3.

## Impact (1-5)

| Score | Label | Financial | Customers and compliance |
|---|---|---|---|
| 1 | Minimal | Under S$10,000 | No customer impact |
| 2 | Minor | S$10,000-S$100,000 | Small number of customers inconvenienced |
| 3 | Moderate | S$100,000-S$1 million | Service degraded for hours; internal policy breach |
| 4 | Major | S$1 million-S$5 million | Personal data of many customers exposed; notifiable breach; PCI DSS non-compliance |
| 5 | Severe | Over S$5 million | Loss of ability to accept cards or trade online for days; regulator enforcement |

## Risk appetite (approved by the Board Audit & Risk Committee)

- Score 1-8 (Low): within appetite. The risk owner may formally **accept** the risk (residual = inherent) and review it annually.
- Score 9-14 (Medium): above appetite. Treat it (mitigate, transfer or avoid) or escalate to the CISO, Hannah Lee, with a treatment plan and review date within 6 months.
- Score 15-25 (High): well above appetite. Must be treated; acceptance is **not** permitted. Report to the Board Audit & Risk Committee until the residual score is 14 or below.
- Regardless of score, Northstar does not accept risks that would breach PCI DSS or the PDPA.

## Treatment vocabulary used in risk_register.csv

mitigate | transfer | avoid | accept

## Categories used in risk_register.csv

operational | technical | compliance | financial | strategic | third-party
