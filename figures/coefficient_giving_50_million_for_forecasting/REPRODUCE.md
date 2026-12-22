# The rules behind the card

- $50.8 million: sum of usd, 36 rows in tables/grants.tsv. Exactly $50,777,035.
- 36: rows in tables/grants.tsv. Exactly 36.
- $16.7 million: sum of usd, 5 rows in tables/grants.tsv, where bar is "FRI". Exactly $16,670,675.
- $14.6 million: sum of usd, 5 rows in tables/grants.tsv, where bar is "Metaculus". Exactly $14,646,000.
- $19.5 million: sum of usd, 26 rows in tables/grants.tsv, where bar is "others". Exactly $19,460,360.
- $75,000: sum of usd, 1 row in tables/grants.tsv, where title is "Existential Risk Persuasion Tournament". Exactly $75,000.
- 2016: the first year of date in tables/grants.tsv.
- 2026: the last year of date in tables/grants.tsv.
- The bars stand on one scale that begins at zero. No bar is drawn longer than its sum.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
