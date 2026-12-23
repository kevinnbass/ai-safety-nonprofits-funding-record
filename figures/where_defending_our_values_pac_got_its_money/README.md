# 98 percent of the money in Defending Our Values PAC came from its own political group, the one that Anthropic funds

![One bar for the $8.5 million that Defending Our Values PAC was given, 98 percent of it from its own group, the rest from the five people named as donors and one other group. Below it two gifts of $100,000 by Jan Leike of Anthropic on February 23, 2026, one to this super PAC for Republicans and one to the group's super PAC for Democrats](CARD.png)

Defending Our Values PAC is a super PAC for Republicans. It paid $7,880,855 for ads for and against ten of them in 2026. It belongs to a political group with the nonprofit Public First Action at its center. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. Anthropic says that its gifts "cannot be used to influence the election of any candidate for federal, state, or local office" ([July 21, 2026](https://www.anthropic.com/news/donation-public-first-action)). The nonprofit has not said whose money it gave on.

- **The tables:** [every gift](tables/gifts.tsv), [where the money came from](tables/where_from.tsv), [the people named](tables/people.tsv), [both sides on one day](tables/both_sides_on_one_day.tsv), [its ads](tables/its_ads.tsv), [its films](tables/its_films.tsv), [the reports](tables/reports.tsv) and [the passages quoted](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What it does not show:** whose money the nonprofit gave on. See [LIMITS.md](LIMITS.md).

## Where its money came from

Defending Our Values PAC was given $8,466,068, by its reports through November 23, 2026.

| Who gave | Dollars | Share |
| --- | ---: | ---: |
| Public First Action, the nonprofit | $7,935,068 | 93.7 percent |
| Public First, another super PAC of the group | $360,000 | 4.3 percent |
| people at Anthropic, by name | $105,000 | 1.2 percent |
| other people, by name | $56,000 | 0.7 percent |
| other groups | $10,000 | 0.1 percent |

Of the donors of the nonprofit one is known by name. Its head, Brad Carson, said in October: "Anthropic's the biggest of those donors" ([interview](https://insidepoliticalmoney.com/news/the-death-star-is-overrated-inside-public-firsts-ai-counteroffensive/)). Anthropic itself gave nothing to Defending Our Values PAC.

## The people named as donors

| Name | Employer, as printed | Occupation, as printed | Days | Dollars |
| --- | --- | --- | --- | ---: |
| Jan Leike | Anthropic | Researcher | 2026-02-23 | $100,000 |
| Todor Markov | Meta Superintelligence Labs | Research Scientist | 2026-05-13 | $50,000 |
| Liam Donovan | Self Employed | Trader | 2026-03-19 | $5,000 |
| Peter Lofgren | Anthropic | Member of Technical Staff | 2026-03-28 | $5,000 |
| Matthew Fisher | Adobe | Research Scientist | 2026-03-31 | $1,000 |

A gift by a person at Anthropic is that person's own money and not the company's. All of it is legal and stands in public reports.

## Both sides on one day

Two people gave the same sum to this super PAC for Republicans and to Jobs and Democracy PAC, the group's super PAC for Democrats, on the same day.

| Day | Who | Employer, as printed | To Defending Our Values PAC | To Jobs and Democracy PAC |
| --- | --- | --- | ---: | ---: |
| 2026-02-23 | Jan Leike | Anthropic | $100,000 | $100,000 |
| 2026-05-13 | Todor Markov | Meta Superintelligence Labs | $50,000 | $50,000 |

## Its ads

| Candidate | Race | Ads | | In the end |
| --- | --- | ---: | --- | --- |
| Carlos De La Cruz | House, Texas 35 | $1,492,321 | for | lost |
| Celeste Maloy | House, Utah 3 | $998,739 | for | won |
| Rhett Marques | House, Alabama 2 | $959,908 | for | lost |
| Alex Mealer | House, Texas 9 | $904,612 | for | lost |
| Scott Singer | House, Florida 25 | $857,426 | for | lost |
| Kevin Hern | Senate, Oklahoma | $808,341 | for | won |
| John Cowan | House, Georgia 11 | $758,576 | for | won |
| Dan Franzese | House, Florida 25 | $740,265 | against | lost |
| Pete Ricketts | Senate, Nebraska | $262,625 | for | won |
| Briscoe Cain | House, Texas 9 | $98,042 | against | lost |

16 different films of it were found at Google. President Trump is named or shown by name in 14 of them, and AI in none. One of the 16, for Alex Mealer in October, has no sound here. [What the ads of both super PACs say](../one_group_ads_for_and_against_trump/)

## The same money, the whole way

[Who paid for the ads](../who_paid_for_the_public_first_ads/) follows every gift through the three super PACs of the group, and [the list](../public_first_ads_16_candidates/) has every candidate with the dollars.

## Check it

```sh
python3 -IB build/count.py --check
python3 -IB build/count.py --reports
```

The first one adds up every gift again and holds this page against the tables, the last line is `count: PASS`. The second one loads the 12 reports from the FEC, takes the gifts from them again and compares, the last line is `reports: PASS`. They need Python 3 and nothing else.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The bar and the 98 percent are worked out from `tables/where_from.tsv`, the two gifts of one day from `tables/both_sides_on_one_day.tsv`. The colors are ours: slate for the group's own money, one color for people who work at Anthropic, gray for everybody else.
