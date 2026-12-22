# The rules behind the card

- The numbers come from the charity's own public list of grants, read on December 21, 2026: every grant with the AI label, 640 grants to 291 names, $1,170,554,275 in all (`tables/ai_grants.tsv`). A grant counts in full in the sum that the list prints.
- "Committed" is the charity's word. It is not proof that the money was paid, and a grant can run over several years.
- "Ten groups" are the ten names with the largest sums, $597,265,284 together, 51.0% of the whole. Names are counted as the list prints them. `tables/other_ways.tsv` counts the share in other ways.
- The shape is the whole sum. The ten blocks and the pale block have areas true to their sums: the stack is 51.0% of the width, and each block is as high as its part of the ten. Under it stands no other scale.
- "281 other names" is every other recipient on the list, $573,288,991 together (`tables/all_names.tsv`).
- A dot stands at the 7 groups for which a sentence of their own website is in `tables/their_own_words.tsv`, with page, day and hash. For the other 3 no page was read, so a missing dot says nothing about them.

`build/count.py --check` counts every table again from the list. `build/redraw.py` counts them with the rules in `build/count_card.py`, draws the card and compares.
