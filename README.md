# E-Commerce Revenue Reconciliation SQL Lab

![ReconSQL Lab. Three free SQL labs on Shopify, Stripe and bank payouts.](assets/cover.png)

**An $80 order shows up as $160. You fix the join. Gross monthly totals agree. Eight orders are still wrong.**

Work through three linked incidents at a fictional online retailer. Write SQLite queries, check your results locally and trace a charge from a Shopify order to a Stripe payout and a bank posting. Designed for analysts and BI engineers comfortable with SELECT, JOIN and GROUP BY.

## Start in a terminal

Extract the ZIP first and open the folder containing `grade.py`. Use Python 3.10 or newer with the standard SQLite module. On Windows, substitute `py -3` for `python3`. No package installation, credentials or network access are needed.

```sh
python3 grade.py --solutions
python3 explore.py "SELECT * FROM shopify_orders WHERE order_id = 'S1001'"
python3 grade.py 01
```

The first command should print **3/3 PASS**. The second shows two $45 lines. The last command checks your starter file, so a FAIL is expected until you add a query.

1. Read [Lab 01](labs/sample_01/README.md). Put one SQL query in [answer.sql](labs/sample_01/answer.sql) and save it.
2. Preview with `python3 explore.py 01` and check with `python3 grade.py 01`. Use `02` or `03` for later labs.
3. Run `python3 grade.py` for the full score. Compare your reasoning with the [worked solutions](solutions/) and [expected CSVs](expected/).

Prefer a database editor? Run `python3 build.py` and open `shop.sqlite`. Use `python3 build.py --replace` to rebuild that practice file. The grader and preview tool always load clean copies of the CSVs in memory. Save your query to the appropriate answer file.

## Three cases

| Brief | Result to deliver | Starter |
|---|---|---|
| [01 · The $160 join](labs/sample_01/README.md) | December net merchandise sales by order | [SQL](labs/sample_01/answer.sql) |
| [02 · Midnight in two stores](labs/sample_02/README.md) | Local months with refund-only activity | [SQL](labs/sample_02/answer.sql) |
| [03 · The balanced error](labs/sample_03/README.md) | Order exceptions and bank status at cutoff | [SQL](labs/sample_03/answer.sql) |

Read the [illustrated workbook](ReconSQL-Workbook.pdf) or open the [data dictionary](DATA_DICTIONARY.md). The four CSVs contain **915 synthetic records** across 245 orders in four currencies.

![Order, event, payout and posting relationships](assets/data-model.svg)

## What counts as correct?

Each lab requires the specified column names, column order, SQLite value types and complete rows, including duplicate counts. Row order is flexible. Use integer minor units. A second run increases one line price by 137 cents to catch frozen answers. The original files stay unchanged. Each query has a five-second execution budget per dataset.

- `python3 explore.py 03 --solution --limit 0` prints all rows from a worked answer.
- `python3 reference.py` verifies the expected CSVs using independent Python arithmetic.
- `python3 test_lab.py` checks the fixtures and runs regression tests against known mistakes.
- Exit status 0 means every selected lab passed. Status 1 means at least one failed.

## After the sample

[Explore the full 24-lab syllabus](SYLLABUS_24_LABS.md). The planned **US$39 individual edition** includes these three labs plus 21 more on chargebacks, FX, deferred revenue and repeatable month-end checks. Only Labs 01-03 are included here.

ReconSQL Lab is an independent educational project. Shopify and Stripe identify the systems being modeled. The schema, policies, fees and records are fictional. No platform affiliation or live data connection is implied.
