import sqlite3
import unittest
from run import evaluate, LABELS

class Metrics(unittest.TestCase):
    def test_metrics(self):
        rows = [(m,i,y,p) for i,y in enumerate(LABELS)
                for m,p in [('perfect',y),('majority','neutral'),('bad','invalid')]]
        self.assertEqual(list(evaluate(sqlite3.connect(':memory:'), rows)),
                         [('perfect',3,0,1,1),('majority',3,0,.3333,.1667),('bad',3,3,0,0)])

from monitor import build, demo, parse

class Monitor(unittest.TestCase):
    def test_alert(self):
        db = build(demo())
        self.assertEqual(db.execute("SELECT topic,change_pp FROM signals WHERE action='Review'").fetchall(), [('withdrawals',50)])
        self.assertEqual(db.execute('SELECT count(*) FROM queue').fetchone()[0],7)

    def test_missing_day(self):
        db = build(r for r in demo() if r[1]!='2026-06-03')
        self.assertFalse(db.execute('SELECT * FROM queue').fetchall())

    def test_duplicates(self):
        row = next(demo())
        with self.assertRaises(sqlite3.IntegrityError):
            build([row,row])

    def test_format(self):
        self.assertEqual(parse('{"topic":"fees","tone":"neutral"}'),('fees','neutral'))
        for raw in ['bad','{}','{"topic":"fees","tone":"bearish"}']:
            with self.assertRaises(ValueError):
                parse(raw)
