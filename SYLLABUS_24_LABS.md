# From checkout to close / 24 SQL labs

**ReconSQL Lab** · E-Commerce Revenue Reconciliation · Individual edition planned at **US$39** for all 24 labs. This free kit includes the first three. Labs 04-24 are a curriculum preview.

You already know how to write a join. Now you need to decide what one row represents, how to define a cutoff and which differences deserve investigation. Each lab ends with a query result you could explain to another analyst.

## Skills at a glance

| Labs | Business question | SQL practice | Deliverable |
|---|---|---|---|
| 01-04 | Which orders are wrong? | UNION ALL, CTEs, outer joins, grain checks | Order exception file |
| 05-08 | What happened after checkout? | Conditional sums, windows, event sequencing | Refund and dispute histories |
| 09-12 | What changed during conversion? | Integer arithmetic, ranking, allocation | FX and discount bridge |
| 13-16 | Did the money arrive? | Batch joins, anti-joins, as-of logic | Cash-in-transit schedule |
| 17-20 | What belongs in this period? | Recursive dates, interval overlaps, rollforwards | Deferred revenue schedule |
| 21-24 | Can we rerun the close? | Snapshot keys, assertions, exception routing | Monthly close package |

## 01-04 / Prove the sales number

| Lab | Assignment | What a passing result proves |
|---|---|---|
| [01](labs/sample_01/README.md) · The $160 join | Rebuild December USD merchandise sales from signed events. | Both $45 lines survive and each refund counts once. |
| [02](labs/sample_02/README.md) · Midnight in two stores | Produce order-month totals in local time and original currency. | The one-second boundary splits two refunds correctly. |
| [03](labs/sample_03/README.md) · The balanced error | Find gross charge differences and add payout status as of January 5. | Equal monthly totals still yield eight order exceptions. |
| 04 · Guard the join | Compare row counts and key multiplicities before and after a new mapping table. | A duplicated mapping identifies the offending key and blocks the rollup. |

## 05-08 / Follow the money back

| Lab | Assignment | What a passing result proves |
|---|---|---|
| 05 · Two identical refunds | Separate replayed event IDs from two legitimate equal-value refunds. | Replaying the same import leaves the refund total unchanged. |
| 06 · Partial to full | Track remaining refundable principal after each event, breaking time ties by ID. | The first over-refund is flagged at the event that caused it. |
| 07 · Disputed principal | Separate chargeback principal, dispute fees and recoveries by case. | A recovered charge can still leave a fee expense. |
| 08 · Reopened cases | Reconstruct the latest dispute state at two cutoffs using ranked events. | A later reversal cannot leak into the earlier snapshot. |

## 09-12 / Explain every cent

| Lab | Assignment | What a passing result proves |
|---|---|---|
| 09 · Currency boundaries | Group by original currency and apply a minor-unit lookup including a zero-decimal currency. | The output never adds unlike units or scales whole units twice. |
| 10 · FX on a return | Translate signed refunds at both sale and settlement rates. | A full customer refund can leave a positive or negative USD difference. |
| 11 · The last cent | Allocate an order discount by line weight, ranking remainders and breaking ties by line ID. | Allocated cents sum to the exact source discount on every order. |
| 12 · Rate or rounding? | Compare event-level rounding with conversion after aggregation. | The reconciliation separates rate movement from rounding residuals. |

## 13-16 / Trace processor batches to cash

| Lab | Assignment | What a passing result proves |
|---|---|---|
| 13 · Build the batch | Sum gross movements and fees by payout across event dates. | Payouts tie to net activity without counting transfers twice. |
| 14 · Split deposits | Combine partial postings and isolate unrelated bank entries. | Two deposits can settle one payout without doubling its face value. |
| 15 · Still in transit | Age open amounts against due dates as of a selected day. | An on-time open item and a past-due balance land in different buckets. |
| 16 · Missing on one side | Build a union of bank and payout keys and reconcile in both directions. | Missing references stay visible separately from zero-dollar postings. |

## 17-20 / Separate cash from earned revenue

These exercises introduce service contracts and a fictional daily recognition policy. The rules are supplied as case inputs.

| Lab | Assignment | What a passing result proves |
|---|---|---|
| 17 · Prepaid service | Generate a calendar and intersect contract dates with each month. | The exclusive end date contributes no service day. |
| 18 · Daily release | Spread integer consideration across eligible days with a deterministic remainder rule. | Recognition over the full term exactly equals the contract value. |
| 19 · Midterm cancellation | Apply the case policy for refunds, earned amounts and unused service. | Nothing accrues after cancellation and the adjustment is traceable. |
| 20 · Deferred balance | Roll opening deferred revenue through additions, releases and credits. | Each closing balance equals the next opening balance by contract. |

## 21-24 / Make the close repeatable

| Lab | Assignment | What a passing result proves |
|---|---|---|
| 21 · Freeze the inputs | Select the latest eligible file version per source and record the cutoff. | A later file cannot silently revise a frozen month. |
| 22 · Explain the rerun | Diff two snapshots by business key and classify additions, removals and corrections. | Every change in the monthly total has a supporting record. |
| 23 · Automate the checks | Parameterize a monthly SQL run and return failing controls with severity and owner role. | Duplicate keys, stale feeds and offsetting errors trigger independent checks. |
| 24 · Deliver the close | Produce order exceptions, a payout bridge, deferred balances and an executive summary from one run. | The same inputs reproduce the same files. Unresolved differences remain visible with a next action. |

## The final handoff

The planned full edition adds 21 graded exercises, extended fixtures, worked queries and control files. Its capstone asks you to explain why store sales, processor activity, bank receipts and revenue earned can each be correct at different amounts. The output is a set of repeatable checks and a short decision memo.

**Try the handoff now.** Give yourself two points each for the right amount, affected keys, time basis, reason for the discrepancy and a preventive check. Rerun the query if the amount is wrong. The included grader checks the SQL result. You assess the explanation.
