"""Independent integer checks. Run this file to check the exported answers."""
import csv
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COLUMNS = {
    '01': ('order_id', 'net_cents'),
    '02': ('order_id', 'local_month', 'currency', 'net_minor'),
    '03': ('order_id', 'expected_cents', 'observed_cents', 'delta_cents', 'payout_id', 'bank_state'),
}

def records(table):
    with (ROOT / 'data' / (table + '.csv')).open(newline='', encoding='utf-8') as f:
        yield from csv.DictReader(f)

def controls(stress=False):
    dec, monthly, sales, receipts = (defaultdict(int) for _ in range(4))
    clocks = {}
    def book(key, ts, currency, amount):
        time = datetime.strptime(ts, '%Y-%m-%dT%H:%M:%SZ')
        if currency == 'USD' and (time.year, time.month) == (2026, 12):
            dec[key] += amount
        period = (time + timedelta(hours=clocks[key])).strftime('%Y-%m')
        if period in ('2026-12', '2027-01'):
            monthly[key, period, currency] += amount

    for row in records('shopify_orders'):
        key = row['order_id']
        clocks[key] = int(row['offset_hours'])
        price = int(row['line_minor'])
        if stress and row['line_id'] == 'S1008-1':
            price += 137
        book(key, row['placed_utc'], row['currency'], price)
        if row['currency'] == 'USD' and row['placed_utc'][:7] == '2026-12':
            sales[key] += price

    payouts = {r['payout_id']: int(r['payout_usd_cents']) for r in records('stripe_payouts')}
    for row in records('bank_statements'):
        if row['payout_id'] and row['posted_on'] <= '2027-01-05':
            receipts[row['payout_id']] += int(row['posted_usd_cents'])
    exceptions = []
    for row in records('stripe_balance_transactions'):
        key, kind, amount = row['order_id'], row['kind'], int(row['amount_minor'])
        if kind == 'refund':
            book(key, row['event_utc'], row['currency'], amount)
        if kind == 'charge' and key in sales and amount != sales[key]:
            pid = row['payout_id']
            state = 'OPEN' if pid not in receipts else (
                'MATCHED' if receipts[pid] == payouts[pid] else 'MISMATCH')
            exceptions.append((key, sales[key], amount, amount - sales[key], pid, state))
    return {'01': sorted(dec.items()), '02': sorted((*k, v) for k, v in monthly.items()),
            '03': sorted(exceptions)}

if __name__ == '__main__':
    for lab, rows in controls().items():
        print(lab, len(rows), 'rows')
        with (ROOT / 'expected' / f'sample_{lab}.csv').open(encoding='utf-8', newline='') as f:
            saved = list(csv.reader(f))
        if saved != [list(COLUMNS[lab])] + [list(map(str, row)) for row in rows]:
            raise SystemExit('Control mismatch in lab ' + lab)
    print('All expected files agree with the Python calculations.')
