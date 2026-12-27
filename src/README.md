# Reproducing the estimates

Use Python 3.9 or later. The program uses only the standard library. It does not
download data, use credentials, run network requests or sample random numbers.
Run these commands at the repository root.

```sh
python3 src/replicate.py --check
python3 -m unittest discover -s tests -v
```

The first command reconstructs eight tables in memory and checks them against
the published CSVs. It exits unsuccessfully on a mismatch. The second exercises
the grade boundaries, accounting identities, rank counts and source coverage.
Passing these tests establishes numerical consistency. The linked sources
remain necessary for checking the underlying disclosures.

To write results to a separate directory, use

```sh
python3 src/replicate.py --output my-results
```

Running without options rewrites the eight tables in `results/`. The
`--data` option accepts a directory with the same five CSV filenames and
headers as the study inputs. Changing a primitive may require changing another
record to preserve quarterly and nine-month accounting identities.

## Inputs

Monetary values ending in `_usd_m` and observations labeled `USDm` use millions
of US dollars. Divide by 1,000 for billions. The buyer sample stays in pounds
sterling throughout. Percentages use percentage points, so 38 means 38%.
Blank accounting inputs represent missing data. All model calculations use
base-ten decimal arithmetic or integers. CSV output retains up to eight digits
after the decimal point for reproducibility. The precision of a rounded
customer share or a press estimate remains limited by its source.

| Input | Interpretation |
|---|---|
| [companies.csv](../data/companies.csv) | One operating quarter per group. The balance sheet date is `quarter_end`. Operating cash is signed. Gross property purchases use positive outlay amounts. Cash and equivalents exclude restricted balances. The securities column includes short-term investments. |
| [observations.csv](../data/observations.csv) | Accounting and attribution inputs. Q3, H1 and 9M cover July–September, January–June and January–September of the calendar year shown. Cash flow adjustments carry the signs used in cash flow statements. |
| [financing.csv](../data/financing.csv) | Selected gross investments and loans, grouped by funder and recipient. Periods are calendar dates, calendar quarters or the reporting year. A completion date may cover multiple tranches. |
| [uk_payments.csv](../data/uk_payments.csv) | Buyer records from three UK entities. Keep `transaction_id` as text to preserve leading zeros. Equal amounts with different references count separately. |
| [sources.csv](../data/sources.csv) | Source index. Split `source_keys` in each financial input on spaces and join to `key`. The UK sample links by URL. |

## Reading the tables

### Attribution, settlements and financing

* [attribution.csv](../results/attribution.csv) partitions each seller set into
  revenue assigned to peers, revenue assigned outside and sales left unresolved.
  A zero allocation indicates no amount credited by the specified rule.
  `peer_if_all_unassigned_inside_usd_m` is the mechanical exposure if every
  unresolved dollar were assigned to peers. The six-company calculation uses
  September reporters and excludes OpenAI as a seller. The four-company set
  includes OpenAI, Anthropic, CoreWeave and Cerebras. All nine still count as
  group members when identifying buyers. Seller sets overlap.
* The conditional CoreWeave row adds 24% of sales to peers only in the
  scenario that customer A was Microsoft. The prior-year 67% match motivates
  the scenario. It does not prove identity. Consumer scenarios apply an
  approximate OpenAI revenue mix reported after quarter end to the entire
  quarter and count each such sale as external.
* [bounds.csv](../results/bounds.csv) uses the fact that the average revenue
  share of the largest *k* buyers cannot exceed the top-five mean for *k* ≥ 5.
  At most *k* peer accounts and top-five share *s* imply outside revenue of at
  least `sales × max(0, 1 − k × s / 5)`, with *s* expressed as a fraction.
  Extra rows raise the reported top-five share by 0.5 percentage points.
  The nine-month stress deducts all closing gross receivables, revenue from
  opening deferrals and write-offs from the outside floor, clipping at zero.
  The result requires every remaining sale to have been settled in cash before
  platform fees and all unpaid sums to appear in receivables.
* [settlements.csv](../results/settlements.csv) adds the signed receivable and
  deferral adjustments to revenue. Cerebras also requires a warrant add-back
  and the signed change in deposits. Its deferral adjustment already excludes
  the loan offsets and noncash financing interest. The separate loan bridge
  subtracts offsets and cash principal payments from the original advance.
  Microsoft's OpenAI scenario assumes receivables move only with billings and
  cash payments and that revenue equals billings. These are conditional
  estimates. Marketplace volume measures the channel, which can serve either
  kind of buyer. The settlement rows overlap.
* [financing.csv](../results/financing.csv) classifies each funder by whether
  it appears in the nine-group sample. The issuer subtotal uses only
  company-supported purchases and loan principal. A separate sensitivity
  adds the NVIDIA investment in OpenAI reported in the press. The two
  subtotals overlap. No amount in this file enters the sales calculation.
* [uk_payments.csv](../results/uk_payments.csv) reports overlapping subsets of
  the spending sample. The model-developer subset uses OpenAI and Anthropic.
  These sums cannot establish a worldwide outside-customer share.

### Ranking and sensitivity

[risk.csv](../results/risk.csv) stores each score and the three grades.
For each firm calculate cash after investment as operating cash less gross
purchases and any modeled receipt delay. Divide the positive shortfall, if
any, by cash plus securities to measure funding pressure. Exposed revenue is
the business line in the companies file, which may include non-AI activity.

| Grade | Funding (F) | Demand (D) | Operating margin (M) |
|---|---|---|---|
| 0 | No deficit | Unused | At least 30% |
| 1 | Above 0% through 10% | Exposed sales below one-third | 10% to below 30% |
| 2 | Above 10% through 25% | At least one-third and below 75% | 0% to below 10% |
| 3 | Above 25% through 100% | At least 75% | −50% to below 0% |
| 4 | Above 100% | Observed individual buyer at 25% or more | Below −50% |

Demand grade 4 overrides the business mix criterion. A missing buyer share
uses business mix alone. OpenAI uses a reported adjusted margin and an assumed
funding grade of 2 in the baseline. The 10% delay sensitivity withholds
one-tenth of exposed quarterly revenue with costs fixed. OpenAI's resulting
cash balance remains unknown. The two CoreWeave cases add the December net
offering proceeds alone and then those proceeds plus other share sales to
September liquidity while ignoring intervening movements.

The score equals `(w_F × F + w_D × D + w_M × M) / 4`. Weights are percentage
points summing to 100. The baseline is 40, 35 and 25. Higher scores rank
first. Exact ties resolve in favor of higher D, then higher M, then
alphabetical company name.

[rank_grid.csv](../results/rank_grid.csv) contains every positive weight triple
in five-point steps. Splitting 20 units across three positive integers yields
19 choose 2, or 171 triples. Five possible OpenAI funding grades yield 855
cases. Each uses the original quarter-end cash figures.

[rank_frequencies.csv](../results/rank_frequencies.csv) groups those cases by
OpenAI funding grade and adds a pooled summary. Rank columns count cases
after tie-breaking. Strict wins exclude ties. Joint wins credit each tied
leader once. Split credit divides a tied win equally among all leaders.
A firm's split credit therefore includes all its strict wins. These are
frequencies under a chosen design. They do not measure the probability of
default or of future investment losses.
