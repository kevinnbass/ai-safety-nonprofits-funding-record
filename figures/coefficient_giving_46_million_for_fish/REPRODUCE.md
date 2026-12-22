# The rules behind the card

- $46 million: sum of usd, 71 rows in tables/grants.tsv. Exactly $46,507,761.
- 71: rows in tables/grants.tsv. Exactly 71.
- $1.9 million: sum of usd, 3 rows in tables/grants.tsv, where title is "Developing a Method of Humane Slaughter for Fish". Exactly $1,933,502.
- 3: rows in tables/grants.tsv, where title is "Developing a Method of Humane Slaughter for Fish". Exactly 3.
- 2017: the first year of award_date_utc in tables/grants.tsv.
- 2026: the last year of award_date_utc in tables/grants.tsv.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
