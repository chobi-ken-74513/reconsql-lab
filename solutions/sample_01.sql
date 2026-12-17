-- Stack independent events. Two lines and two refunds contribute four
-- amounts, with each included once. The refund sign is already negative.
WITH movements AS (
    SELECT order_id, placed_utc AS ts, line_minor AS cents
    FROM shopify_orders WHERE currency = 'USD'
    UNION ALL
    SELECT order_id, event_utc, amount_minor
    FROM stripe_balance_transactions
    WHERE kind = 'refund' AND currency = 'USD'
)
SELECT order_id, SUM(cents) AS net_cents
FROM movements
WHERE ts >= '2026-12-01T00:00:00Z' AND ts < '2027-01-01T00:00:00Z'
GROUP BY order_id
ORDER BY order_id;
