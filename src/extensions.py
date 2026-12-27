"""Historical, timing and identifiability checks for the paper. All USD inputs are millions."""
import argparse
import csv
from decimal import Decimal as D
from pathlib import Path
from io import StringIO

ROOT = Path(__file__).resolve().parents[1]


def read(file):
    with (ROOT / "data" / (file + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def overlap(total, capital, spending):
    """Sharp feasible range for units in both categories under fungible allocation."""
    if min(total, capital, spending) < 0 or max(capital, spending) > total:
        raise ValueError("Marginals must be nonnegative and no larger than the pool")
    return max(0, capital + spending - total), min(capital, spending)


def compute():
    records = []
    def add(key, value, unit="USDm"):
        records.append([key, str(D(value).quantize(D("0.000001"))), unit])
    history = read("historical")
    diff = base = D(0)
    for row in history:
        a, b = (D(row[k + "_usd_m"]) for k in ("original", "comparison"))
        if row["measure"] == "income_revision":
            base += a
            diff += a - b
        elif row["measure"] == "operating_cash_and_selected_prepay":
            add("adjusted_ocf_" + row["period"], a-b)
        else:
            add("simple_annual_prepay_rate", 200 * (b/a - 1), "percent")
    add("income_before_revision", base)
    add("income_after_revision", base-diff)
    add("revision_share", 100*diff/base, "percent")
    t = {r["id"]: D(r["value_usd_m"]) for r in read("checks")}
    companies = {r["company"]: r for r in read("companies")}
    obs = {r["id"]: D(r["value"]) for r in read("observations")}
    def number(name, col):
        return D(companies[name][col + "_usd_m"])
    def gap(name):
        return number(name,"operating_cash") - number(name,"property_purchases")
    add("aws_two_outside_customers", t["pinterest_remaining_jun"]-t["pinterest_remaining_sep"]
        + t["amplitude_used_sep"]-t["amplitude_used_jun"])
    ocf = t["oracle_ocf_h1"]
    add("oracle_after_purchases",ocf-t["oracle_purchases_h1"])
    add("oracle_without_advance",ocf-t["oracle_purchases_h1"]-t["oracle_advance_h1"])
    add("oracle_advance_share", 100*t["oracle_advance_h1"]/ocf, "percent")
    add("oracle_refundable", t["oracle_refundable_current"]+t["oracle_refundable_noncurrent"])
    add("nvidia_guarantees", sum(v for k,v in t.items() if k.startswith("nvidia_")))
    add("anthropic_minimums",sum(v for k,v in t.items() if k.startswith("anthropic_")))
    add("coreweave_current_debt", t["coreweave_current_recourse"]+t["coreweave_current_nonrecourse"])
    add("coreweave_coverage", number("CoreWeave","operating_income")/t["coreweave_net_interest"], "x")
    q = sum(gap(n) for n in ("Amazon","Alphabet","Microsoft"))
    trailing = gap("Microsoft") + t["microsoft_fy_ocf"] - t["microsoft_fy_purchases"] - t["microsoft_prior_ocf"] + t["microsoft_prior_purchases"]
    add("microsoft_trailing",trailing)
    for n in ("amazon","alphabet"):
        trailing += t[n+"_ocf_ttm"]-t[n+"_purchases_ttm"]
    add("three_cloud_trailing",trailing)
    add("three_cloud_quarter",q)
    for n in ("Microsoft","Anthropic","NVIDIA"):
        add("delay_to_zero_"+n,100*gap(n)/number(n,"exposed_revenue"),"percent")
    for sign, suffix in ((-1,"lower"),(1,"upper")):
        add("peer_rounded_"+suffix,obs["ms_openai"]+obs["cb_openai_q3"]+sign*D("50.05"))
        add("outside_cerebras_"+suffix,number("Cerebras","revenue")*
            (D(companies["Cerebras"]["observed_buyer_pct"])+obs["cb_g42_q3"]+sign)/100)
    for label,amount in zip(("low","high"),overlap(150,60,80)):
        add("hypothetical_overlap_"+label,amount,"example units")
    return records


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    opts=parser.parse_args()
    s=StringIO()
    w=csv.writer(s,lineterminator="\n")
    w.writerow(["result","value","unit"])
    w.writerows(compute())
    path=ROOT/"results"/"extensions.csv"
    if opts.check:
        if not path.exists() or path.read_text(encoding="utf-8") != s.getvalue():
            raise SystemExit("Outdated extensions.csv")
    else:
        path.parent.mkdir(exist_ok=True)
        path.write_text(s.getvalue(), encoding="utf-8")
    print("Verified additional historical, payment and timing calculations.")


if __name__ == "__main__":
    main()
