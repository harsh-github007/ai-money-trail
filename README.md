# Who Pays for AI?

**[Harsh Raj](https://github.com/harsh-github007)** · Research Contributor, AI Money Trail Research Project

[One-page illustrated guide](paper/quick-guide.pdf) · [Full paper](paper/main.pdf) · [Results for all nine companies](results/README.md) · [Download everything](https://github.com/harsh-github007/ai-money-trail/archive/refs/heads/main.zip)

**If a computer company gives an AI team money, and the team rents computers from that same company, how much of the original money came back?**

## Imagine a game booth at your school fair

A computer shop puts **&#36;6** into your booth. Kids buy **&#36;9** of tickets. You put all **&#36;15** in a jar. Then you pay the shop **&#36;8** to rent computers.

| One &#36;8 receipt | From the shop's &#36;6 | From the kids' &#36;9 | Left in the jar |
| --- | ---: | ---: | ---: |
| Use ticket money first | &#36;0 | &#36;8 | &#36;7 |
| Use the shop's money first | &#36;6 | &#36;2 | &#36;7 |

Both stories fit the receipt. **Anywhere from &#36;0 to &#36;6 of the shop's money could have come back.** We know who got paid. We need more clues to know where the dollars came from.

Try changing the rent to **&#36;12**. The kids only paid &#36;9, so now at least &#36;3 must come from the shop. To play with the numbers, unzip the [project](https://github.com/harsh-github007/ai-money-trail/archive/refs/heads/main.zip) and open **ledger.html** in a browser. The puzzle and all four research views work offline.

## What happened with the nine companies?

Some make chips. Some rent out powerful computers. Some build AI tools. They can help fund each other and sell each other real products. Someone outside the nine, such as a school buying an AI tool, is like a kid buying a ticket.

| Question | What the study found |
| --- | --- |
| Who bought from another group member? | Microsoft and Cerebras counted about **&#36;10.07 billion** in sales linked to OpenAI in July–September 2026. That is 2.28% of the &#36;442.63 billion in total sales we compared across six sellers. [See what remains unknown.](results/README.md#who-bought-what) |
| What about customers outside the group? | For Anthropic, the lowest outside sales we can work out are **about &#36;11.26 billion** if each of the other eight companies has one customer account. Allow 16 accounts between them and that minimum drops to **&#36;5.56 billion**. [See the math.](results/README.md#how-can-we-count-customers-whose-names-are-secret) |
| Who helped fund whom? | We found **about &#36;104 billion** in selected loans and investments between group members in 2026 through December 9. This covers a longer time and measures something different from sales. [See the deals.](data/financing.csv) |
| Did money change hands twice? | OpenAI lent Cerebras money. Cerebras then did computer work that reduced its debt by **&#36;175.489 million** through September. Think of paying back a &#36;5 loan by washing a friend's bike. Your debt falls while the cash in your pocket stays the same. [See the calculation.](results/settlements.csv) |

The public records leave many buyers unnamed. **We cannot calculate one percentage for how much money went in circles across all nine.** An unnamed buyer could be an ordinary shopper. The sales total includes ads, shopping and other products beyond AI.

## Why compare this with Enron?

Imagine you get &#36;10 today and promise to give back &#36;11 later. Writing “sale” on the envelope does not change how that deal works. In one Enron deal, several complicated promises canceled out. Enron got &#36;249.5 million up front and owed &#36;255.6 million six months later. That worked like a loan. [Read the SEC account.](https://www.sec.gov/enforcement-litigation/administrative-proceedings/34-48230)

The lesson is to check what each side actually gave, received and promised. Renting a working computer provides something useful. The evidence in this study does **not** establish fraud by any of the nine companies.

## Who could feel the most pressure?

We asked three questions. Can the company cover its spending? Does it rely on a few buyers or one kind of business? Does it earn enough to cover the cost of running the business?

**CoreWeave, Cerebras and OpenAI** scored highest in the starting case, in that order. They were also the only companies that ever took first place across 855 ways of scoring. The leader changes as we change the rules. Anthropic and Amazon tied at 45 in the starting case. A score of 45 does **not** mean a 45% chance of failing.

[Read all nine scores and the reasons](results/README.md#how-did-each-company-score) · [Check all 855 cases](results/rank_grid.csv) · [See the grading rules](src/README.md#ranking-and-sensitivity)

## Explore the research

- **Read** the [paper](paper/main.pdf) or edit the [LaTeX manuscript](paper/main.tex). The last page is the [school fair puzzle](paper/quick-guide.pdf).
- **Explore** the [interactive file](ledger.html). Download it and open it locally to try the puzzle, change the scores or check 31 UK purchases. The file uses its own copy of the data. Changes to CSVs do not update it.
- **Check** the [source register](data/sources.csv), [results guide](results/README.md) and [calculation instructions](src/README.md).

Independent working paper, version 1.1, December 27, 2026. Evidence cutoff December 24, 2026. Version 1.1 adds the school fair explanation and results guide. The numerical results are unchanged. The paper uses IEEE formatting and has not been reviewed or accepted by IEEE.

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
tectonic quick-guide.tex
```

The numerical tables in the manuscript are typeset snapshots. If you change the inputs, review them against the regenerated outputs before citing a different version.

## Provenance and citation

- [Source register](data/sources.csv) includes SEC accession numbers, filing dates, table locations and direct URLs. The paper links each reference through its title. Dates for earnings exhibits can differ from underlying quarter ends.
- The UK spending sample uses public data from the Department for Education, Department for Transport and Department for Work and Pensions. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Reference numbers are text, including any leading zeros.
- [Citation metadata](CITATION.cff) identifies the project and version. Please specify the version and assumptions when using results. For corrections, cite the filing, page, period and input row concerned.
- OpenAI Codex assisted with source retrieval, drafting, implementation, verification and typesetting. The analysis is exploratory and has not received an independent financial audit.
