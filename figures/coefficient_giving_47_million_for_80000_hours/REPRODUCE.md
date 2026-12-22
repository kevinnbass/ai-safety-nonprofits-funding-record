# The rules behind the card

- $47 million: sum of usd, 14 rows in tables/grants.tsv. Exactly $47,055,325.
- 14: rows in tables/grants.tsv. Exactly 14.
- 2017: the first year of award_date_utc in tables/grants.tsv.
- 2025: the last year of award_date_utc in tables/grants.tsv.
- `page/CUT.png` is a cut from 80,000 Hours, home page, https://80000hours.org/. Whole lines, as an ordinary browser 760 points wide showed the page on December 22, 2026, nothing set anew. The tint marks: "The world faces urgent risks from AI." and "find your role right away". The hash of the page and the place of the cut are in `page/CUT.json`.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
