# ReconSQL Lab — E-Commerce Revenue Reconciliation SQL Practice

![ReconSQL Lab. Three free SQL labs on Shopify, Stripe and bank payouts.](assets/cover.png)

> **Your query returns 90 of 90 rows. Twelve are wrong.**  
> **An $80 order shows up as $160. You fix the join. Gross monthly totals agree. Eight orders are still wrong.**

Work through three linked incidents at a fictional online retailer. Write SQLite queries, check your answers locally with a mutation-proof auto-grader, and trace charges from Shopify orders to Stripe payouts and bank postings. Built for **data analysts, analytics engineers, and fintech/e-commerce SQL interview candidates** who already know `SELECT`, `JOIN`, and `GROUP BY`.

- **Try Lab 01 Live in Your Browser (Zero install)**: [Launch the interactive SQLite playground](https://reconsql-lab.pages.dev/#lab)
- **Direct Free Download (Zero setup)**: [Download `reconsql-free-3labs-v1.zip` (v1.0.0)](https://github.com/chobi-ken-74513/reconsql-lab/releases/latest/download/reconsql-free-3labs-v1.zip)
- **Illustrated Guide**: [Open `ReconSQL-Workbook.pdf` (7 pages)](ReconSQL-Workbook.pdf) · [Data Dictionary](DATA_DICTIONARY.md)
- **Core Edition (12 Labs — $29 Individual / $99 Team)**: [Get Core Edition with instant ZIP delivery](https://reconsql-lab.pages.dev/#pricing) · [See the 24-Lab Syllabus](SYLLABUS_24_LABS.md)

---

## Why most SQL queries quietly fail on real payment data

![Order, event, payout and posting relationships](assets/data-model.svg)

Real payment reconciliation bugs rarely throw SQL syntax errors. They return the exact right row count—and still misstate revenue:

1. **Grain fan-out (Lab 01)**: Joining order lines directly to refund rows multiplies $45 + $45 into $160 on multi-line orders.
2. **UTC vs. store timezone cutoff (Lab 02)**: A 1-second midnight boundary shifts refunds across months and currencies.
3. **Offsetting errors hidden by monthly totals (Lab 03)**: Gross monthly Shopify and Stripe totals match to the penny, yet **8 individual orders** have hidden +/- deltas across matched, open, and mismatched bank batches:

```csv
order_id,expected_cents,observed_cents,delta_cents,payout_id,bank_state
S1001,9000,8500,-500,po_20261224,MATCHED
S1002,2000,2500,500,po_20261224,MATCHED
S1005,8400,8275,-125,po_20270104,OPEN
S1006,4000,4125,125,po_20270104,OPEN
S1242,5000,4800,-200,po_20261228,MATCHED
S1243,5000,5200,200,po_20261228,MATCHED
S1244,9800,10150,350,po_20261231,MISMATCH
S1245,9900,9550,-350,po_20261231,MISMATCH
```

---

## Start in 30 seconds (Python 3.10+ standard library only)

Clone this repo or [download the v1.0.0 ZIP](https://github.com/chobi-ken-74513/reconsql-lab/releases/latest/download/reconsql-free-3labs-v1.zip). Zero packages, zero credentials, zero network calls required. On Windows, substitute `py -3` for `python3`.

```sh
python3 grade.py --solutions
python3 explore.py "SELECT * FROM shopify_orders WHERE order_id = 'S1001'"
python3 grade.py 01
```

Expected grader output on the worked solutions:

```text
PASS sample_01 | 90 rows + price change check
PASS sample_02 | 251 rows + price change check
PASS sample_03 | 8 rows + price change check
3/3 PASS
```

1. Read [Lab 01](labs/sample_01/README.md) and write one SQL query in [answer.sql](labs/sample_01/answer.sql).
2. Preview your output with `python3 explore.py 01` and grade it with `python3 grade.py 01`.
3. Run `python3 grade.py` for the full score, then compare with the [worked solutions](solutions/) and [expected CSVs](expected/).

Prefer a GUI database editor (DBeaver, DataGrip, TablePlus)? Run `python3 build.py` and open `shop.sqlite`. Use `python3 build.py --replace` anytime to reset it.

---

## Included in this free 3-lab kit

| Lab | Incident | Result to deliver | Starter |
|---|---|---|---|
| [01 · The $160 join](labs/sample_01/README.md) | Multi-line fan-out & double-counted refunds | December USD net merchandise sales (90 rows) | [answer.sql](labs/sample_01/answer.sql) |
| [02 · Midnight in two stores](labs/sample_02/README.md) | UTC vs. local store cutoff across currencies | Local order-months including refund-only months (251 rows) | [answer.sql](labs/sample_02/answer.sql) |
| [03 · The balanced error](labs/sample_03/README.md) | Offsetting deltas & Jan 5 bank cutoff | 8 order exceptions with payout & bank state | [answer.sql](labs/sample_03/answer.sql) |

- **915 synthetic records** across 4 normalized CSV tables (`shopify_orders`, `stripe_balance_transactions`, `stripe_payouts`, `bank_statements`), 245 orders, and 4 currencies.
- **Anti-hardcoding mutation check**: Every lab is graded twice—once on the base dataset, and a second time after adding +137 cents to a live order line in memory so hardcoded answers fail automatically.

![Reconciliation flow from Shopify checkout through Stripe payout to bank statement](assets/reconciliation-flow.svg)

---

## Verification & self-test commands

- `python3 explore.py 03 --solution --limit 0` — print all rows from a worked answer.
- `python3 reference.py` — independently verify expected CSVs using pure Python arithmetic.
- `python3 test_lab.py` — run 8 regression tests against common SQL mistakes (`Ran 8 tests ... OK`).
- Exit status `0` = all selected labs passed; `1` = one or more failed.

---

## Go further: Core Edition (12 Labs) & Full 24-Lab Curriculum

Enjoyed Labs 01–03? Read the full [24-Lab Syllabus](SYLLABUS_24_LABS.md) covering duplicate refund replays, over-refund guards, chargeback fees vs. recoveries, zero-decimal currencies (JPY), FX return deltas, last-cent discount allocation, cash-in-transit schedules, and deferred revenue rollforwards.

- **Core Edition (Labs 01–12)** — complete offline SQLite workbook, mutation auto-grader, expanded datasets, and worked solutions (**$29 one-time**, instant ZIP delivery — *checkout opening shortly*).
- Star or Watch this repo to get notified on releases.

---

*ReconSQL Lab is an independent educational project by TARU Inc. Shopify and Stripe identify the real-world payment systems modeled here. All schemas, fees, policies, and records are 100% synthetic with no platform affiliation or live data connection. Sample code and synthetic fixtures in this repository are licensed under the [MIT License](LICENSE).*
