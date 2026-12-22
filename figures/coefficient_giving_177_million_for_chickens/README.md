# Coefficient Giving, the charity behind much of AI safety, committed $177.6 million to the welfare of chickens

![One large number, $177.6 million, committed to the welfare of chickens](CARD.png)

Coefficient Giving files 132 grants under "Broiler Chicken Welfare" or "Cage-Free Reforms" and not under fish, $177,628,731 together, from 2016 to 2026.

Broilers are chickens raised for meat. Cage-free reforms are for hens that lay eggs.

| Date | Sum | Grantee | Title on the list |
| --- | ---: | --- | --- |
| 2026-08-03 | $12,650,000 | Mercy For Animals | Corporate Campaigns |
| 2022-08-10 | $12,470,000 | Mercy For Animals | Corporate Campaigns |
| 2025-11-26 | $10,797,853 | L214 | Broiler and Cage-Free Campaigns in France |
| 2018-08-30 | $10,000,000 | The Humane League | General Support |
| 2026-06-09 | $10,000,000 | The Navigation Fund | Cage-Free Implementation Fund |
| 2024-10-01 | $8,400,000 | The Humane League | General Support |
| 2023-10-02 | $8,300,000 | The Humane League | General Support |
| 2019-07-09 | $6,638,000 | Mercy For Animals | Corporate Campaigns |
| 2022-04-12 | $6,000,000 | Anima International | Chicken Welfare Campaigns |
| 2026-08-25 | $5,500,000 | The Inflection Project | Corporate Campaigning in Canada, the U.S., and Asia |
| 2018-10-02 | $4,000,000 | Prevent Cruelty California | Yes on Prop 12 Campaign |
| 2020-09-25 | $3,600,000 | The Humane League | Open Wing Alliance |
| 2022-01-24 | $3,374,424 | Compassion in World Farming | Broiler Chicken Welfare and Efforts to End Cages and Crates |
| 2018-12-19 | $3,000,000 | Foundation for Food and Agriculture Research | Egg Tech Challenge |
| 2021-06-01 | $3,000,000 | Mercy For Animals | Corporate Campaigns |

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): all 132 grants. The table above shows the fifteen largest
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Coefficient Giving, the public list of grants, all years, read December 21, 2026: https://coefficientgiving.org/grants/
- **What it does not show:** that this money was taken from AI safety. The charity funds many things and says so. See [LIMITS.md](LIMITS.md).

## Check it

```sh
python3 -IB build/count.py --check
```

It counts every number of this page again from the tables, apart from the program that drew the card. The last line is `count: PASS`. It needs nothing but Python.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, makes the numbers, the card and this page again and compares them. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The rules behind every number are in [REPRODUCE.md](REPRODUCE.md).
