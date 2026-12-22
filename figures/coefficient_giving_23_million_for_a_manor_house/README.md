# Coefficient Giving committed $23 million for a manor house near Oxford

![Two large numbers, $23 million committed in 2021 for an event venue, and £5.95 million, the price the house was sold for](CARD.png)

On December 23, 2021 Coefficient Giving, then called Open Philanthropy, committed $23,212,677 to the Effective Ventures Foundation. The title on its own list is "Event Venue".

The house is Wytham Abbey near Oxford, a "27-bedroom, 18-bathroom Oxfordshire estate". The funder's own page said that the grant was "to support the purchase, renovation, and operation of Wytham Abbey". The charity later "sold the property to an unnamed buyer for a discounted price of £5.95m".

| What | Sum |
| --- | ---: |
| Committed on December 23, 2021 for buying, renovating and running the house | $23,212,677 |
| Sold for | £5,950,000 |

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): all 45 grants on the list to the same charity and its sister bodies, the venue marked in the last column
  - [words.tsv](tables/words.tsv): the words quoted on this page and where they stand
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Coefficient Giving, the public list of grants, all years, read December 21, 2026: https://coefficientgiving.org/grants/
  - Civil Society News, "Historic manor house sold by crypto-backed charity for under £6m amid closure plans", February 17, 2026: https://www.civilsociety.co.uk/news/historic-manor-house-sold-by-crypto-backed-charity-for-under-6m-amid-closure-plans.html
  - Civil Society News, "£15m Oxford property purchase not funded by failed crypto platform, says charity", February 22, 2023: https://www.civilsociety.co.uk/news/15m-oxford-property-purchase-not-funded-by-failed-crypto-platform-says-charity.html
  - The Guardian, "Wytham Abbey's asking price slashed by 60% after failure to find buyer", opening lines as carried by Inkl: https://www.inkl.com/news/wytham-abbey-s-asking-price-slashed-by-60-after-failure-to-find-buyer
  - Federal Reserve, dollars to one pound, daily, series DEXUSUK, August 2025 to February 2026: https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXUSUK&cosd=2025-08-01&coed=2026-02-28
- **What it does not show:** a loss of the whole difference. The grant was for more than the house, and the money from the sale stays with the charity's work. See [LIMITS.md](LIMITS.md).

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
