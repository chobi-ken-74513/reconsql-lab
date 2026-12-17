"""Check one or all SQLite lab answers against two versions of the data."""
import argparse
from collections import Counter
import sqlite3
import sys
import time
sys.dont_write_bytecode = True

from build import ROOT, database
from reference import COLUMNS, controls

HINTS = {
    '01': 'Count each line and each signed refund once. Check the UTC month.',
    '02': 'Apply the order offset to each event. Keep refund-only months.',
    '03': 'Compare gross amounts. Sum all postings through the cutoff per payout.',
}

def check(db, query, columns, expected):
    deadline = time.monotonic() + 5
    db.set_progress_handler(lambda: int(time.monotonic() > deadline), 10000)
    try:
        cursor = db.execute(query)
        if cursor.description is None:
            return 'No result. Write a SELECT in answer.sql.'
        labels = tuple(c[0] for c in cursor.description)
        if labels != columns:
            return f'Expected columns {columns}, got {labels}'
        rows = cursor.fetchmany(len(expected) + 1)
        if len(rows) > len(expected):
            return f'Extra rows. Expected {len(expected)}. Check joins and duplicates.'
        types = tuple(map(type, expected[0]))
        for row in rows:
            for field, typ, val in zip(columns, types, row):
                if type(val) is not typ:
                    return f'{field} must be {typ.__name__}. Got {val!r} in {row!r}'
        missing = Counter(expected) - Counter(rows)
        extra = Counter(rows) - Counter(expected)
        if missing or extra:
            parts = [f'{len(rows)}/{len(expected)} rows returned.']
            for label, diff in [('Missing', missing), ('Unexpected', extra)]:
                if diff:
                    parts.append(f'{label} {sum(diff.values())}, first {next(iter(diff))!r}.')
            return ' '.join(parts)
    finally:
        db.set_progress_handler(None, 0)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab', nargs='?', choices=COLUMNS)
    parser.add_argument('--solutions', action='store_true', help='Check supplied solutions without editing answers')
    args = parser.parse_args()
    labs = [args.lab] if args.lab else list(COLUMNS)
    checks = []
    for stress in (False, True):
        db = database()
        if stress:
            db.execute("UPDATE shopify_orders SET line_minor = line_minor + 137 WHERE line_id = 'S1008-1'")
            db.commit()
        db.execute('PRAGMA temp_store = MEMORY')
        db.execute('PRAGMA query_only = ON')
        allowed = {sqlite3.SQLITE_READ, sqlite3.SQLITE_SELECT, sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE}
        db.set_authorizer(lambda op, *rest: sqlite3.SQLITE_OK if op in allowed else sqlite3.SQLITE_DENY)
        checks.append((db, controls(stress)))
    passed = 0
    for lab in labs:
        name = 'sample_' + lab
        path = ROOT / 'solutions' / (name + '.sql') if args.solutions else ROOT / 'labs' / name / 'answer.sql'
        try:
            sql = path.read_text(encoding='utf-8-sig')
            for i, (db, expected) in enumerate(checks):
                error = check(db, sql, COLUMNS[lab], expected[lab])
                if error:
                    if i:
                        error = 'Changed line price (+137 cents on S1008-1). ' + error
                    break
        except OSError:
            error = 'Cannot read ' + path.name
        except (UnicodeError, sqlite3.Error, ValueError) as exc:
            error = str(exc)
        if error:
            print(f'FAIL {name} | {error}\n     {HINTS[lab]}')
        else:
            passed += 1
            print(f'PASS {name} | {len(checks[0][1][lab])} rows + price change check')
    for db, _ in checks:
        db.close()
    print(f'{passed}/{len(labs)} PASS')
    return int(passed != len(labs))

if __name__ == '__main__':
    raise SystemExit(main())
