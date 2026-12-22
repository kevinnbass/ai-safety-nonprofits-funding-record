# The rules behind the card

- $31.6 million: sum of usd, 23 rows in tables/grants.tsv. Exactly $31,638,260.
- 23: rows in tables/grants.tsv. Exactly 23.
- $11.4 million: sum of usd, 7 rows in tables/grants.tsv, where kind is "campus groups". Exactly $11,409,535.
- $11.3 million: sum of usd, 5 rows in tables/grants.tsv, where kind is "scholarships and courses". Exactly $11,301,063.
- $8.9 million: sum of usd, 11 rows in tables/grants.tsv, where kind is "summer programs". Exactly $8,927,662.
- 2016: the first year of date in tables/grants.tsv.
- 2026: the last year of date in tables/grants.tsv.
- The bars stand on one scale that begins at zero. No bar is drawn longer than its sum.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
