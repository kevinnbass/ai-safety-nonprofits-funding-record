# On December 31, 2025 Public First Action had $48,947. Eight weeks later it had put $5.5 million into super PACs

![Eight weeks on one scale: $48,947 of cash on December 31, 2025, and $5,500,000 given to three super PACs from February 17 to 24, 2026. Between them, on February 12, Anthropic announced $20 million for the group](CARD.png)

Public First Action is a nonprofit that wants rules for AI companies. Brad Carson runs it. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. This page puts the group's own tax return for 2025 beside its first payments to its three super PACs, as those reported them to the Federal Election Commission (FEC).

- **The tables:** [the tax return, line by line](tables/the_return.tsv), [the eight weeks](tables/eight_weeks.tsv), [every payment to a political committee](tables/payments.tsv), [the reports](tables/reports.tsv) and [the passages quoted](tables/quotations.tsv).
- **The return itself:** [the public copy](data/form_990ez_2025_public_copy.xml), as the IRS gives it out.
- **The sources:** [sources.tsv](sources.tsv), with addresses, days and SHA-256.
- **What it does not show:** whose money the $5.5 million was. See [LIMITS.md](LIMITS.md).

## The tax return for 2025

| Place on the form | What it says | Dollars |
| --- | --- | ---: |
| Part I, line 9 | all the money it took in during 2025 | $150,000 |
| Part I, line 10 | given to other groups | $50,000 |
| Part I, line 13 | paid to contractors | $81,053 |
| Part I, line 17 | all it spent | $131,053 |
| Part II, line 22 | cash on December 31, 2025 | $48,947 |
| Part II, line 26 | bills not yet paid on December 31, 2025 | $30,000 |
| Part II, line 27 | what is left after the bills | $18,947 |
| Schedule C | to Defending Our Values PAC | $50,000 |

It is Form 990-EZ, the group's first return, signed by Brad Carson as director on November 17, 2026. The $50,000 to Defending Our Values PAC came in on December 24, 2025, by that PAC's report. In the public copy the name of a donor reads "RESTRICTED". The law lets a group like this keep the names ([26 U.S.C. 6104](https://www.law.cornell.edu/uscode/text/26/6104)): the rule on public copies "shall not require the disclosure of the name or address of any contributor to the organization".

## The eight weeks

| Day | What happened | Dollars |
| --- | --- | ---: |
| December 24, 2025 | to Defending Our Values PAC | $50,000 |
| December 31, 2025 | cash of Public First Action | $48,947 |
| February 12, 2026 | Anthropic announces its first gift | $20 million |
| February 17, 2026 | to Defending Our Values PAC | $350,000 |
| February 17, 2026 | to Jobs and Democracy PAC | $650,000 |
| February 23, 2026 | to Jobs and Democracy PAC | $1,500,000 |
| February 24, 2026 | to Defending Our Values PAC | $1,500,000 |
| February 24, 2026 | to Jobs and Democracy PAC | $500,000 |
| February 24, 2026 | to Public First | $1,000,000 |

From February 17 to 24 that is $5,500,000, 55 days after New Year's Eve for the last of it. No payment of the group to a political committee between December 24 and February 17 is in the reports.

## What the two say of the money

- **Brad Carson,** as the Washington Post told it on May 23, 2026: "Public First has also raised $30 million from thousands of individuals, including employees at Anthropic and all of the other major AI labs, Carson said." A correction under the story says of that sum: "It raised that amount before the company donated." ([on Yahoo](https://www.yahoo.com/news/politics/articles/its-called-winning-why-a-tech-industry-super-pac-is-running-ads-about-ice-220614134.html))
- **Anthropic** says that its gifts "cannot be used to influence the election of any candidate for federal, state, or local office" ([July 21, 2026](https://www.anthropic.com/news/donation-public-first-action), the first gift is [here](https://www.anthropic.com/news/donate-public-first-action)).

If both are right, then nearly all of the $5.5 million came out of money that others gave in the first weeks of 2026, or had promised. The group has not named them. On its own site it says that companies with advanced AI "should be required to inform policymakers and other authorities of what they are doing, before they do it" ([On the Issues](https://publicfirstaction.us/issues)).

## After February 24

18 more payments to political committees followed until October 27, 2026, $24,834,053 together. With the first ones it is $30,384,053. They are followed to the ads on [the page on who paid for them](../who_paid_for_the_public_first_ads/).

## Check it

```sh
python3 -IB build/count.py --check
```

It takes the sums out of the tax return again, adds up the payments and holds this page against the tables. The last line is `count: PASS`. With `--reports` in place of `--check` it loads the 14 reports from the FEC and takes every payment from them again, the last line is `reports: PASS`. It needs Python 3 and nothing else. The return is one file in a large archive of the IRS, sources.tsv has its name.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. Both bars are drawn from `tables/eight_weeks.tsv` on one scale, the six blocks in the order of their days. The mark for February 12 stands under the line at its day; which money paid for what is not known, so nothing leads from it to a payment.
