"""Verify the two constructions and additional numerical exhibits independently."""
import csv
from decimal import Decimal as D
from fractions import Fraction as Q
from pathlib import Path
import unittest

from src.extensions import compute, overlap

ROOT = Path(__file__).resolve().parents[1]


class AdditionalChecks(unittest.TestCase):
    def test_interval_by_enumeration(self):
        for total in range(16):
            for k in range(total+1):
                for p in range(total+1):
                    feasible = [x for x in range(total+1)
                                if min(x,k-x,p-x,total-k-p+x) >= 0]
                    a,b = overlap(total,k,p)
                    self.assertEqual(feasible,list(range(a,b+1)))
        with self.assertRaises(ValueError):
            overlap(3,5,2)

    def test_extremal_construction_for_all_cases(self):
        with (ROOT/'results/bounds.csv').open() as fh:
            for row in csv.DictReader(fh):
                m = int(row['peer_accounts'])
                t = Q(row['top_five_pct'])/100
                cap = t / 5
                shares = []
                left = Q(1)
                while left > 0:
                    shares.append(min(left,cap))
                    left -= shares[-1]
                self.assertEqual(sum(shares[:5]),t)
                self.assertEqual(sum(shares[m:]),Q(row['outside_min_pct'])/100)

    def test_history_and_cash(self):
        r = {n:D(v) for n,v,u in compute()}
        self.assertEqual(r['income_before_revision']-r['income_after_revision'],613)
        self.assertEqual(r['adjusted_ocf_2000-09-30'],-375)
        self.assertEqual(r['three_cloud_trailing'],32812)
        self.assertEqual(r['three_cloud_quarter'],-25269)
        self.assertEqual(r['aws_two_outside_customers'],D("254.1"))
        self.assertEqual(r['oracle_without_advance'],-41681)

    def test_source_integrity(self):
        with (ROOT/'data/sources.csv').open(encoding='utf8') as f:
            sources = {r['key']:r['url'] for r in csv.DictReader(f)}
        for filename in ['checks','historical','financing','observations','companies']:
            with (ROOT/('data/'+filename+'.csv')).open(encoding='utf8') as f:
                for row in csv.DictReader(f):
                    for k in row['source_keys'].split():
                        self.assertTrue(sources[k].startswith('https://'))
