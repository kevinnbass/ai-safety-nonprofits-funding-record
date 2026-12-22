# Coefficient Giving committed $47 million to 80,000 Hours, a career adviser for AI safety

![One large number, $47 million, over a cut from the home page of 80,000 Hours with two lines marked](CARD.png)

Coefficient Giving's own list has 14 grants to 80,000 Hours, $47,055,325 together, from 2017 to 2025.

The home page of 80,000 Hours opens with "The world faces urgent risks from AI. What can you do about it?" and offers to help a reader "Skill up, or find your role right away".

| Date | Sum | Title on the list |
| --- | ---: | --- |
| 2017-03-17 | $1,125,000 | General Support |
| 2018-02-06 | $510,000 | General Support |
| 2019-02-22 | $4,795,803 | General Support |
| 2020-02-14 | $3,457,284 | General Support |
| 2022-05-26 | $1,250,000 | General Support |
| 2022-06-08 | $3,000,000 | Marketing |
| 2023-01-30 | $1,200,000 | General Support |
| 2023-04-27 | $2,492,000 | Marketing |
| 2023-05-04 | $5,575,238 | General Support |
| 2023-10-10 | $4,250,000 | General Support |
| 2023-10-27 | $2,400,000 | Marketing |
| 2024-10-27 | $6,600,000 | General Support |
| 2025-02-20 | $2,700,000 | Marketing |
| 2025-09-11 | $7,700,000 | General Support |

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): all 14 grants to 80,000 Hours under its own name
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Coefficient Giving, the public list of grants, all years, read December 21, 2026: https://coefficientgiving.org/grants/
  - 80,000 Hours, home page, seen December 22, 2026, Central time: https://80000hours.org/
  - 80,000 Hours, About: https://80000hours.org/about/
- **What it does not show:** where the people it advised went to work. See [LIMITS.md](LIMITS.md).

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
