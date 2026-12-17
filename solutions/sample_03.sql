-- One charge per order in this extract. Refunds cancel from the difference
-- because both sides would use the same refund stream. Compare gross charges.
WITH orders AS (
    SELECT order_id, SUM(line_minor) AS expected_cents
    FROM shopify_orders
    WHERE currency = 'USD' AND placed_utc >= '2026-12-01T00:00:00Z'
      AND placed_utc < '2027-01-01T00:00:00Z'
    GROUP BY order_id
), posted AS (
    SELECT payout_id, SUM(posted_usd_cents) AS received
    FROM bank_statements
    WHERE posted_on <= '2027-01-05'
    GROUP BY payout_id
)
SELECT o.order_id, o.expected_cents, t.amount_minor AS observed_cents,
       t.amount_minor - o.expected_cents AS delta_cents, p.payout_id,
       CASE WHEN b.received IS NULL THEN 'OPEN'
            WHEN b.received = p.payout_usd_cents THEN 'MATCHED'
            ELSE 'MISMATCH' END AS bank_state
FROM orders AS o
JOIN stripe_balance_transactions AS t ON t.order_id = o.order_id AND t.kind = 'charge'
JOIN stripe_payouts AS p ON p.payout_id = t.payout_id
LEFT JOIN posted AS b ON b.payout_id = p.payout_id
WHERE t.amount_minor <> o.expected_cents
ORDER BY o.order_id;
