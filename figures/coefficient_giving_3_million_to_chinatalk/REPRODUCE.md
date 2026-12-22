# The rules behind the card

- $3 million: sum of usd, 1 row in tables/grants.tsv. Exactly $3,000,000.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
