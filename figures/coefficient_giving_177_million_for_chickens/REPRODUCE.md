# The rules behind the card

- $177.6 million: sum of usd, 132 rows in tables/grants.tsv. Exactly $177,628,731.
- 132: rows in tables/grants.tsv. Exactly 132.
- 2016: the first year of date in tables/grants.tsv.
- 2026: the last year of date in tables/grants.tsv.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
