# WebEngage — Intern, DataOps assignment

**Submitted by:** Hema Krishna
**Role:** Intern, Business Data Analyst / DataOps — WebEngage

| Part | Where |
|---|---|
| **Q1–Q3** (Google Sheets, live formulas) | Google Sheet: *WebEngage DataOps Assignment — Hema Krishna* |
| **Q4** (SQL) | [`sql/answers.sql`](sql/answers.sql) |
| **Q5** (Python + chart) | [`python/q5_churn_analysis.py`](python/q5_churn_analysis.py) |

The sheet's `Answers` tab contains **live formulas only** — no value-pasting, per the
instruction at the top of the brief. Source data sits in the `Table 1`, `Table 2` and
`Table 3` tabs of the same sheet, so every formula is auditable in place.

---

## Q1 — Customer enrichment (Table 1 & 2)

**Q1.1 Total Delivered Quantity per customer** — `SUMIF` against `vendor_deliveries`:

| customer_id | vendor_name | region | MRR | status | Total Delivered Qty | Customer Tier |
|---|---|---|---|---|---|---|
| C101 | Tech Corp | North | $1,200 | Active | 220 | Enterprise |
| C102 | Apex Logistics | West | $450 | Active | 470 | SMB |
| C103 | Nexus Retail | South | $800 | Churned | 0 | SMB |
| C104 | Horizon Health | East | $1,500 | Active | 500 | Enterprise |
| C105 | Stellar Media | North | $300 | Active | 80 | SMB |
| C106 | Omega Global | West | $2,200 | Active | 0 | Enterprise |

**Q1.2 Customer Tier** — `=IF(MRR>=1000,"Enterprise","SMB")`.

Three customers are Enterprise (C101, C104, C106) holding **$4,900 of $6,450 total MRR —
75.97%**. As a share of *active* MRR they hold $4,900 of $5,650, or **86.7%**. So half the
customer base carries three-quarters of revenue.

*Two notes on the data rather than the answer:*

- C103 and C106 have no orders in `vendor_deliveries`. Their zero is a genuine zero, not a
  broken lookup — `SUMIF` returning 0 is otherwise ambiguous between "no orders" and
  "wrong reference".
- Table 1's `vendor_name` holds the **customer's** company name (Tech Corp, Apex Logistics),
  and has **zero overlap** with the vendor set in Table 2 (Alpha Supplies, Beta Logistics,
  Gamma Paper). Any join on `vendor_name` between the two tables returns nothing. Q1.1 keys
  on `customer_id`, which is the only safe key.

## Q2 — Vendor fulfillment

Fulfillment Rate = Delivered ÷ Submitted, aggregated across all orders per vendor:

| Vendor | Submitted | Delivered | Fulfillment Rate |
|---|---|---|---|
| Gamma Paper | 500 | 500 | 100.00% |
| Alpha Supplies | 550 | 490 | 89.09% |
| Beta Logistics | 330 | 280 | 84.85% |

- **Second highest: Alpha Supplies at 89.09%**
- **Lowest: Beta Logistics at 84.85%**

**Q2.2 Why a low fulfillment rate hurts retention and MRR.** A low rate means the vendor
accepts orders it cannot fully ship. The customer absorbs the failure — they promised their
own buyers — so the damage lands on the relationship, not on the vendor. It shows up as
refunds and re-shipment cost, as support load (every short delivery becomes a ticket), and
most importantly at renewal: a customer who cannot rely on supply will not renew at the same
MRR. Beta at 84.85% means roughly one unit in six is promised and never delivered, while
Gamma delivers everything it accepts.

The exposure is quantifiable: Beta serves **C102 ($450) and C105 ($300) — $750 of $6,450
MRR, 11.6%**. C102 is also served by Alpha, so it is a diversification story rather than a
single point of failure. The cheapest fix is usually a more honest `Submitted Qty`, not more
volume: over-accepting inflates the top of the funnel while destroying the bottom. Worth
noting that `Submitted Qty` is vendor-self-reported, so the ratio is gameable in both
directions — fill rate is not the same as on-time-in-full.

## Q3 — Regional mix

| Region | Active customers | Active MRR | Revenue per active customer |
|---|---|---|---|
| North | 2 | $1,500 | $750 |
| South | 0 | $0 | — |
| East | 1 | $1,500 | $1,500 |
| West | 2 | $2,650 | $1,325 |

**Q3.2 Highest revenue per active customer: East at $1,500.**

A caveat that matters more than the answer: East's $1,500 comes from a **single** customer.
West has the highest *total* active MRR ($2,650) across two customers. East answers the
question as asked; West answers the question a business owner would actually ask. South has
no active customers — its only customer (C103) churned.

## Q4 — SQL

See [`sql/answers.sql`](sql/answers.sql). Both queries were executed against the supplied
data; expected outputs are recorded under each.

**One schema defect worth flagging:** the brief asks for `customer_name` from
`customer_subscriptions`, but the supplied table has `customer_id` and `vendor_name` — and
`vendor_name` holds the *customer's* company name. The query selects `vendor_name` aliased to
`customer_name`, so it matches both the brief and the data. A column named one thing and
meaning another is the defect most likely to break a downstream join, so it is documented
rather than silently renamed.

## Q5 — Python (Table 3)

`python/q5_churn_analysis.py` loads and cleans the 200-row dataset and plots the monthly
churn trend.

**Cleaning decisions, and why:**

- Three date columns arrive as strings with a redundant ` 0:00:00`; parsed with
  `pd.to_datetime(..., errors="coerce")` so a malformed value becomes `NaT` instead of
  crashing the run.
- `EndDate` is empty for **94** active customers. That is not missing data — it is the
  definition of active. Left as `NaT`, never imputed.
- `Status` stripped and title-cased to remove whitespace variants that would silently split
  a `value_counts()`.
- `MonthlyRevenue`, `SupportTickets`, `NPS` coerced to numeric; duplicate `CustomerID`s
  dropped (0 found).
- Churn is counted by `EndDate` month and expressed against the base **live on the first day
  of that month**, not end-of-month. Using end-of-month would count the churner in both the
  numerator and the denominator and understate the rate.

**Result:** 200 customers, 106 churned (53%), 94 active, spanning Jan 2021 → May 2025. Churn
peaks at 7 in Sep 2022, with secondary peaks of 6 in Oct 2024 and 5 in several months.

![Monthly churn trend](output/monthly_churn_trend.png)

### Three things the data says that the chart does not

1. **The extract is a closed cohort.** The last `StartDate` is 2023-06-19 while `EndDate`
   runs to 2025-05-04. No customer is acquired after mid-2023, so from that point the base
   can only shrink — 142 down to 95. The falling tail is attrition by construction, **not**
   improving retention. Reading it as "churn is improving" would be the single easiest
   mistake to make with this chart.

2. **Enterprise is the worst-churning plan, not the best.** Churn by plan: Enterprise
   **69.6%** (32/46), Basic 51.9%, Standard 48.2%, Premium 43.5%. The most expensive tier
   churns hardest, which is counterintuitive and is where I would look first. Region, by
   contrast, is flat (50–56%), so it is not a lever.

3. **`LastLogin` is unusable as an engagement signal.** All **106** churned customers have a
   `LastLogin` *after* their `EndDate` — median 820 days after. Every value in the column is
   clustered in June–July 2025, i.e. regenerated at export time. Any churn model built on it
   would learn nonsense. Similarly, Table 3's `MonthlyRevenue` tops out at $999, so the
   Q1.2 "$1,000 = Enterprise" rule can never fire on Table 3 — the two halves of this
   assignment do not share a tier definition.

## Running it

```bash
pip install -r requirements.txt
python python/q5_churn_analysis.py     # writes output/monthly_churn_trend.{png,csv}
python python/verify_answers.py        # recomputes Q1–Q3 independently
```

`verify_answers.py` is an independent pandas implementation of Q1–Q3, so the sheet's formula
results can be checked against code. Both agree.

## Files

```
sql/answers.sql                  Q4 — both queries with expected outputs
python/q5_churn_analysis.py      Q5 — cleaning + churn trend
python/verify_answers.py         independent cross-check of Q1–Q3
data/table_1_2.csv               source (Tables 1 and 2)
data/table_3.csv                 source (Table 3)
output/monthly_churn_trend.png   Q5 chart (count + rate)
output/monthly_churn_trend.csv   Q5 underlying table
```

## What I would do next with more time

Segment churn by tenure cohort (13 customers churned inside 90 days — a distinct
onboarding-failure group), test whether `SupportTickets` and `NPS` separate churners at all
(they barely do: 1.58 vs 1.74 and 4.80 vs 5.07), and rebuild the Q1 tier rule against
Table 3's actual revenue distribution instead of reusing a threshold from a different table.
