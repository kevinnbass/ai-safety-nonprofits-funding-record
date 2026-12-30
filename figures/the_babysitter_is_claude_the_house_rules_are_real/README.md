# The babysitter is Claude. The house rules are real.

Anthropic wrote rules for how its AI, Claude, is to behave. We put five of them into the mouth of a babysitter. The babysitter's lines are ours. The passage under each line is Anthropic's own page, word for word, with the decisive words marked.

![The babysitter is Claude. The house rules are real.](CARD.png)

## The rows behind it

- [EVIDENCE.tsv](EVIDENCE.tsv): every word and number on the card, the exact words of its source, the address and the place in it.
- [tables/pairs.json](tables/pairs.json): the babysitter's lines, the passage under each and the marked words

## What stands against it

The same list stands alone in [LIMITS.md](LIMITS.md).

- The rules are public, and they also ask for balance, honesty and openness about refusing.
- The reserve about opinions is meant "primarily" for questions where reasonable people disagree.
- By default Claude is to follow the norms of those it works for even where it disagrees, and it may not resist being shut down.
- Claude.ai is for adults. For users who seem to be minors the rules ask for age-appropriate answers.
- The rules say what Anthropic wants, not what Claude always does.

## Sources

- Anthropic, Claude's constitution, on its website, read Dec. 29, 2026: https://www.anthropic.com/constitution
- The same text on GitHub, version of Dec. 21, 2026: https://github.com/anthropics/claude-constitution/blob/main/20261221-constitution.md

We link the pages and don't copy them here. `SOURCES_SHA256.txt` has the sum of each copy we read.

## Make it again

Open the page and look for each passage in tables/pairs.json. `code/shoot_paragraphs.py` takes the picture of each paragraph, `code/draw_card.py` sets the card, `code/check.py` compares every word with the page.
