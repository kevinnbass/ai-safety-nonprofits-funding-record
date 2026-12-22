# In August 2026 Coefficient Giving committed as much to AI safety as in all of 2025

![Coefficient Giving's AI safety commitments: 2024, 2025 and August 2026](CARD.png)

Coefficient Giving, formerly Open Philanthropy, says that it committed $168 million to "technical AI safety, security, and fieldbuilding work" in 2024, $351 million in 2025 and $352 million in August 2026 alone. It is "on track to commit over $1 billion" in 2026. Dustin Moskovitz and Cari Tuna launched the project that is now Coefficient Giving, and Moskovitz took part in Anthropic's Series A of May 2021.

- **The tables behind the card:** [the charity's own words, line by line](tables/announcement.tsv). From its public list of grants: [AI grants by year](tables/by_year.tsv), [the 291 names](tables/grantees.tsv), [the 25 largest](tables/largest_grants.tsv), [every number on this page](tables/summary.tsv) and [the whole list, 3,144 grants](tables/grants_index.tsv).
- **The source:** the charity's announcement of [September 9, 2026](https://coefficientgiving.org/research/were-urgently-scaling-our-work-on-ai-and-biosecurity/) and its [public list of grants](https://coefficientgiving.org/grants/), both read on December 21, 2026. All addresses and hashes are in [sources.tsv](sources.tsv).
- **What it does not show:** what has been paid out. The $1 billion is the charity's own forecast. See [LIMITS.md](LIMITS.md).

## What the public list shows

The charity files its AI grants under "Navigating Transformative AI", until 2025 "Potential Risks from Advanced Artificial Intelligence".

| Year | AI grants | AI grants, dollars | Share of all its grants |
| --- | ---: | ---: | ---: |
| 2015 | 1 | $1.2 million | 3.8% |
| 2016 | 5 | $6.6 million | 6.1% |
| 2017 | 12 | $43.5 million | 15.3% |
| 2018 | 13 | $4.7 million | 2.7% |
| 2019 | 8 | $63.2 million | 27.6% |
| 2020 | 25 | $15.8 million | 6.1% |
| 2021 | 42 | $83.5 million | 18.9% |
| 2022 | 60 | $78.8 million | 11.9% |
| 2023 | 89 | $80.1 million | 12.1% |
| 2024 | 121 | $139.8 million | 23.5% |
| 2025 | 188 | $362.1 million | 40.0% |
| 2026, as published by December 21 | 76 | $291.3 million | 26.7% |
| All | 640 | $1,170.6 million | 21.4% |

The list runs behind. For August 2026 it shows two AI grants with $81.4 million, 23% of the $352 million the charity reports for that month. The $160 million for Resolution, "our largest ever AI safety grant", is not on it. The charity says so itself: "it takes us time to publish the grants we've made."

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. It recounts every table of the public list from `tables/grants_index.tsv`.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, counts the tables again with its own rules (`build/count_card.py`), draws the card and compares it with this one. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels, `ALT.txt` may not. The rules behind every number on the card are in [REPRODUCE.md](REPRODUCE.md).
