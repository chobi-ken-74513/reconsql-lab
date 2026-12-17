"""Run a lab answer, a worked solution or an ad hoc SELECT. Print CSV."""
import argparse
import csv
import sqlite3
import sys
sys.dont_write_bytecode = True
from build import ROOT, database

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('query', help='01, 02, 03 or a quoted SQL query')
parser.add_argument('--solution', action='store_true')
parser.add_argument('--limit', type=int, default=12, help='Maximum data rows. Use 0 for all.')
args = parser.parse_args()
query = args.query
if query in ('01','02','03'):
    lab = 'sample_' + query
    path = ROOT / 'solutions' / (lab + '.sql') if args.solution else ROOT / 'labs' / lab / 'answer.sql'
    query = path.read_text(encoding='utf-8-sig')
db = database()
try:
    db.execute('PRAGMA query_only = ON')
    result = db.execute(query)
    if not result.description:
        parser.error('No result yet. Write a query in answer.sql first.')
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow([c[0] for c in result.description])
    for i, row in enumerate(result):
        if args.limit and i >= args.limit:
            print('Preview only. Use --limit 0 for all rows.', file=sys.stderr)
            break
        out.writerow(row)
except sqlite3.Error as e:
    parser.error(str(e))
finally:
    db.close()
