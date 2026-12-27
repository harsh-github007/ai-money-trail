"""Replicate the study offline with Python 3.9 or later.

Run `python3 src/replicate.py` to regenerate results.
Run `python3 src/replicate.py --check` for a read-only comparison.
All monetary amounts are USD millions except the GBP buyer records.
"""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal as D
from io import StringIO
from pathlib import Path
from typing import Optional


ROOT = Path(__file__).resolve().parents[1]
BASE = (40, 35, 25)
SPECIALISTS = {"Anthropic", "Cerebras", "CoreWeave", "OpenAI"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_rows(folder, filename, key):
    with (folder / filename).open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    require(rows, f"Empty input {filename}")
    for line, row in enumerate(rows, start=2):
        require(None not in row and None not in row.values() and row[key],
                f"Malformed row {filename} at line {line}")
    require(len({r[key] for r in rows}) == len(rows), f"Duplicate {key} in {filename}")
    return rows


@dataclass(frozen=True)
class Firm:
    name: str
    quarter_end: str
    sales: D
    margin_pct: D
    cash_after: Optional[D]
    liquid: Optional[D]
    exposed: D
    observed_buyer_pct: Optional[D]

    @classmethod
    def read(cls, row):
        name = row["company"]
        sales = D(row["revenue_usd_m"])
        exposed = D(row["exposed_revenue_usd_m"])
        require(0 < exposed <= sales, f"Invalid exposure for {name}")
        observed = row["observed_buyer_pct"]
        buyer = D(observed) if observed else None
        require(buyer is None or 0 <= buyer <= 100, f"Invalid buyer share for {name}")
        if name == "OpenAI":
            # Do not interpret missing primary accounting figures as zeros.
            for key in ("operating_income", "operating_cash", "property_purchases",
                        "cash_equivalents", "marketable_securities"):
                require(not row[key + "_usd_m"], "Revisit OpenAI imputation if primary data change")
            margin = D(row["adjusted_margin_pct"])
            cash_after = liquid = None
        else:
            margin = 100 * D(row["operating_income_usd_m"]) / sales
            capex = D(row["property_purchases_usd_m"])
            cash_after = D(row["operating_cash_usd_m"]) - capex
            liquid = D(row["cash_equivalents_usd_m"]) + D(row["marketable_securities_usd_m"])
            require(capex >= 0 and liquid > 0, f"Invalid cash inputs for {name}")
        return cls(name, row["quarter_end"], sales, margin, cash_after, liquid, exposed, buyer)


def funding_grade(cash_after, liquid):
    if cash_after >= 0:
        return 0
    gap = -cash_after
    if 10 * gap <= liquid:
        return 1
    if 4 * gap <= liquid:
        return 2
    return 3 if gap <= liquid else 4


def demand_grade(firm):
    if firm.observed_buyer_pct is not None and firm.observed_buyer_pct >= 25:
        return 4
    if 4 * firm.exposed >= 3 * firm.sales:
        return 3
    return 2 if 3 * firm.exposed >= firm.sales else 1


def margin_grade(margin_pct):
    return sum(margin_pct < cutoff for cutoff in (30, 10, 0, -50))


def grades(firms, openai_f=2, delay_pct=0, cw_proceeds=0):
    """Compute grades and the balances on which the funding grades depend."""
    require(openai_f in range(5) and 0 <= delay_pct <= 100, "Invalid stress parameters")
    out = {}
    for firm in firms.values():
        deferred = firm.exposed * delay_pct / 100
        cash_after = liquid = None
        if firm.cash_after is None:
            funding = openai_f
        else:
            cash_after = firm.cash_after - deferred
            liquid = firm.liquid + (cw_proceeds if firm.name == "CoreWeave" else 0)
            funding = funding_grade(cash_after, liquid)
        vector = (funding, demand_grade(firm), margin_grade(firm.margin_pct))
        out[firm.name] = (vector, cash_after, liquid, deferred)
    return out


def rank(inputs, weights):
    # Integer numerators preserve exact ties throughout the ordering.
    points = {name: sum(w * x for w, x in zip(weights, data[0]))
              for name, data in inputs.items()}
    ordered = sorted(points, key=lambda name: (-points[name], -inputs[name][0][1],
                                               -inputs[name][0][2], name))
    return ordered, points


def risk_cases(firms, obs):
    scenarios = [
        ("baseline", BASE, 2, 0, 0),
        ("delay_10pct", BASE, 2, 10, 0),
        ("cw_dec_net", BASE, 2, 0, obs["cw_net"]),
        ("cw_dec_net_and_atm", BASE, 2, 0, obs["cw_net"] + obs["cw_atm"]),
        ("funding_emphasis", (60, 20, 20), 2, 0, 0),
        ("demand_emphasis", (20, 60, 20), 2, 0, 0),
    ] + [(f"openai_f_{i}", BASE, i, 0, 0) for i in (0, 1, 3, 4)]
    for scenario, weights, guess, delay, proceeds in scenarios:
        inputs = grades(firms, guess, delay, proceeds)
        ordered, points = rank(inputs, weights)
        for position, name in enumerate(ordered, start=1):
            v, cash, liquid, deferred = inputs[name]
            gap_pct = None if liquid is None else 100 * max(0, -cash) / liquid
            yield dict(scenario=scenario, rank=position, company=name, score=D(points[name]) / 4,
                       w_F=weights[0], w_D=weights[1], w_M=weights[2],
                       F=v[0], D=v[1], M=v[2], margin_pct=firms[name].margin_pct,
                       delayed_usd_m=deferred, cash_after_usd_m=cash,
                       liquid_usd_m=liquid, deficit_over_liquid_pct=gap_pct)


def weight_grid():
    for f in range(5, 100, 5):
        for d in range(5, 100 - f, 5):
            yield f, d, 100 - f - d


def sensitivity(firms):
    """Evaluate each weight triple for each possible missing funding grade."""
    detail = []
    counts = defaultdict(Counter)
    for guess in range(5):
        inputs = grades(firms, guess)
        for weights in weight_grid():
            ordered, points = rank(inputs, weights)
            leading = points[ordered[0]]
            n_tied = sum(x == leading for x in points.values())
            row = dict(openai_F=guess, w_F=weights[0], w_D=weights[1], w_M=weights[2],
                       top_score=D(leading) / 4, leaders_before_tiebreak=n_tied)
            for i, name in enumerate(ordered, start=1):
                row[f"rank_{i}"] = name
                for group in (guess, "pooled"):
                    counter = counts[group, name]
                    counter[i] += 1
                    if points[name] == leading:
                        counter["strict" if n_tied == 1 else "shared"] += 1
                        counter["split"] += D(1) / n_tied
            detail.append(row)
    summary = []
    for group in [0, 1, 2, 3, 4, "pooled"]:
        for name in sorted(firms):
            c = counts[group, name]
            places = range(1, len(firms) + 1)
            n = sum(c[i] for i in places)
            ranks = [i for i in places if c[i]]
            summary.append(dict(
                openai_F=group, company=name, cases=n, mean_rank=D(sum(i*c[i] for i in places)) / n,
                min_rank=min(ranks), max_rank=max(ranks), strict_first=c["strict"],
                joint_first=c["shared"], split_first=c["split"],
                first_after_tiebreak=c[1], top_three=sum(c[i] for i in (1, 2, 3)),
                **{f"rank_{i}": c[i] for i in places}
            ))
    return detail, summary


def financing_totals(firms, deals):
    amounts = Counter()
    for row in deals:
        require(row["to_group"] in firms and row["from_group"] != row["to_group"],
                f"Invalid counterparty in {row['deal_id']}")
        side = "peer" if row["from_group"] in firms else "outside"
        label = "_".join((side, row["evidence"], row["instrument"]))
        require(label in {"peer_issuer_loan", "peer_issuer_equity", "peer_press_equity",
                          "outside_issuer_equity"}, f"Unmodeled financing category {label}")
        value = D(row["amount_usd_m"])
        require(value > 0, f"Invalid financing amount in {row['deal_id']}")
        amounts[label] += value
    total = amounts["peer_issuer_equity"] + amounts["peer_issuer_loan"]
    for category in sorted(amounts):
        yield dict(row_type="component", category=category, amount_usd_m=amounts[category])
    yield dict(row_type="subtotal", category="peer_issuer", amount_usd_m=total)
    yield dict(row_type="subtotal", category="peer_including_press",
               amount_usd_m=total + amounts["peer_press_equity"])


def outside_floor(sales, top_five_pct, buyers):
    """Upper bound on sales to k>=5 buyers uses their mean <= the top-five mean."""
    require(sales >= 0 and 0 <= top_five_pct <= 100 and buyers >= 5, "Invalid bound inputs")
    return sales * max(0, 500 - top_five_pct * buyers) / 500


def bounds(firms, obs):
    deduction = (obs["ant_close_net"] + obs["ant_close_allow"] + obs["ant_open_def_used"]
                 + obs["ant_writeoffs"])
    for period, sales, top in [
        ("Q3", firms["Anthropic"].sales, 100 - obs["ant_outside_five"]),
        ("9M", obs["ant_sales_9m"], obs["ant_top_five"]),
    ]:
        for buyers in (8, 12, 16):
            for rounding in (D("0"), D("0.5")):
                outside = outside_floor(sales, top + rounding, buyers)
                # Extreme 9M scenario assigns all AR, opening advances used and losses to outsiders.
                gross = max(0, outside - deduction) if period == "9M" else None
                yield dict(period=period, peer_accounts=buyers, rounding_shift_pp=rounding,
                           top_five_pct=top + rounding, sales_usd_m=sales,
                           peer_max_usd_m=sales - outside, outside_min_usd_m=outside,
                           outside_min_pct=100 * outside / sales,
                           stressed_outside_settlements_usd_m=gross)


def attribution(firms, obs):
    """Conditional allocations. Only the named rows use seller disclosures alone."""
    def allocation(group, case, sales, peers, outside):
        unknown = sales - peers - outside
        require(min(peers, outside, unknown) >= 0, f"Invalid attribution for {group}")
        return dict(sellers=group, scenario=case, sales_usd_m=sales, peer_usd_m=peers,
                    outside_usd_m=outside, unassigned_usd_m=unknown,
                    outside_pct=100 * outside / sales, peer_pct=100 * peers / sales,
                    peer_if_all_unassigned_inside_usd_m=peers + unknown)

    cb = firms["Cerebras"]
    outside_cb = cb.sales * (cb.observed_buyer_pct + obs["cb_g42_q3"]) / 100
    outside_9m = obs["cb_sales_9m"] * (obs["cb_mbzuai_9m"] + obs["cb_g42_9m"]) / 100
    peer_cb = obs["cb_openai_q3"]
    yield allocation("Cerebras_Q3", "named", cb.sales, peer_cb, outside_cb)
    yield allocation("Cerebras_9M", "named", obs["cb_sales_9m"], obs["cb_openai_9m"], outside_9m)
    yield allocation("Microsoft_Q3", "named", firms["Microsoft"].sales, obs["ms_openai"], 0)

    six = [x for x in firms.values() if x.quarter_end == "2026-09-30" and x.name != "OpenAI"]
    require(len(six) == 6, "Expected six reporting firms in September")
    total_six = sum(x.sales for x in six)
    peer_six = peer_cb + obs["ms_openai"]
    yield allocation("six_Q3", "named", total_six, peer_six, outside_cb)
    # Customer A's comparative share matches Microsoft's disclosed prior share.
    # It cannot establish continuity of that customer's identity across years.
    if obs["cw_a_prior"] == obs["cw_ms_prior"]:
        peer_inference = firms["CoreWeave"].sales * obs["cw_a"] / 100
        yield allocation("six_Q3", "if_cw_A_is_Microsoft", total_six, peer_six + peer_inference, outside_cb)

    total_four = sum(firms[n].sales for n in SPECIALISTS)
    yield allocation("specialists_Q3", "named", total_four, peer_cb, outside_cb)
    for k in (8, 12, 16):
        a = outside_floor(firms["Anthropic"].sales, 100 - obs["ant_outside_five"], k)
        consumer = firms["OpenAI"].sales * obs["oa_consumer"] / 100
        yield allocation("specialists_Q3", f"anthropic_{k}", total_four, peer_cb, outside_cb + a)
        yield allocation("specialists_Q3", f"anthropic_{k}_plus_consumers",
                         total_four, peer_cb, outside_cb + a + consumer)


def settlements(firms, obs, deals):
    """Calculate separate bridges. Amounts across rows overlap and cannot be summed."""
    def quarter(key):
        return obs[key + "_9m"] - obs[key + "_h1"]

    def entry(seller, period, measure, amount):
        return dict(seller=seller, period=period, measure=measure, amount_usd_m=amount)

    for name, prefix in [("Anthropic", "ant"), ("Cerebras", "cb")]:
        for period in ("Q3", "9M"):
            def amount(line):
                key = prefix + "_" + line
                return quarter(key) if period == "Q3" else obs[key + "_9m"]

            sales = firms[name].sales if period == "Q3" else amount("sales")
            gross = sales + amount("ar") + amount("def")
            if name == "Cerebras":
                # Noncash offsets and interest were already excluded from deferrals.
                gross += obs["cb_warrants_" + period.lower()] + amount("deposits")
            else:
                require(sales == amount("sales"), "Anthropic sales bridge mismatch")
            net = amount("ocf") - amount("capex")
            if period == "Q3":
                require(net == firms[name].cash_after, f"{name} cash bridge mismatch")
            yield entry(name, period, "settlement_proxy_all_customers", gross)
            yield entry(name, period, "operating_cash_less_property", net)

    ar_open = obs["ant_open_net"] + obs["ant_open_allow"]
    ar_close = obs["ant_close_net"] + obs["ant_close_allow"]
    roll = obs["ant_sales_9m"] + obs["ant_def_9m"] + ar_open - ar_close - obs["ant_writeoffs"]
    yield entry("Anthropic", "9M", "settlement_proxy_gross_ar_crosscheck", roll)
    market = (obs["ant_market_9m"] * obs["ant_sales_9m"]
              - obs["ant_market_h1"] * obs["ant_sales_h1"]) / 100
    yield entry("Anthropic", "Q3", "marketplace_revenue_proxy", market)

    opening = next(D(d["amount_usd_m"]) for d in deals if d["deal_id"] == "openai_cb")
    closing = opening - obs["cb_offsets_9m"] - obs["cb_repaid"]
    require(closing == obs["cb_principal"], "Cerebras loan bridge mismatch")
    deferred = obs["cb_close_def"] - obs["cb_open_def"] - obs["cb_offsets_9m"] - obs["cb_interest"]
    require(deferred == obs["cb_def_9m"], "Cerebras deferred revenue bridge mismatch")
    yield entry("Cerebras", "Q3", "noncash_loan_offsets", quarter("cb_offsets"))
    yield entry("Cerebras", "9M", "noncash_loan_offsets", obs["cb_offsets_9m"])
    yield entry("Cerebras", "9M", "closing_principal", closing)
    yield entry("Cerebras", "9M", "cash_flow_deferral_crosscheck", deferred)
    implied = obs["ms_openai"] + obs["ms_openai_ar_open"] - obs["ms_openai_ar_close"]
    yield entry("Microsoft", "Q3", "if_only_billings_and_cash_change_OpenAI_AR", implied)


def public_sample(rows):
    def group(name, chosen):
        total = sum(D(r["amount_gbp"]) for r in chosen)
        return dict(subset=name, records=len(chosen), spend_gbp=total)

    labs = [r for r in rows if r["group"] in {"OpenAI", "Anthropic"}]
    yield group("all", rows)
    yield group("model_developers", labs)
    for month in sorted({r["date"][:7] for r in labs}):
        yield group("model_developers_" + month, [r for r in labs if r["date"].startswith(month)])
    for name in sorted({r["group"] for r in rows}):
        yield group(name, [r for r in rows if r["group"] == name])


def build(folder):
    company_rows = load_rows(folder, "companies.csv", "company")
    firms = {r["company"]: Firm.read(r) for r in company_rows}
    obs_rows = load_rows(folder, "observations.csv", "id")
    obs = {r["id"]: D(r["value"]) for r in obs_rows}
    deals = load_rows(folder, "financing.csv", "deal_id")
    uk = load_rows(folder, "uk_payments.csv", "transaction_id")
    sources = load_rows(folder, "sources.csv", "key")
    keys = {r["key"] for r in sources}
    for row in company_rows + obs_rows + deals:
        cited = row["source_keys"].split()
        require(cited and keys.issuperset(cited), f"Missing source for {row}")
    require({r["url"] for r in uk} <= {r["url"] for r in sources}, "Missing UK payment source")
    grid, freq = sensitivity(firms)
    return {
        "risk": list(risk_cases(firms, obs)),
        "rank_grid": grid,
        "rank_frequencies": freq,
        "financing": list(financing_totals(firms, deals)),
        "bounds": list(bounds(firms, obs)),
        "attribution": list(attribution(firms, obs)),
        "settlements": list(settlements(firms, obs, deals)),
        "uk_payments": list(public_sample(uk)),
    }


def display(v):
    if isinstance(v, D):
        return format(v, ".8f").rstrip("0").rstrip(".")
    return v


def csv_text(table):
    stream = StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(table[0]), lineterminator="\n")
    writer.writeheader()
    for row in table:
        writer.writerow({k: display(v) for k, v in row.items()})
    return stream.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check existing CSVs without writing.")
    parser.add_argument("--data", type=Path, default=ROOT / "data", help="Input CSV directory")
    parser.add_argument("--output", type=Path, default=ROOT / "results", help="Result directory")
    args = parser.parse_args()
    if args.data.resolve() == args.output.resolve():
        parser.error("Choose different data and output directories to protect the inputs.")
    tables = build(args.data)
    if not args.check:
        args.output.mkdir(exist_ok=True, parents=True)
    stale = []
    for name, table in tables.items():
        path = args.output / (name + ".csv")
        result = csv_text(table)
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != result:
                stale.append(path.name)
        else:
            path.write_bytes(result.encode("utf-8"))
    if stale:
        raise SystemExit("Missing or stale output: " + ", ".join(stale))
    action = "Verified" if args.check else "Wrote"
    print(f"{action} {len(tables)} tables including {len(tables['rank_grid'])} ranking scenarios.")


if __name__ == "__main__":
    main()
