# The rules behind the card

- $30.6 million: sum of usd, 13 rows in tables/grants.tsv, where counted is "yes". Exactly $30,619,962.
- 13: rows in tables/grants.tsv, where counted is "yes". Exactly 13.
- $16.5 million: sum of usd, 2 rows in tables/grants.tsv, where counted is "yes" and harvard_square is "yes". Exactly $16,519,020.
- $14.1 million: sum of usd, 11 rows in tables/grants.tsv, where counted is "yes" and harvard_square is "no". Exactly $14,100,942.
- 2022: the first year of date in tables/grants.tsv.
- 2026: the last year of date in tables/grants.tsv.
- $3,000,000: sum of usd, 1 row in tables/grants.tsv, where counted is "yes" and record_id is "grants-15570-0". Exactly $3,000,000.
- The bars stand on one scale that begins at zero. No bar is drawn longer than its sum.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
