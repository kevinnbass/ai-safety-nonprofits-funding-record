# Schumer said that dark money corrupts our elections. 85 percent of the money in the biggest super PACs for AI rules is dark money

![Chuck Schumer's words on dark money with "corrupting our elections with dark money" marked, and three bars: 85 percent, 7 percent, 5 percent.](CARD.png)

[The card in words](ALT.txt) · [What speaks against it](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

## What he said

On March 4, 2026, when the DISCLOSE Act came in again, in [the release of Senator Sheldon Whitehouse](https://www.whitehouse.senate.gov/news/release/whitehouse-pappas-and-colleagues-reintroduce-updated-disclose-act-to-end-corrupting-influence-of-dark-money-in-american-elections/):

> We must shine a light on the groups that are currently thriving in the shadows, corrupting our elections with dark money and subverting the will of the American people

On December 30, 2026, [on X](https://x.com/SenSchumer/status/2138352819560427671): "Congress must move immediately to pass into law strong safety and security guardrails for AI."

On December 7, 2026, [in the Senate](https://www.govinfo.gov/content/pkg/CREC-2026-12-07/html/CREC-2026-12-07-pt1-PgS6008-5.htm), on the bills for the first six months of the new majority: "At the top of the list: Congress needs to put serious, commonsense guardrails on AI." The money in elections stands in his third group, the ideas "we want to tee them up so a Democratic President can move quickly on them in 2029": "First, we need to get rid of Citizens United and stop the deluge of special interest money flooding into our elections."

## The money

Dark money here is money that came from a nonprofit that doesn't have to name its donors. January 2025 to November 23, 2026, by the reports to the Federal Election Commission.

| Super PACs | Money from outside | From nonprofits without names | Share |
| --- | ---: | ---: | ---: |
| Public First's three, the biggest for AI rules | $28,766,318 | $24,334,053 | 84.6% |
| The middle one of 155 networks with $5 million or more | | | 7.3% |
| Leading the Future, the AI industry's network | $79,850,000 | $4,000,000 | 5.0% |

All of the $24,334,053 came from one nonprofit, Public First Action. Its spokesperson told [ABC News](https://www.goodmorningamerica.com/news/story/ai-industry-2026-midterms-government-regulations-looming-131610305) on April 2, 2026: "Public First Action doesn't disclose its donors".

Anthropic announced $20 million for Public First Action on [Feb. 12, 2026](https://www.anthropic.com/news/donate-public-first-action), and another $20 million on [July 21](https://www.anthropic.com/news/donation-public-first-action). It says that its money can't be used to influence elections. No report says whose money Public First Action passed on to the super PACs.

The tables: [all 155 networks](tables/the_155.tsv) · [Public First's three super PACs](tables/the_three_super_pacs.tsv). How they were counted: [the page on the 155](../155_super_pac_networks_and_who_doesnt_name_the_givers/).

## How to check it

```sh
python3 -IB build/count.py
sha256sum -c MANIFEST.sha256
```

It counts the three shares again out of the tables, compares them with the card and this page, and draws the card again. It needs Python 3.11 or later and Pillow. Success ends with `count: PASS`.
