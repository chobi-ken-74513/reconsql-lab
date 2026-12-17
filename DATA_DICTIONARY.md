# Data dictionary / v1

A fictional two-store retailer sells in USD, EUR, GBP and CAD. The extracts use a simplified teaching schema. IDs identify synthetic records. Each currency has 100 minor units per major unit. All monetary columns are integers.

![Relationships and keys](assets/data-model.svg)

## shopify_orders · 584 merchandise lines across 245 orders

- `line_id` is unique. `order_id` repeats for multiple lines. Treat identical prices as distinct when the line IDs differ.
- `placed_utc` is an ISO timestamp ending in Z. `store_zone` and `offset_hours` are PST (-8) or EST (-5) for this winter sample. Each order has one timestamp, currency and store. The fixed offsets apply only to this exercise window.
- `line_minor` is the extended merchandise price in `currency`, excluding tax and shipping. No discounts or canceled lines appear in v1.
- `book_rate_ppm` is the order's reference rate, in millionths of a USD per unit of original currency. The same rate appears on each line.

## stripe_balance_transactions · 308 events

- `txn_id` identifies a movement. `order_id` links to an order. `event_utc` records the event's own time. `payout_id` identifies the settlement batch. Refunds can settle in a later batch.
- `kind` is charge (positive, one per order), refund (negative), dispute (negative principal) or reversal (positive recovery). `amount_minor` is signed in the original `currency`. The charge may disagree with the store. This discrepancy is intentional.
- `fx_ppm` gives the event conversion rate. Multiply the absolute amount by the rate, add 500,000, divide by 1,000,000 using integer division and restore the sign. The result is `gross_usd_cents`. Round each event once.
- `fee_usd_cents` is a positive cost or zero. Subtract it from gross to obtain `net_usd_cents`. The fictional processor retains the dispute fee on reversal. Fee amounts and settlement dates are scenario inputs.
- For an FX-only comparison, translate the same signed event twice using the event rate and the order reference rate. Subtract the reference translation from the event translation. S1009 and S1010 are full refunds with opposite FX effects.

## stripe_payouts · 11 USD batches

- `payout_id` is unique. `sent_on` is the dispatch date and `due_on` the expected receipt date. Both are date labels on the exercise settlement calendar.
- `payout_usd_cents` is the sum of all linked net event amounts. Multiple event days can settle together. This extract keeps payouts separate from balance events to avoid counting the transfer twice.

## bank_statements · 12 postings

- `entry_id` is unique. `posted_on` is a bank date, comparable directly to the cutoff. `posted_usd_cents` is signed.
- `payout_id` can repeat for split deposits or be blank (SQL NULL) for unrelated activity. A payout can have no posting. The file includes future evidence relative to Lab 03's cutoff.

![Reconciliation flow](assets/reconciliation-flow.svg)

## Three independent checks

1. **Merchandise** · line amounts plus signed refunds in the reporting period.
2. **Processor** · compare gross charges to order totals, then reconcile signed net activity to each payout.
3. **Cash** · compare each payout with dated bank postings. A matching deposit proves only that the batch total arrived.

Every definition here belongs to this simulation. These files do not implement a live platform export or prescribe accounting policy.
