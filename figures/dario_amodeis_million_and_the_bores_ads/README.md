# Dario Amodei gave a super PAC $1 million, and at least half of it was spent on ads for Alex Bores

![Three bars on one scale, all other money in gray and the gift of Dario Amodei in blue: $402,722 that Public First had and the $1,000,000 of May 4, then the $1.3 million it sent to Jobs and Democracy PAC by June 3, then the $973,163 that PAC paid for ads for Alex Bores, at most $435,488 of it from everybody else and at least $537,675 from Amodei](CARD.png)

Dario Amodei runs Anthropic. On May 4, 2026, Amodei gave $1,000,000 to Public First, a super PAC. This page follows that money by the balances of two PACs, day by day, from their own reports to the Federal Election Commission. **At least $537,000 of it paid for ads for Alex Bores**, who sponsored New York's AI safety law ([the bill](https://nyassembly.gov/leg/?default_fld=&leg_video=&bn=A06453&term=2025&Summary=Y&Actions=Y)) and ran for Congress in New York City. Bores lost the primary of June 23, 2026 ([certified return](https://vote.nyc/sites/default/files/pdf/election_results/2026/20260623Primary%20Election/01101600012New%20York%20Democratic%20Representative%20in%20Congress%2012th%20Congressional%20District%20Recap.pdf)).

It is Amodei's own money. The people who work for a company may give as persons, and the report prints the name. The company gave money, too, to a nonprofit beside these PACs. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. Anthropic says of that money that it "cannot be used to influence the election of any candidate for federal, state, or local office" ([July 21, 2026](https://www.anthropic.com/news/donation-public-first-action)).

- **The tables:** [every line and the balance after it, Public First](tables/balance_public_first.tsv), [the same for Jobs and Democracy PAC](tables/balance_jobs_and_democracy_pac.tsv), [the sum step by step](tables/the_least.tsv), [the reports](tables/reports.tsv) and [the passages quoted](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses, days and SHA-256.
- **What it does not show:** that Amodei chose these ads or knew of them. See [LIMITS.md](LIMITS.md).

## The way of the money

| Day in 2026 | What happened | Dollars | Balance after it |
| --- | --- | ---: | ---: |
| May 3 | Public First, before the gift | | $402,722 |
| May 4 | Dario Amodei gives to Public First | $1,000,000 | $1,402,722 |
| May 12 to 21 | Public First pays its own bills | $14,020 | $1,388,702 |
| May 21 | Jobs and Democracy PAC, before the money came | | $32,106 |
| May 22 | Public First sends to Jobs and Democracy PAC | $750,000 | |
| May 26 | the same | $150,000 | |
| May 29 | Jobs and Democracy PAC pays for ads for Alex Bores | $466,520 | |
| June 3 | Public First sends to Jobs and Democracy PAC | $400,000 | $88,702 left at Public First |
| June 5 | Jobs and Democracy PAC pays for ads for Alex Bores | $506,643 | |

No other money came into either PAC in those days, and every ad for or against a candidate that Jobs and Democracy PAC paid for from May 22 to June 30 was for Alex Bores.

## Why at least $537,000

Money in one account has no color. So this is the sum that is kindest to Amodei: every other dollar in both PACs goes to ads for Bores first, and Amodei's pays the bills and is what is left over.

| | Dollars |
| --- | ---: |
| Ads for Alex Bores, May 29 and June 5 | $973,163 |
| less all that Jobs and Democracy PAC had before | $32,106 |
| less all that Public First had before | $402,722 |
| **What only Amodei's money can have paid** | **$538,335** |
| less small gifts that the reports do not list one by one | $660 |
| **The least** | **$537,675** |

A second count, by another person's program and another method, the most of Amodei's money that could have gone anywhere else, comes to $537,869. It also takes off small payments that are not listed.

## Public First needed money again in June

On June 7 it had $88,702. From June 8 to 11 four more people who name Anthropic as their employer gave it $2,149,900: Peter Lofgren $999,900, Shauna Kravec $500,000, Jan Leike $400,000 and Nicholas Joseph $250,000. Kate Woolverton of Google DeepMind gave $250,000. On June 12 Public First sent $2,000,000 to Jobs and Democracy PAC. At least $1,661,298 of that can only be from the four at Anthropic. This page does not follow it further, because by then the nonprofit's money was in the same account.

## The balances against the reports

Each report prints the cash on hand at its end. The table adds up the single lines and compares:

| PAC | Through | By its report | By our lines | Difference |
| --- | --- | ---: | ---: | ---: |
| Public First | 2026-03-31 | $445,842.48 | $445,736.70 | $105.78 |
| Public First | 2026-06-30 | $493,550.06 | $493,198.88 | $351.18 |
| Jobs and Democracy PAC | 2026-03-31 | $1,005,771.08 | $1,005,771.08 | $0.00 |
| Jobs and Democracy PAC | 2026-06-03 | $712,032.33 | $711,976.06 | $56.27 |
| Jobs and Democracy PAC | 2026-06-30 | $1,011,353.33 | $1,011,287.06 | $66.27 |

The differences are gifts and payments too small to be listed.

## Check it

```sh
python3 -IB build/count.py --check
python3 -IB build/count.py --reports
```

The first one adds up both accounts again and holds this page against them, the last line is `count: PASS`. The second one loads the five reports from the FEC, less than 1 MB, takes every line from them again and compares, the last line is `reports: PASS`. They need Python 3 and nothing else.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. Every bar is worked out from `tables/the_least.tsv`: step A and step B, then C and F, then G and J, all on one scale. In each bar the money of everybody else stands first and is used up first, so the blue part is the least that can be from Dario Amodei. The $660 of small gifts that the reports do not list one by one is counted as other money. The colors are ours.
