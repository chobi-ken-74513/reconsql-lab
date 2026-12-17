"""Offline regression checks. Run from the project root with python3 test_lab.py."""
import sys
import unittest
sys.dont_write_bytecode = True
from build import ROOT, database
from grade import check
from reference import controls, COLUMNS

class LabTests(unittest.TestCase):
    def setUp(self):
        self.db = database()
        self.addCleanup(self.db.close)
        self.rows = controls()

    def sql(self, lab):
        return (ROOT / 'solutions' / f'sample_{lab}.sql').read_text(encoding='utf-8')

    def result(self, lab, sql):
        return check(self.db, sql, COLUMNS[lab], self.rows[lab])

    def test_counts_and_keys(self):
        self.assertEqual([self.db.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]
                          for table in ['shopify_orders', 'stripe_balance_transactions',
                                        'stripe_payouts', 'bank_statements']], [584, 308, 11, 12])
        self.assertEqual(self.db.execute('PRAGMA integrity_check').fetchone()[0], 'ok')
        self.assertFalse(self.db.execute('PRAGMA foreign_key_check').fetchall())
        self.assertFalse(self.db.execute("""
            SELECT order_id FROM shopify_orders GROUP BY order_id
            HAVING COUNT(DISTINCT currency)>1 OR COUNT(DISTINCT offset_hours)>1
                OR COUNT(DISTINCT placed_utc)>1 OR COUNT(DISTINCT book_rate_ppm)>1
        """).fetchall())
        self.assertEqual(self.db.execute("""
            SELECT DISTINCT order_id, currency, placed_utc FROM shopify_orders ORDER BY 1
        """).fetchall(), self.db.execute("""
            SELECT order_id, currency, event_utc FROM stripe_balance_transactions
            WHERE kind='charge' ORDER BY 1
        """).fetchall())

    def test_settlement_math(self):
        self.assertFalse(self.db.execute("""
            SELECT payout_id FROM stripe_payouts JOIN stripe_balance_transactions USING (payout_id)
            GROUP BY payout_id HAVING SUM(net_usd_cents) <> MAX(payout_usd_cents)
        """).fetchall())
        for value, rate, usd in self.db.execute("""
            SELECT amount_minor, fx_ppm, gross_usd_cents FROM stripe_balance_transactions
        """):
            self.assertEqual(usd, (1 if value > 0 else -1) * ((abs(value)*rate + 500000)//1000000))
        for key, gross, net in [('S1008',7500,5752),('S1009',-150,-495),('S1010',200,-195)]:
            self.assertEqual(self.db.execute("""
                SELECT SUM(gross_usd_cents), SUM(net_usd_cents)
                FROM stripe_balance_transactions WHERE order_id=?
            """, (key,)).fetchone(), (gross, net))

    def test_payout_evidence(self):
        self.assertEqual(self.db.execute("""
            SELECT p.payout_id, p.payout_usd_cents, SUM(b.posted_usd_cents)
            FROM stripe_payouts p LEFT JOIN bank_statements b
            ON b.payout_id=p.payout_id AND b.posted_on <= '2027-01-05'
            WHERE p.sent_on BETWEEN '2026-12-24' AND '2027-01-04'
            GROUP BY p.payout_id ORDER BY 1
        """).fetchall(), [('po_20261224',292958,292958),('po_20261228',265210,265210),
                          ('po_20261231',165619,165269),('po_20270104',269724,None)])

    def test_solutions_and_blanks(self):
        for lab in COLUMNS:
            self.assertIsNone(self.result(lab, self.sql(lab)))
            self.assertIsNotNone(self.result(lab, '-- unanswered'))

    def test_fanout(self):
        bad = """SELECT l.order_id, SUM(l.line_minor + r.amount_minor) AS net_cents
                 FROM shopify_orders l JOIN stripe_balance_transactions r USING(order_id)
                 WHERE l.currency='USD' AND r.kind='refund'
                 AND substr(r.event_utc,1,7)='2026-12' GROUP BY l.order_id"""
        self.assertEqual(dict(self.db.execute(bad))['S1001'],16000)
        self.assertEqual(dict(self.rows['01'])['S1001'],8000)
        self.assertIsNotNone(self.result('01', bad))
        dedup = self.sql('01').replace('UNION ALL', 'UNION')
        self.assertEqual(dict(self.db.execute(dedup))['S1001'],3500)
        self.assertIsNotNone(self.result('01', dedup))

    def test_wrong_clock(self):
        self.assertIn(('S1007','2027-01','USD',-2000),self.rows['02'])
        self.assertIn(('S1001','2027-01','USD',-500),self.rows['02'])
        self.assertIsNotNone(self.result('02', self.sql('02').replace("offset_hours || ' hours'", "'0 hours'")))

    def test_offsetting_and_late_posting(self):
        rows = self.rows['03']
        self.assertEqual((len(rows),sum(r[3] for r in rows),sum(abs(r[3]) for r in rows)),(8,0,2350))
        self.assertIsNotNone(self.result('03', self.sql('03').replace('2027-01-05', '2027-01-08')))
        self.assertIsNotNone(self.result('03', self.sql('03').replace('LEFT JOIN posted', 'JOIN posted')))

    def test_exact_rows_and_types(self):
        sql = self.sql('01')
        for bad in [sql.replace('net_cents','wrong_alias'),
                    sql.replace('SUM(cents)','1.0*SUM(cents)'),
                    sql.replace('ORDER BY order_id;', 'LIMIT 89;'),
                    sql.replace('SUM(cents)','NULL')]:
            self.assertIsNotNone(self.result('01', bad))
        self.assertIsNone(self.result('01', sql.replace('ORDER BY order_id;', 'ORDER BY order_id DESC;')))
        self.assertIsNotNone(self.result('01', sql.replace('SELECT order_id, SUM(cents)',
                                                         "SELECT 'S1001' AS order_id, 8000")))

if __name__ == '__main__':
    unittest.main(verbosity=2)
