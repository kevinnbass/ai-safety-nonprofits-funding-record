# 64 percent of the money in the super PAC Public First came from six people at Anthropic. Its reports have no ad for or against a candidate, and it gave to two other super PACs that ran them

![One bar for the $4.9 million that Public First was given, 64.3 percent of it from six people at Anthropic. Below it two black bars for what it gave to the other two super PACs, $4,239,000 to Jobs and Democracy PAC, for Democrats, and $360,000 to Defending Our Values PAC, for Republicans](CARD.png)

Public First is one of three super PACs in the political group that Anthropic funds. At the center of the group is a nonprofit with almost the same name, Public First Action. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. Anthropic says that its gifts "cannot be used to influence the election of any candidate for federal, state, or local office" ([July 21, 2026](https://www.anthropic.com/news/donation-public-first-action)). The nonprofit has not said whose money it gave on.

- **The tables:** [every gift](tables/gifts.tsv), [where the money came from](tables/where_from.tsv), [the people named](tables/people.tsv), [where it went](tables/where_it_went.tsv), [four days in June](tables/four_days_in_june.tsv), [the reports](tables/reports.tsv) and [the passages quoted](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What it does not show:** whose money the nonprofit gave on. See [LIMITS.md](LIMITS.md).

## Where its money came from

Public First was given $4,910,100, by its reports through November 23, 2026.

| Who gave | Dollars | Share |
| --- | ---: | ---: |
| people at Anthropic, by name | $3,154,900 | 64.3 percent |
| Public First Action, the nonprofit | $1,000,000 | 20.4 percent |
| other people, by name | $755,200 | 15.4 percent |

Of the donors of the nonprofit one is known by name. Its head, Brad Carson, said in October: "Anthropic's the biggest of those donors" ([interview](https://insidepoliticalmoney.com/news/the-death-star-is-overrated-inside-public-firsts-ai-counteroffensive/)). Anthropic itself gave nothing to Public First.

## The people named as donors

| Name | Employer, as printed | Occupation, as printed | Days | Dollars |
| --- | --- | --- | --- | ---: |
| Dario Amodei | Anthropic PBC | CEO | 2026-05-04 | $1,000,000 |
| Peter Lofgren | Anthropic PBC | Member of Technical Staff | 2026-06-08 | $999,900 |
| Michael Cohen | University of California | Post Doctoral Researcher | 2026-01-08 | $500,000 |
| Shauna Kravec | Anthropic PBC | Member of Technical Staff | 2026-06-11 | $500,000 |
| Jan Leike | Anthropic PBC | Member of Technical Staff | 2026-06-08 | $400,000 |
| Nicholas Joseph | Anthropic PBC | Member of Technical Staff | 2026-06-10 | $250,000 |
| Kate Woolverton | Google DeepMind | Software Engineer | 2026-06-10 | $250,000 |
| Dillon Bowen | OpenAI | Member of Technical Staff | 2026-06-13 | $5,000 |
| Adam Jermyn | Anthropic PBC | Research Scientist | 2026-06-22 | $5,000 |
| Blaire Yancy | IHeartMedia | Sales | 2026-07-25, 2026-08-25, 2026-09-25, 2026-10-25 | $200 |

A gift by a person at Anthropic is that person's own money and not the company's. All of it is legal and stands in public reports.

## Where it went

Its own reports have no ad for or against a candidate. It gave to the two other super PACs of the group, by their reports:

| To | Dollars | Share |
| --- | ---: | ---: |
| Jobs and Democracy PAC | $4,239,000 | 92.2 percent |
| Defending Our Values PAC | $360,000 | 7.8 percent |

Together $4,599,000.

## Four days in June

| Day | Who | Dollars |
| --- | --- | ---: |
| 2026-06-08 | Jan Leike | $400,000 |
| 2026-06-08 | Peter Lofgren | $999,900 |
| 2026-06-10 | Nicholas Joseph | $250,000 |
| 2026-06-11 | Shauna Kravec | $500,000 |

$2,149,900 from four people at Anthropic. On June 12 Public First gave $2,000,000 to Jobs and Democracy PAC, which was paying for ads for Alex Bores until the primary of June 23. What the money of Dario Amodei came to in those ads is on [a page of its own](../dario_amodeis_million_and_the_bores_ads/).

## The same money, the whole way

[Who paid for the ads](../who_paid_for_the_public_first_ads/) follows every gift through the three super PACs of the group, and [the list](../public_first_ads_16_candidates/) has every candidate with the dollars.

## Check it

```sh
python3 -IB build/count.py --check
python3 -IB build/count.py --reports
```

The first one adds up every gift again and holds this page against the tables, the last line is `count: PASS`. The second one loads the 10 reports from the FEC, takes the gifts from them again and compares, the last line is `reports: PASS`. They need Python 3 and nothing else.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The bar, the 64 percent and the two bars below are worked out from `tables/where_from.tsv` and `tables/where_it_went.tsv`, all on one scale. Which giver's dollars went on to whom is not known, so no color runs from the upper bar to the lower ones. The colors are ours: slate for the group's own money, one color for people who work at Anthropic, gray for everybody else.
