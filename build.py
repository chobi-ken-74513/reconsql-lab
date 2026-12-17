"""Load the four teaching extracts into SQLite. No third-party packages."""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TABLES = ('shopify_orders', 'stripe_payouts', 'stripe_balance_transactions', 'bank_statements')
SCHEMA = """
CREATE TABLE shopify_orders(
    order_id TEXT NOT NULL, line_id TEXT PRIMARY KEY NOT NULL,
    placed_utc TEXT NOT NULL, store_zone TEXT NOT NULL, offset_hours INTEGER NOT NULL,
    currency TEXT NOT NULL, line_minor INTEGER NOT NULL, book_rate_ppm INTEGER NOT NULL
);
CREATE TABLE stripe_payouts(
    payout_id TEXT PRIMARY KEY NOT NULL, sent_on TEXT NOT NULL, due_on TEXT NOT NULL,
    payout_usd_cents INTEGER NOT NULL CHECK(payout_usd_cents > 0)
);
CREATE TABLE stripe_balance_transactions(
    txn_id TEXT PRIMARY KEY NOT NULL, order_id TEXT NOT NULL, event_utc TEXT NOT NULL,
    kind TEXT NOT NULL, currency TEXT NOT NULL, amount_minor INTEGER NOT NULL,
    fx_ppm INTEGER NOT NULL, gross_usd_cents INTEGER NOT NULL, fee_usd_cents INTEGER NOT NULL,
    net_usd_cents INTEGER NOT NULL CHECK(net_usd_cents = gross_usd_cents - fee_usd_cents),
    payout_id TEXT NOT NULL REFERENCES stripe_payouts(payout_id)
);
CREATE TABLE bank_statements(
    entry_id TEXT PRIMARY KEY NOT NULL, payout_id TEXT REFERENCES stripe_payouts(payout_id),
    posted_on TEXT NOT NULL, posted_usd_cents INTEGER NOT NULL
);
CREATE INDEX lines_by_order ON shopify_orders(order_id);
CREATE INDEX events_by_order ON stripe_balance_transactions(order_id);
CREATE INDEX postings_by_batch ON bank_statements(payout_id);
"""

def database():
    db = sqlite3.connect(':memory:')
    db.execute('PRAGMA foreign_keys = ON')
    db.executescript(SCHEMA)
    with db:
        for table in TABLES:
            meta = list(db.execute(f'PRAGMA table_info({table})'))
            with (ROOT / 'data' / (table + '.csv')).open(encoding='utf-8', newline='') as f:
                rows = csv.reader(f)
                if next(rows) != [field[1] for field in meta]:
                    raise ValueError(f'Unexpected column names in {table}')
                marks = ','.join('?' for _ in meta)
                for row in rows:
                    if len(row) != len(meta):
                        raise ValueError(f'Wrong field count in {table}, row {rows.line_num}')
                    values = [None if v == '' else int(v) if field[2] == 'INTEGER' else v
                              for field, v in zip(meta, row)]
                    db.execute(f'INSERT INTO {table} VALUES ({marks})', values)
    return db

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replace', action='store_true', help='Replace the practice database')
    args = parser.parse_args()
    target = ROOT / 'shop.sqlite'
    if target.exists() and not args.replace:
        parser.error('shop.sqlite exists. Use --replace to rebuild it.')
    source = database()
    dest = sqlite3.connect(target)
    try:
        source.backup(dest)
        for name in TABLES:
            print(name, dest.execute(f'SELECT COUNT(*) FROM {name}').fetchone()[0])
        print('Ready: shop.sqlite')
    finally:
        dest.close()
        source.close()
