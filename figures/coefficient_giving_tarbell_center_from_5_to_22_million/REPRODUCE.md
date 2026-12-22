# The rules behind the card

- $22,101,930: sum of usd, 4 rows in tables/grants.tsv, where counted is "yes". Exactly $22,101,930.
- 4: rows in tables/grants.tsv, where counted is "yes". Exactly 4.
- $816,000: sum of usd, 1 row in tables/grants.tsv, where award_date is "2024-11-17". Exactly $816,000.
- $2,888,000: sum of usd, 1 row in tables/grants.tsv, where award_date is "2025-03-06". Exactly $2,888,000.
- $1,587,930: sum of usd, 1 row in tables/grants.tsv, where award_date is "2025-07-15". Exactly $1,587,930.
- $16,810,000: sum of usd, 1 row in tables/grants.tsv, where award_date is "2026-02-11". Exactly $16,810,000.
- $5,291,930: sum of usd, 3 rows in tables/grants.tsv, where counted is "yes" and on_the_list_of_sept_11_2026 is "yes". Exactly $5,291,930.
- 3: rows in tables/grants.tsv, where counted is "yes" and on_the_list_of_sept_11_2026 is "yes". Exactly 3.
- 3.2: fourth divided by before. Exactly 3.1765.
- $999,000: sum of usd, 1 row in tables/grants.tsv, where award_date is "2023-09-26". Exactly $999,000.
- $90,000: sum of from_usd, 1 row in tables/pay.tsv, where page_saved_by_the_archive is "2026-08-12" and for_whom is "senior fellows". Exactly $90,000.
- $110,000: sum of to_usd, 1 row in tables/pay.tsv, where page_saved_by_the_archive is "2026-08-12" and for_whom is "senior fellows". Exactly $110,000.
- $115,000: sum of from_usd, 1 row in tables/pay.tsv, where page_saved_by_the_archive is "2026-10-19" and for_whom is "senior fellows". Exactly $115,000.
- $135,000: sum of to_usd, 1 row in tables/pay.tsv, where page_saved_by_the_archive is "2026-10-19" and for_whom is "senior fellows". Exactly $135,000.
- $60,000: sum of from_usd, 1 row in tables/pay.tsv, where page_saved_by_the_archive is "2026-08-12" and for_whom is "fellows". Exactly $60,000.
- $80,000: sum of to_usd, 1 row in tables/pay.tsv, where page_saved_by_the_archive is "2026-08-12" and for_whom is "fellows". Exactly $80,000.
- $75,000: sum of from_usd, 1 row in tables/pay.tsv, where page_saved_by_the_archive is "2026-10-19" and for_whom is "fellows". Exactly $75,000.
- $120,000: sum of to_usd, 1 row in tables/pay.tsv, where page_saved_by_the_archive is "2026-10-19" and for_whom is "fellows". Exactly $120,000.
- The columns stand on one scale that begins at zero. No column is drawn higher than its number.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
