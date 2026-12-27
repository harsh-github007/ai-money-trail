# What the numbers tell us

[School fair puzzle](../paper/quick-guide.pdf) · [Full paper](../paper/main.pdf) · [Source register](../data/sources.csv) · [Home](../README.md)

The nine companies form a group for this study. Think of drawing a circle around their names. A sale between two names inside the circle is an **inside sale**. An **outside sale** has a buyer beyond the circle. Sometimes we know a sale happened but cannot place its buyer. We leave that sale **unknown**.

## Who bought what?

Six sellers gave us figures we could compare for July through September 2026. They were Alphabet, Amazon, Anthropic, Cerebras, CoreWeave and Microsoft. Any of the nine could still be the buyer. This table uses only the buyers the paper could match by name.

| Part of the total | US dollars, billions | Where it came from |
| --- | ---: | --- |
| Inside sales we could name | 10.0724 | Microsoft reported 10.0 and Cerebras reported 0.0724 from their OpenAI arrangements. |
| Outside sales we could name | 0.0949 | A university and G42 together accounted for about 45% of Cerebras sales. |
| Unknown under this rule | 432.4605 | These sales include things like shopping and advertising. The rule needs buyer names. |
| **All six sellers** | **442.6278** | Add the three rows above. These are companywide sales, including businesses outside AI. |

**About &#36;2.28 per &#36;100** of these sales could be linked to those two OpenAI relationships. It would be a mistake to call the other &#36;97.72 outside money. We also cannot tell from a sale when the buyer paid or where the money came from.

The same computer chip may help a company sell computer time, which helps another sell an app. Adding all three sales counts several steps along the way. A person buying the app paid only once. [Sales calculations](attribution.csv) · [Company figures](../data/companies.csv)

## How can we count customers whose names are secret?

Anthropic reported roughly &#36;16.956 billion of sales in those three months. The five largest customers together bought about 21 out of every 100 dollars of sales.

1. Divide 21 by 5. The top five averaged 4.2 each. Even the smallest of those five could be no bigger than that average.
2. Any customer below the top five bought at most that much. Eight accounts together could therefore buy at most **21 + 3 × 4.2 = 33.6** out of 100.
3. That leaves at least **66.4 out of 100** for outsiders if the other eight companies use at most eight accounts in total. Multiply &#36;16.956 billion by 0.664 to get about **&#36;11.26 billion**.

| Maximum accounts for the other eight companies | Minimum outside share using 21% | Minimum outside sales |
| ---: | ---: | ---: |
| 8 | 66.4% | &#36;11.26 billion |
| 12 | 49.6% | &#36;8.41 billion |
| 16 | 32.8% | &#36;5.56 billion |

The business did not change between rows. We changed what we allowed for buyers using several accounts. The reported 21% is rounded. These are estimates based on assumptions. They describe sales, and we still need payment records to learn how much cash arrived. [Account and rounding tests](bounds.csv)

The two ways of counting above overlap. These outside estimates help explain part of the unknown sales in the first table. **Do not add them to total sales.**

## Where did cash move?

- **Money to help a company grow.** Selected deals between the nine included &#36;103 billion of ownership investments and a loan of about &#36;1.005 billion through December 9, 2026. The study also found &#36;39 billion from selected outside investors. Neither list covers every deal. A separate &#36;30 billion press report is excluded from the main figure. [Funding totals](financing.csv) · [Deal list](../data/financing.csv)
- **Work that paid down a loan.** OpenAI lent Cerebras &#36;1,004.571 million. Through September, Cerebras paid off &#36;175.489 million through credits for services. That left **&#36;829.082 million** of the original amount owed. Counting the service credits as fresh cash would count the money twice. [Payments and credits](settlements.csv)
- **Customers we can see.** Three UK government bodies published spending records. The sample has 31 purchases worth £5,741,930.36. Nine charges for OpenAI and Anthropic total £22,500.92. Some other purchases cover services beyond AI. These records show outside buyers exist. They cannot tell us what all customers spent worldwide. [Buyer totals](uk_payments.csv) · [Individual records](../data/uk_payments.csv)
- **A historical check.** Enron reported &#36;100 million of cash from business operations for the first nine months of 2000. Removing &#36;475 million of selected advance payments changes that to **negative &#36;375 million**. This exercise changes just one item. The separate 2001 deal in the paper shows how promises can cancel out and leave a loan. [Historical figures](../data/historical.csv) · [Calculation checks](extensions.csv)

## How did each company score?

The starting score gives 40 points to covering spending, 35 to relying on a few buyers or one business, and 25 to how much profit or loss the business makes from its sales. The more pressure, the higher the score. Each row uses the quarter shown in [the inputs](../data/companies.csv). NVIDIA ends in October and Oracle in November. The others end in September 2026.

| Place | Company | Points out of 100 | What mattered most |
| ---: | --- | ---: | --- |
| 1 | CoreWeave | 87.50 | Its spending on equipment and other long-lived assets exceeded cash from the business by &#36;7.47 billion. It had &#36;4.18 billion in cash and easily sold investments at quarter end. |
| 2 | Cerebras | 80.00 | One buyer accounted for about 38% of sales. The company also lost money running its business. |
| 3 | OpenAI | 71.25 | Reported losses were large. Comparable cash figures were missing, so we used the middle funding grade and tested every other grade too. |
| 4 | Oracle | 47.50 | Large purchases left a &#36;24.42 billion gap after cash from operations. |
| 5= | Anthropic | 45.00 | It had money left after equipment purchases but relied on one line of business and reported an operating loss. |
| 5= | Amazon | 45.00 | It spent heavily on equipment and property. Its many businesses spread the pressure. |
| 7 | NVIDIA | 26.25 | Data centers made up most sales. High profits and cash generation helped offset this dependence. |
| 8 | Alphabet | 18.75 | Cloud sales were less than one-third of all sales. Its cash and investments were large compared with its spending gap. |
| 9 | Microsoft | 17.50 | Its operations brought in more cash than it spent on property and equipment, even with large sales linked to OpenAI. |

The CSV lists Anthropic ahead of Amazon because it breaks ties first by dependence on buyers or one business. The scores are equal. **The points measure pressure. They do not give the chance of a company failing or tell us whether it cheated.** [Starting scores and stress tests](risk.csv)

## Why try 855 ways?

We tried 171 ways to divide the points among the three questions. For each one, we tried five possible funding grades for OpenAI. That gives **171 × 5 = 855** combinations. Only three companies ever had the highest score.

| Company | Highest score alone | Tied for highest | Listed first after breaking ties |
| --- | ---: | ---: | ---: |
| CoreWeave | 351 | 42 | 355 |
| Cerebras | 330 | 48 | 378 |
| OpenAI | 122 | 15 | 122 |

There were 803 clear leaders and 52 ties. Several companies share each tie, so the middle column counts each tie more than once. Give each tied company an equal part of one point and CoreWeave leads. Apply the paper's tie rule and Cerebras leads. The three names are more stable than their order. These are different scoring rules applied to the same data. We did not watch 855 future events happen.

![Cerebras leads when the tie rule decides. CoreWeave leads when ties are shared.](leaders.svg)

[All 855 rows](rank_grid.csv) · [Rank counts](rank_frequencies.csv) · [Exact scoring method](../src/README.md#ranking-and-sensitivity) · [Back to project](../README.md)
