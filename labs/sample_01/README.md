# 01 / How did $80 become $160?

The sales dashboard shows $160 for S1001 in December. The store recorded two $45 lines and issued refunds of $7 and $3 that month. A further $5 refund went through in January. Rebuild December's net merchandise sales for **every USD order with activity**, including orders with no refund.

## The reporting agreement

- Include events from `2026-12-01T00:00:00Z` up to, but excluding, `2027-01-01T00:00:00Z`.
- Each store line contributes `line_minor` at `placed_utc`. Each balance event with `kind = 'refund'` contributes its signed `amount_minor` at `event_utc`. Select USD on both sides.
- Charges, disputes, reversals, processing fees and bank deposits are outside this measure. Keep zero balances.

Return one row per order. Use these columns in order.

| Column | SQLite type | Meaning |
|---|---|---|
| order_id | TEXT | Store order key |
| net_cents | INTEGER | Sum of signed USD movements |

## Reproduce the bug

This is the broken query, scoped to one order. Work out the number of joined rows before running it.

```sql
SELECT l.order_id, SUM(l.line_minor + r.amount_minor) AS net_cents
FROM shopify_orders AS l
JOIN stripe_balance_transactions AS r USING (order_id)
WHERE l.order_id = 'S1001' AND r.kind = 'refund'
  AND substr(r.event_utc, 1, 7) = '2026-12'
GROUP BY l.order_id;
```

<details><summary>Hint</summary>

Can you stack one column of positive amounts on top of one column of negative amounts? Keep repeated values. A second $45 line is a second sale.

</details>

Edit [answer.sql](answer.sql). From the project root, run `python3 grade.py 01`. After grading, compare the [worked query](../../solutions/sample_01.sql) and [control rows](../../expected/sample_01.csv).

**Handoff** · Explain why dropping one $45 line would produce $35. What should the dashboard count exactly once?
