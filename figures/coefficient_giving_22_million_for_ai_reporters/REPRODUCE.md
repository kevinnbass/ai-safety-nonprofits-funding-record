# The rules behind the card

- $22 million: sum of usd, 4 rows in tables/grants.tsv, where counted is "yes". Exactly $22,101,930.
- 4: rows in tables/grants.tsv, where counted is "yes". Exactly 4.
- $16.8 million: largest of usd, 4 rows in tables/grants.tsv, where counted is "yes". Exactly $16,810,000.
- 2024: the first year of award_date_utc in tables/grants.tsv, where counted is "yes".
- 2026: the last year of award_date_utc in tables/grants.tsv, where counted is "yes".
- `page/CUT.png` is a cut from Tarbell Center for AI Journalism, the page on its fellowship, https://www.tarbellcenter.org/fellowship. Whole lines, as an ordinary browser 430 points wide showed the page on December 22, 2026, nothing set anew. The tint marks: "$115,000 to $135,000". The hash of the page and the place of the cut are in `page/CUT.json`.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
