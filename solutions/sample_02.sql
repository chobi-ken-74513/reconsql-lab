-- An order has one clock. Reduce the line table before attaching that clock.
WITH clocks AS (
    SELECT DISTINCT order_id, offset_hours FROM shopify_orders
), movements AS (
    SELECT order_id, placed_utc AS ts, offset_hours, currency, line_minor AS value_minor
    FROM shopify_orders
    UNION ALL
    SELECT t.order_id, t.event_utc, c.offset_hours, t.currency, t.amount_minor
    FROM stripe_balance_transactions AS t
    JOIN clocks AS c USING (order_id)
    WHERE t.kind = 'refund'
), dated AS (
    SELECT order_id, strftime('%Y-%m', ts, offset_hours || ' hours') AS local_month,
           currency, value_minor
    FROM movements
)
SELECT order_id, local_month, currency, SUM(value_minor) AS net_minor
FROM dated
WHERE local_month IN ('2026-12', '2027-01')
GROUP BY order_id, local_month, currency
ORDER BY order_id, local_month, currency;
