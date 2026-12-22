# The rules behind the card

- $23 million: sum of usd, 1 row in tables/grants.tsv, where on_the_card is "yes". Exactly $23,212,677.
- £5.95 million: sum of amount, 1 row in tables/words.tsv, where words contains "unnamed buyer". Exactly £5,950,000.
- 45: rows in tables/grants.tsv. Exactly 45.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
