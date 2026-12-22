# The rules behind the card

- $70 million: sum of usd, 3 rows in tables/grants.tsv, where from is "Coefficient Giving". Exactly $70,050,000.
- $10 million: sum of usd, 1 row in tables/grants.tsv, where from is "Gates Foundation". Exactly $10,000,000.
- $40,050,000: sum of usd, 1 row in tables/grants.tsv, where purpose is "Tuberculosis Vaccine Candidate". Exactly $40,050,000.
- $25,000,000: sum of usd, 1 row in tables/grants.tsv, where purpose is "Oral Cholera Vaccine Production". Exactly $25,000,000.
- $5,000,000: sum of usd, 1 row in tables/grants.tsv, where purpose is "Global Education Regranting". Exactly $5,000,000.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
