# Coefficient Giving committed $30.6 million to coworking spaces, $16.5 million of it at Harvard Square

![One large number, $30.6 million, over two bars for Harvard Square and all other places](CARD.png)

Coefficient Giving's own list has 13 grants with "coworking" in the title, $30,619,962 together, from 2022 to 2026. $16.5 million of it is for the "Harvard Square Coworking Space".

The list has the Harvard Square grant of April 26, 2023 twice, with sums that differ by one dollar. It is counted once.

| Date | Sum | Grantee | Title on the list | Counted |
| --- | ---: | --- | --- | --- |
| 2022-08-15 | $8,875,000 | Centre for Effective Altruism | Harvard Square Coworking Space | yes |
| 2023-04-26 | $7,644,021 | Effective Ventures Foundation USA | Harvard Square Coworking Space | no, a twin of the row above |
| 2023-04-26 | $7,644,020 | Effective Ventures Foundation USA | Harvard Square Coworking Space | yes |
| 2022-08-11 | $5,318,000 | Effective Ventures Foundation | Biosecurity Coworking Space | yes |
| 2023-06-06 | $3,000,000 | Constellation | Coworking Space | yes |
| 2025-07-21 | $1,736,000 | SecureBio | Coworking Space | yes |
| 2025-11-25 | $1,607,713 | Trajectory Labs | Coworking and Events Space | yes |
| 2024-03-06 | $821,248 | London Initiative for Safe AI | London Coworking Space | yes |
| 2025-10-24 | $800,000 | Collider | NYC Coworking Space | yes |
| 2024-12-11 | $250,087 | Trajectory Labs | AI Safety Coworking Space | yes |
| 2026-03-06 | $222,090 | Effective Altruism Switzerland | Zurich Coworking Space | yes |
| 2023-08-31 | $135,378 | Effective Altruism Canada | Toronto Coworking Space | yes |
| 2025-01-07 | $109,000 | Effektiv Spenden | Berlin Coworking Space | yes |
| 2023-06-22 | $101,426 | Effective Altruism Switzerland | Zurich Coworking Space | yes |

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): every grant with coworking in the title, the twin row marked
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Coefficient Giving, the public list of grants, all years, read December 21, 2026: https://coefficientgiving.org/grants/
- **What it does not show:** who sat there, or what the rent was. See [LIMITS.md](LIMITS.md).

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
