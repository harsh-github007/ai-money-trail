# Empirical results

[Full paper](../paper/main.pdf) · [Methods](../src/README.md) · [Source register](../data/sources.csv) · [Project overview](../README.md)

## Revenue attribution

The July–September 2026 analysis covers six sellers with a common reporting period, Alphabet, Amazon, Anthropic, Cerebras, CoreWeave and Microsoft. All nine corporate groups remain in scope as potential buyers. The totals include non-AI business lines and sales at multiple stages of production.

| Classification by named buyer | USD billions | Basis |
| --- | ---: | --- |
| Within the nine groups | 10.0724 | Microsoft and Cerebras recognized 10.0 and 0.0724 respectively from OpenAI arrangements. |
| Outside the nine groups | 0.0949 | MBZUAI and G42 together accounted for approximately 45% of Cerebras revenue. |
| Unassigned | 432.4605 | The named-buyer rule leaves the remaining sales unclassified. |
| **Gross revenue** | **442.6278** | Companywide sales across the six sellers. |

The two identified OpenAI relationships represent 2.28% of gross revenue. The unassigned balance can contain both peer and outside sales. The disclosed amounts do not identify the original source of payment or the share of investor capital that returned to suppliers.

[Attribution calculations](attribution.csv) · [Company inputs](../data/companies.csv)

## Anthropic outside revenue bounds

Anthropic reported USD 16.956 billion of quarterly sales. Its five largest customers accounted for approximately 21%. Each customer below the fifth position can represent at most the top-five average of 4.2%. This limits the maximum share attributable to a specified number of peer accounts.

| Maximum peer accounts | Minimum outside share | Minimum outside revenue, USD billions |
| ---: | ---: | ---: |
| 8 | 66.4% | 11.26 |
| 12 | 49.6% | 8.41 |
| 16 | 32.8% | 5.56 |

These conditional estimates reclassify part of the unassigned revenue above. They depend on customer aggregation and rounding. Cash collections also depend on payment timing and noncash offsets.

[Concentration and rounding sensitivity](bounds.csv)

## Financing and settlement

- **Capital transfers.** Selected issuer-confirmed financing within the nine through December 9, 2026 comprises USD 103 billion of equity and USD 1.004571 billion of loan principal. Selected outside investments total USD 39 billion. An additional USD 30 billion reported in the press enters a separate scenario. [Totals](financing.csv) · [Deal records](../data/financing.csv)
- **Service credits.** Cerebras applied USD 175.489 million of service billings against the USD 1,004.571 million OpenAI loan through September. The remaining principal was USD 829.082 million. The offsets reduced debt without generating a second cash receipt. [Settlement calculations](settlements.csv)
- **Outside purchasers.** Three UK public bodies reported 31 selected transactions totaling £5,741,930.36. Nine charges for OpenAI and Anthropic totaled £22,500.92. The sample includes non-AI purchases and cannot support a market-wide estimate. [Totals](uk_payments.csv) · [Buyer records](../data/uk_payments.csv)
- **Enron comparison.** Excluding USD 475 million of selected prepayments reduces reported operating cash flow for the first nine months of 2000 from USD 100 million to negative USD 375 million, holding other items fixed. The paper separately examines the June 2001 transaction. [Historical inputs](../data/historical.csv) · [Additional calculations](extensions.csv)

## Financial pressure

The baseline index weights funding pressure at 40%, customer or business concentration at 35% and operating margin risk at 25%. Scores range from 0 to 100. Higher values indicate greater relative pressure. The [company inputs](../data/companies.csv) use quarters ending in September 2026 except for NVIDIA in October and Oracle in November.

| Rank | Company | Score | Main factors |
| ---: | --- | ---: | --- |
| 1 | CoreWeave | 87.50 | Quarterly property purchases exceeded operating cash by USD 7.47 billion against USD 4.18 billion of liquid assets. |
| 2 | Cerebras | 80.00 | One buyer accounted for about 38% of sales. Operating losses exceeded revenue. |
| 3 | OpenAI | 71.25 | Reported adjusted losses were substantial. The baseline imputes a midpoint funding grade because comparable cash-flow data were unavailable. |
| 4 | Oracle | 47.50 | Gross property purchases exceeded operating cash by USD 24.42 billion. |
| 5= | Anthropic | 45.00 | Positive cash flow after purchases partially offset business concentration and an operating loss. |
| 5= | Amazon | 45.00 | Diversification reduced demand exposure despite substantial capital expenditure. |
| 7 | NVIDIA | 26.25 | High margins and positive cash generation offset data-center concentration. |
| 8 | Alphabet | 18.75 | Cloud revenue accounted for less than one-third of sales. Liquid assets substantially exceeded the quarterly cash deficit. |
| 9 | Microsoft | 17.50 | Operating cash exceeded property purchases despite material exposure to OpenAI. |

The [scenario table](risk.csv) lists Anthropic ahead of Amazon under the demand-concentration tie rule. Both have the same baseline score. The index measures neither default probability nor evidence of misconduct.

## Ranking sensitivity

The grid combines 171 weight allocations with five OpenAI funding grades, yielding 855 deterministic specifications.

| Company | Sole leader | Joint leader | First after tie rule |
| --- | ---: | ---: | ---: |
| CoreWeave | 351 | 42 | 355 |
| Cerebras | 330 | 48 | 378 |
| OpenAI | 122 | 15 | 122 |

There were 803 unique leaders, 51 two-way ties and one three-way tie. The joint-leader column counts each participant in a tie. CoreWeave leads when tied first-place credit is divided equally. Cerebras leads under the specified tie rule. The counts measure sensitivity to model assumptions.

![First-place frequencies under alternative tie rules](leaders.svg)

[All 855 specifications](rank_grid.csv) · [Rank frequencies](rank_frequencies.csv) · [Scoring rules](../src/README.md#ranking-and-sensitivity)
