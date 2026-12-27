# Who Pays for AI?

**Customer demand, capital flows and financial exposure across nine firms**

**[Harsh Raj](https://github.com/harsh-github007)** · Research Contributor, AI Money Trail Research Project

[Read the paper (PDF)](paper/main.pdf) · [Results and rankings](results/README.md) · [LaTeX manuscript](paper/main.tex) · [Data and methods](src/README.md) · [Source register](data/sources.csv) · [All 855 cases](results/rank_grid.csv) · [Download project](https://github.com/harsh-github007/ai-money-trail/archive/refs/heads/main.zip)

This study examines customer demand, supplier financing and financial pressure across nine AI companies. It separates recognized revenue, cash settlements and capital transfers, derives bounds on sales to unnamed customers and compares the evidence with an Enron transaction that functioned as borrowing.

**Independent working paper, version 1.2.** December 27, 2026. Evidence cutoff December 24, 2026. Typeset with IEEEtran. No IEEE review, acceptance or endorsement is claimed.

## Findings

| Measurement | Result | Evidence and interpretation |
| --- | ---: | --- |
| Named peer sales, Jul–Sep 2026 | ~&#36;10.07bn | [Microsoft](https://www.sec.gov/Archives/edgar/data/789019/000119312526436133/msft-20260930.htm) and [Cerebras](https://www.sec.gov/Archives/edgar/data/2021728/000162828026073494/cbrs-20260930.htm) recognized these sales to OpenAI. Settlement dates and funding sources differ. |
| Selected peer capital, 2026 through Dec 9 | ~&#36;104.00bn | [Identified deals](data/financing.csv) include &#36;103bn in equity and a &#36;1.004571bn loan. The additional &#36;30bn reported in the press is a separate sensitivity. |
| Outside revenue at Anthropic, Jul–Sep | ~&#36;11.26bn minimum under one account per peer | The [concentration disclosure](https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm) yields ~&#36;5.56bn if 16 peer accounts are allowed instead. |
| Bills credited against a customer loan | &#36;175.489m | [Cerebras](https://www.sec.gov/Archives/edgar/data/2021728/000162828026073494/cbrs-20260930.htm) reduced principal through September. Counting those bills again as cash would duplicate the advance. |
| Outside-buyer records, Jul–Sep | £5,741,930.36 | [31 selected UK transactions](data/uk_payments.csv) include nine charges totaling £22,500.92 for the two model developers. The sample includes non-AI purchases. |

Sales, financing and payments cover different periods and can overlap. Adding them would double count some transactions. The evidence does not identify a network-wide percentage of recycled cash or establish fraud by any of the nine firms.

## What changes the ranking?

![Chart comparing ordered and equally split first-place counts for CoreWeave, Cerebras and OpenAI](results/leaders.svg)

Only **CoreWeave, Cerebras and OpenAI** rank first in any of the 855 specifications. The baseline weights funding pressure at 40%, customer or business concentration at 35% and margin risk at 25%. Anthropic and Amazon tie at 45 points. The [results table](results/README.md#financial-pressure) reports all nine scores. These scores measure relative exposure and do not estimate default probabilities. OpenAI lacks comparable cash-flow data. Its funding grade varies from zero to four in the grid. Each quarter-end balance stays fixed in the grid. Separate [stress runs](results/risk.csv) simulate delayed collections and CoreWeave's later financing.

[Read the exact grading rules](src/README.md#ranking-and-sensitivity) or download [the interactive ledger](ledger.html) and open the saved HTML file locally. The snapshot works offline and lets you change the assumptions. Source links require a connection. It does not re-read modified CSVs.

## Replicate the study

Python 3.9 or later is sufficient for the calculations. No keys or package installation are needed. From the repository root run

```sh
python3 src/replicate.py --check
python3 src/extensions.py --check
python3 -m unittest discover -s tests -v
```

To regenerate the calculation tables and graphics, run

```sh
python3 src/replicate.py
python3 src/extensions.py
python3 src/figure.py
python3 src/plot.py
```

[Historical inputs](data/historical.csv) distinguish revised income from selected prepay adjustments. [Additional checks](data/checks.csv) supply the trailing-year, concentration and contract calculations in [extensions.csv](results/extensions.csv). The [methods guide](src/README.md) explains the remaining inputs and outputs. All input values are manually transcribed from linked public disclosures. The tests check calculations and data consistency. Rechecking the documents is necessary to validate the transcriptions.

### Build the PDF

The compiled paper is included. For a fresh build, use Tectonic with IEEEtran, or XeLaTeX with a current TeX distribution. The first Tectonic run may download TeX resources. The document uses Times New Roman when available and falls back to TeX Gyre Termes or the engine default.

```sh
cd paper
tectonic main.tex
```

The numerical tables in the manuscript are typeset snapshots. If you change the inputs, review them against the regenerated outputs before citing a different version.

## Provenance and citation

- [Source register](data/sources.csv) includes SEC accession numbers, filing dates, table locations and direct URLs. The paper links each reference through its title. Dates for earnings exhibits can differ from underlying quarter ends.
- The UK spending sample uses public data from the Department for Education, Department for Transport and Department for Work and Pensions. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Reference numbers are text, including any leading zeros.
- [Citation metadata](CITATION.cff) identifies the project and version. Please specify the version and assumptions when using results. For corrections, cite the filing, page, period and input row concerned.
- OpenAI Codex assisted with source retrieval, drafting, implementation, verification and typesetting. The analysis is exploratory and has not received an independent financial audit.
