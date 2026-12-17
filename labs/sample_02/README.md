# 02 / Which month owns the refund?

Two stores took identical orders at 06:00 UTC on January 1. The Pacific team put its order in December. The Eastern team put its order in January. Finance wants both local ledgers and a way to find refunds with no new sale that month.

## The reporting agreement

Use **all four currencies**. Include December 2026 and January 2027 in each store's local time, from December 1 at midnight through the instant before February 1 at midnight.

1. Take store lines at `placed_utc` and signed refunds at `event_utc`. Use the same exclusions as in Lab 01.
2. Shift each event by the order's `offset_hours` before assigning its month. The winter offsets are fixed throughout the extract. Each order has one offset and one currency across all lines.
3. Keep every active order-month, including negative and zero totals. Omit inactive months. Keep currencies separate.

| Column | SQLite type | Meaning |
|---|---|---|
| order_id | TEXT | Store order key |
| local_month | TEXT | YYYY-MM after shifting |
| currency | TEXT | Original currency code |
| net_minor | INTEGER | Store lines plus signed refunds, in original minor units |

Return one row per combination of the first three columns.

<details><summary>Hint</summary>

Build one row per order for the offset lookup. Try `strftime('%Y-%m', ts, offset_hours || ' hours')`. An order placed in December may appear again with only a refund in January. Inspect the two refunds on S1007, one second apart.

</details>

Edit [answer.sql](answer.sql) and run `python3 grade.py 02`. Compare the [worked query](../../solutions/sample_02.sql) and [control rows](../../expected/sample_02.csv).

**Handoff** · Give the two local times for S1003 and S1004. Explain why a UTC month filter applied before conversion can lose sales.
