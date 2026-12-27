"""Offline checks for accounting identities, grade cutoffs and sensitivity counts."""

from dataclasses import replace
from decimal import Decimal as D
import itertools
from math import comb
import unittest

from src import replicate as model


class GradeRules(unittest.TestCase):
    def test_funding_endpoints(self):
        for after, target in [(0, 0), (-10, 1), (-11, 2), (-25, 2),
                              (-26, 3), (-100, 3), (-101, 4)]:
            self.assertEqual(model.funding_grade(after, 100), target)

    def test_demand_cutoffs(self):
        firm = model.Firm("example", "", D(300), D(20), D(5), D(10), D(99), None)
        self.assertEqual(model.demand_grade(firm), 1)
        self.assertEqual(model.demand_grade(replace(firm, exposed=D(100))), 2)
        self.assertEqual(model.demand_grade(replace(firm, exposed=D(225))), 3)
        self.assertEqual(model.demand_grade(replace(firm, observed_buyer_pct=D(25))), 4)

    def test_margin_endpoints(self):
        self.assertEqual([model.margin_grade(x) for x in (30, 10, 0, -50, -51)],
                         [0, 1, 2, 3, 4])

    def test_tie_policy(self):
        # All firms have the same total under equal weights. Break by D, M, name.
        inputs = {"A": ((2, 1, 2),), "B": ((1, 3, 1),),
                  "C": ((0, 3, 2),), "D": ((0, 3, 2),)}
        self.assertEqual(model.rank(inputs, (1, 1, 1))[0], ["C", "D", "B", "A"])

    def test_top_five_bound(self):
        # Enumerate all 8-customer vectors with integer sales in [0, 4].
        for amounts in itertools.combinations_with_replacement(range(5), 8):
            total = sum(amounts)
            if not total:
                continue
            top_five_pct = D(sum(amounts[-5:])) * 100 / total
            for buyers in (5, 6, 7, 8, 12):
                remaining = sum(amounts[:-buyers])
                minimum = model.outside_floor(total, top_five_pct, buyers)
                self.assertGreaterEqual(minimum, 0)
                self.assertLessEqual(minimum, D(remaining) + D("1e-20"))
        with self.assertRaises(ValueError):
            model.outside_floor(100, 25, 3)


class Study(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = model.build(model.ROOT / "data")
        cls.risk = {(r["scenario"], r["company"]): r for r in cls.tables["risk"]}

    def test_baseline(self):
        rows = [r for r in self.tables["risk"] if r["scenario"] == "baseline"]
        self.assertEqual([r["company"] for r in rows], [
            "CoreWeave", "Cerebras", "OpenAI", "Oracle", "Anthropic", "Amazon",
            "NVIDIA", "Alphabet", "Microsoft"])
        self.assertEqual([r["score"] for r in rows],
                         [D(x) for x in "87.5 80 71.25 47.5 45 45 26.25 18.75 17.5".split()])
        for key in ("cash_after_usd_m", "liquid_usd_m", "deficit_over_liquid_pct"):
            self.assertIsNone(self.risk["baseline", "OpenAI"][key])

    def test_scenarios(self):
        self.assertEqual(self.risk["cw_dec_net", "CoreWeave"]["F"], 4)
        self.assertEqual(self.risk["cw_dec_net_and_atm", "CoreWeave"]["F"], 3)
        self.assertEqual(self.risk["cw_dec_net_and_atm", "Cerebras"]["rank"], 1)
        self.assertEqual(self.risk["delay_10pct", "Anthropic"]["cash_after_usd_m"], D("501.4"))
        self.assertEqual(self.risk["openai_f_0", "OpenAI"]["score"], D("51.25"))
        self.assertEqual(self.risk["openai_f_4", "OpenAI"]["score"], D("91.25"))

    def test_grid_coverage(self):
        g = set(model.weight_grid())
        self.assertEqual(len(g), comb(19, 2))
        self.assertTrue(all(sum(w) == 100 and all(x >= 5 and x % 5 == 0 for x in w) for w in g))
        grid = self.tables["rank_grid"]
        cases = {(r["openai_F"], (r["w_F"], r["w_D"], r["w_M"])) for r in grid}
        self.assertEqual(len(cases), len(grid))
        self.assertEqual(cases, set(itertools.product(range(5), g)))
        self.assertEqual(sum(r["leaders_before_tiebreak"] > 1 for r in grid), 52)
        for row in grid:
            self.assertEqual(len({row[f"rank_{i}"] for i in range(1, 10)}), 9)
            if row["openai_F"] <= 2:
                # CW minus CB = (w_F - w_M) / 2, with equal D.
                expected = "CoreWeave" if row["w_F"] > row["w_M"] else "Cerebras"
                self.assertEqual(row["rank_1"], expected)

    def test_grid_summary(self):
        summary = self.tables["rank_frequencies"]
        for group in [0, 1, 2, 3, 4, "pooled"]:
            n = 855 if group == "pooled" else 171
            rows = [r for r in summary if r["openai_F"] == group]
            for j in range(1, 10):
                self.assertEqual(sum(r[f"rank_{j}"] for r in rows), n)
            self.assertEqual(sum(r["top_three"] for r in rows), 3*n)
            self.assertAlmostEqual(sum(r["split_first"] for r in rows), D(n))
        counts = {r["company"]: r["first_after_tiebreak"] for r in rows if r["first_after_tiebreak"]}
        self.assertEqual(counts, {"Cerebras": 378, "CoreWeave": 355, "OpenAI": 122})
        self.assertEqual(max(rows, key=lambda r: r["split_first"])["company"], "CoreWeave")

    def test_balanced_attribution(self):
        for row in self.tables["attribution"]:
            split = [row[k + "_usd_m"] for k in ("peer", "outside", "unassigned")]
            self.assertEqual(sum(split), row["sales_usd_m"])
            self.assertGreaterEqual(min(split), 0)
        a = {(r["sellers"], r["scenario"]): r for r in self.tables["attribution"]}
        self.assertEqual(a["six_Q3", "named"]["sales_usd_m"], D("442627.809"))
        self.assertEqual(a["six_Q3", "named"]["peer_usd_m"], D("10072.4"))
        self.assertEqual(a["six_Q3", "if_cw_A_is_Microsoft"]["peer_usd_m"], D("10951.04"))
        self.assertEqual(a["specialists_Q3", "anthropic_8"]["outside_usd_m"], D("11353.64805"))
        self.assertEqual(a["specialists_Q3", "anthropic_8_plus_consumers"]["outside_usd_m"],
                         D("16353.64805"))

    def test_outside_sensitivity(self):
        b = {(r["period"], r["peer_accounts"], r["rounding_shift_pp"]): r
             for r in self.tables["bounds"]}
        self.assertEqual(b["Q3", 8, 0]["outside_min_pct"], D("66.4"))
        self.assertEqual(b["Q3", 8, D("0.5")]["outside_min_pct"], D("65.6"))
        self.assertEqual(b["9M", 8, 0]["stressed_outside_settlements_usd_m"], D("11706.2"))
        self.assertEqual(b["9M", 16, 0]["stressed_outside_settlements_usd_m"], 0)

    def test_settlement_proxies(self):
        s = {(r["seller"], r["period"], r["measure"]): r["amount_usd_m"]
             for r in self.tables["settlements"]}
        proxy = "settlement_proxy_all_customers"
        self.assertEqual(s["Anthropic", "Q3", proxy], 15184)
        self.assertEqual(s["Anthropic", "9M", proxy], 27868)
        self.assertEqual(s["Anthropic", "9M", "settlement_proxy_gross_ar_crosscheck"], 27867)
        self.assertEqual(s["Cerebras", "Q3", proxy], D("166.483"))
        self.assertEqual(s["Cerebras", "9M", proxy], D("528.027"))
        self.assertEqual(s["Cerebras", "Q3", "noncash_loan_offsets"], D("89.162"))
        self.assertEqual(s["Cerebras", "9M", "closing_principal"], D("829.082"))

    def test_distinct_capital_buckets(self):
        f = {r["category"]: r["amount_usd_m"] for r in self.tables["financing"]}
        self.assertEqual(f["peer_issuer_equity"], 103000)
        self.assertEqual(f["peer_issuer"], D("104004.571"))
        self.assertEqual(f["peer_including_press"], D("134004.571"))
        self.assertEqual(f["outside_issuer_equity"], 39000)

    def test_uk_transactions(self):
        records = {r["subset"]: (r["records"], r["spend_gbp"])
                   for r in self.tables["uk_payments"]}
        self.assertEqual(records["all"], (31, D("5741930.36")))
        self.assertEqual(records["model_developers"], (9, D("22500.92")))
        self.assertEqual(sum(x for k, (_, x) in records.items() if k.startswith("model_developers_")),
                         D("22500.92"))


if __name__ == "__main__":
    unittest.main()
