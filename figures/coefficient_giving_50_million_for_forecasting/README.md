# Coefficient Giving, the charity behind much of AI safety, committed $50.8 million to forecasting

![One large number, $50.8 million, over three bars: the Forecasting Research Institute, Metaculus and all others](CARD.png)

Coefficient Giving files 36 grants under "Forecasting", $50,777,035 together, from 2016 to 2026.

One of them, $75,000, went on the list in September 2023 for an "Existential Risk Persuasion Tournament".

| Date | Sum | Grantee | Title on the list |
| --- | ---: | --- | --- |
| 2025-02-28 | $10,080,000 | Forecasting Research Institute | General Support |
| 2021-09-01 | $7,993,782 | Applied Research Laboratory for Intelligence and Security | Forecasting Platforms |
| 2022-12-13 | $6,305,675 | Forecasting Research Institute | Science of Forecasting |
| 2022-05-19 | $5,500,000 | Metaculus | Platform Development |
| 2024-08-01 | $3,400,000 | RAND Corporation | Forecasting Platform |
| 2025-07-10 | $3,296,000 | Metaculus | Forecasting Platform |
| 2023-04-17 | $3,000,000 | Metaculus | Platform Development |
| 2024-04-12 | $2,750,000 | Metaculus | Platform Development |
| 2025-10-08 | $1,633,500 | Sage | General Support |
| 2017-07-07 | $1,550,000 | University of Pennsylvania | "Making Conversations Smarter, Faster" Forecasting Project (Philip Tetlock) |
| 2024-09-12 | $610,000 | Mantic | AI Forecasting Research |
| 2024-05-07 | $550,000 | Sage | Software Tools for Forecasting |
| 2016-03-30 | $500,000 | University of Pennsylvania | Forecasting Projects (Philip Tetlock) |
| 2025-05-07 | $356,000 | FutureSearch | Forecasting Question Automation |
| 2026-01-09 | $350,000 | Good Judgment | AI Question-Generation Tool |

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): all 36 grants. The table above shows the fifteen largest
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Coefficient Giving, the public list of grants, all years, read December 21, 2026: https://coefficientgiving.org/grants/
- **What it does not show:** how many of the forecasts came true. See [LIMITS.md](LIMITS.md).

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
