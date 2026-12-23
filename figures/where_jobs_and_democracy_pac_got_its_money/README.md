# Jobs and Democracy PAC paid $18.4 million for ads, and six people are named as its donors. 98 percent of what it was given came from its own political group

![One bar for the $20.0 million that Jobs and Democracy PAC was given: 77.0 percent from the nonprofit Public First Action, 21.2 percent from another super PAC of the group, and a thin rest of $350,500, drawn large below it: from six people with names and one other group](CARD.png)

Jobs and Democracy PAC is a super PAC for Democrats. It paid $18,417,061 for ads for and against six candidates in 2026. It belongs to a political group with the nonprofit Public First Action at its center, and that is the group that Anthropic funds. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. Anthropic says that its gifts "cannot be used to influence the election of any candidate for federal, state, or local office" ([July 21, 2026](https://www.anthropic.com/news/donation-public-first-action)). The nonprofit has not said whose money it gave on.

- **The tables:** [every gift](tables/gifts.tsv), [where the money came from](tables/where_from.tsv), [the people named](tables/people.tsv), [its ads](tables/its_ads.tsv), [the reports](tables/reports.tsv) and [the passages quoted](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What it does not show:** whose money the nonprofit gave on. See [LIMITS.md](LIMITS.md).

## Where its money came from

Jobs and Democracy PAC was given $19,988,485, by its reports through November 23, 2026.

| Who gave | Dollars | Share |
| --- | ---: | ---: |
| Public First Action, the nonprofit | $15,398,985 | 77.0 percent |
| Public First, another super PAC of the group | $4,239,000 | 21.2 percent |
| other people, by name | $237,000 | 1.2 percent |
| people at Anthropic, by name | $100,000 | 0.5 percent |
| other groups | $13,500 | 0.1 percent |

Of the donors of the nonprofit one is known by name. Its head, Brad Carson, said in October: "Anthropic's the biggest of those donors" ([interview](https://insidepoliticalmoney.com/news/the-death-star-is-overrated-inside-public-firsts-ai-counteroffensive/)). Anthropic itself gave nothing to Jobs and Democracy PAC.

## The people named as donors

| Name | Employer, as printed | Occupation, as printed | Days | Dollars |
| --- | --- | --- | --- | ---: |
| Todor Markov | Meta Superintelligence Labs | Research Scientist | 2026-05-13, 2026-10-14, 2026-10-15 | $150,000 |
| Jan Leike | Anthropic | Researcher | 2026-02-23 | $100,000 |
| Girish Sastry | Self Employed | Independent Research and Advising | 2026-02-17 | $75,000 |
| Steven Adler | Clear-Eyed AI | AI Researcher | 2026-04-22 | $10,000 |
| Matthew Fisher | Adobe | Research Scientist | 2026-04-24 | $1,000 |
| Avi Green | Green Mountain Strategies Inc | Strategy Consultant | 2026-09-30 | $1,000 |

A gift by a person at Anthropic is that person's own money and not the company's. All of it is legal and stands in public reports.

The six gave $337,000 together, 1.7 percent.

## Its ads

| Candidate | Race | Ads | | In the end |
| --- | --- | ---: | --- | --- |
| Alex Bores | House, New York 12 | $15,034,048 | for | lost |
| Valerie Foushee | House, North Carolina 4 | $1,621,658 | for | won |
| Gabe Evans | House, Colorado 8 | $599,445 | against | lost |
| Brian Poindexter | House, Ohio 7 | $512,484 | for | won |
| Colin Allred | House, Texas 33 | $399,676 | for | won |
| Bob Brooks | House, Pennsylvania 7 | $249,750 | for | won |

## Public First, the other super PAC

It gave $4,239,000. It names its own donors, and most of its money came from people at Anthropic. [Where Public First got its money](../where_public_first_got_its_money/)

## The same money, the whole way

[Who paid for the ads](../who_paid_for_the_public_first_ads/) follows every gift through the three super PACs of the group, and [the list](../public_first_ads_16_candidates/) has every candidate with the dollars.

## Check it

```sh
python3 -IB build/count.py --check
python3 -IB build/count.py --reports
```

The first one adds up every gift again and holds this page against the tables, the last line is `count: PASS`. The second one loads the 5 reports from the FEC, takes the gifts from them again and compares, the last line is `reports: PASS`. They need Python 3 and nothing else.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. Both bars and the 98 percent are worked out from `tables/where_from.tsv` and `tables/people.tsv`; the second bar is the end of the first one, 57 times as wide. The short words behind the names are ours, the employers as printed stand in the table. The colors are ours: slate for the group's own money, one color for people who work at Anthropic, gray for everybody else.
