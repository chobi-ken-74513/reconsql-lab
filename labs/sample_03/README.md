# 03 / The total agrees. Which orders are wrong?

December's USD charges add up to the store total. Support has two receipts that disagree with the store. Produce an exception file for the operations team and show whether each charge's payout had reached the bank by January 5.

## The reporting agreement

- Start with **USD orders placed in December 2026 UTC**. Sum all store lines per order for the expected gross amount. Each order has exactly one charge in the same currency. Compare its `amount_minor` with the expected amount. Exclude refunds, disputes, reversals and fees from both sides of this comparison.
- Keep only orders with nonzero differences. Compute observed minus expected. Opposite errors must remain separate.
- Follow the **charge's** payout ID. For each payout, sum all linked bank postings dated on or before **2027-01-05**, inclusive. Compare with `payout_usd_cents`. A batch may contain other orders, currencies and adjustments.
- Use `OPEN` when no linked entry exists by the cutoff, `MATCHED` when the sum equals the payout, and `MISMATCH` for any other posted total. Ignore unlinked entries. Later postings cannot change this snapshot.

| Column | SQLite type | Meaning |
|---|---|---|
| order_id | TEXT | One row per affected order |
| expected_cents | INTEGER | Store gross in USD cents |
| observed_cents | INTEGER | Charge gross in USD cents |
| delta_cents | INTEGER | Observed minus expected |
| payout_id | TEXT | Charge batch |
| bank_state | TEXT | Batch status at cutoff |

<details><summary>Hint</summary>

Aggregate each side at its own grain. Filter the bank feed before the left join. A filter in the final WHERE clause can silently remove unpaid batches. Check po_20261228 for a split deposit.

</details>

Edit [answer.sql](answer.sql) and run `python3 grade.py 03`. Compare the [worked query](../../solutions/sample_03.sql) and [control rows](../../expected/sample_03.csv).

**Handoff** · Report the number of exceptions, the signed total and the sum of absolute differences. A batch shortage is a separate finding. Do not assign it to an order without evidence.
