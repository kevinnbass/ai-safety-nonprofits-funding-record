# The rules behind the card

- The sums for 2024 ($168,000,000), 2025 ($351,000,000) and August 2026 ($352,000,000) are the charity's own, from its announcement of September 9, 2026, rows A1 to A3 of `tables/announcement.tsv`. They cannot be recounted from its public list.
- The striped bar is its own forecast for 2026, "on track to commit over $1 billion". It is drawn to $1,000,000,000 and left open on the right, because the charity says "over".
- "Committed" is the charity's word, row A5: ""Committed" refers to grants we've formally recommended for funding, which approximates the money we can be reasonably sure will reach grantees."
- "Its public list" is `tables/grants_index.tsv`, as read on December 21, 2026. It has 2 grants under "Navigating Transformative AI" with a date in August 2026, $81,396,286 together.
- "Launched by" is from the letter of Cari Tuna and Dustin Moskovitz at Good Ventures, "Series A" from Anthropic's own page of May 28, 2021. Addresses and hashes are in `sources.tsv`.
- The quotation is two sentences that follow each other on the page, rows A2 and A3, word for word, set in the card's own type. It is no picture of the page.

`build/count.py --check` recounts the tables of the public list. `build/redraw.py` reads the sums again with the rules in `build/count_card.py`, draws the card and compares.
