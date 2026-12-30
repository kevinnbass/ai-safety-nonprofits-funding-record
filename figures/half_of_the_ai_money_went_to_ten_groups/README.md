# Half of the money that Coefficient Giving has committed to AI went to ten groups

![The ten groups with half of Coefficient Giving's AI money](CARD.png)

Coefficient Giving, formerly Open Philanthropy, publishes a list of its grants. On that list, read on December 21, 2026, there are 640 grants under its AI label, $1,170.6 million to 291 names. Ten of them have $597.3 million, 51.0%.

| | Group | Grants | Committed |
| ---: | --- | ---: | ---: |
| 1 | Center for Security and Emerging Technology | 4 | $104.4 million |
| 2 | Redwood Research | 5 | $99.4 million |
| 3 | Epoch | 7 | $84.8 million |
| 4 | FAR AI | 18 | $59.3 million |
| 5 | RAND Corporation | 11 | $56.0 million |
| 6 | Mathematical AI Safety Institute | 1 | $50.5 million |
| 7 | Centre for the Governance of AI | 15 | $46.7 million |
| 8 | Institute for AI Policy and Strategy | 4 | $34.2 million |
| 9 | University of California, Berkeley | 23 | $31.8 million |
| 10 | OpenAI | 1 | $30.0 million |

- **The tables behind the card:** [the ten groups](tables/ten_groups.tsv), [what seven of them say about their work with governments](tables/their_own_words.tsv), [all 291 names](tables/all_names.tsv), [every AI grant](tables/ai_grants.tsv) and [the share counted in other ways](tables/other_ways.tsv).
- **The source:** the charity's own [list of grants](https://coefficientgiving.org/grants/), read on December 21, 2026. Addresses are in [sources.tsv](sources.tsv).
- **What it does not show:** what has been paid out, or what any group was asked to say. See [LIMITS.md](LIMITS.md).

## In their own words

At least seven of the ten write on their own websites that they advise, inform or work with governments.

| Group | On its own website |
| --- | --- |
| Center for Security and Emerging Technology | "serve as trusted advisors to national security policymakers" |
| Redwood Research | "We collaborate with governments and advise AI companies including Google DeepMind and Anthropic" |
| Epoch | "inform governments of the state of the art in AI so they can enact wiser policies" |
| FAR AI | "advising governments" |
| RAND | "RAND serves as a trusted advisor that helps leaders tackle tough problems across nearly all policy domains" |
| Centre for the Governance of AI | "help decision-makers in government and industry navigate the transition to a world with advanced AI" |
| Institute for AI Policy and Strategy | "Our work equips policymakers and industry leaders" |

Five of these seven also call themselves independent or nonpartisan ([the sentences, with page, day and hash](tables/their_own_words.tsv)). For the other three of the ten no page was read.

## One university and five others

![One American university was awarded more AI money by Coefficient Giving than Berkeley, MIT, Stanford, Harvard and Carnegie Mellon together](CARD_ONE_UNIVERSITY.png)

Georgetown University was awarded $104.9 million in these 640 awards, $104.4 million of it under the name of its Center for Security and Emerging Technology. Berkeley, MIT, Stanford, Harvard and Carnegie Mellon together had $80.0 million. The center works on biotechnology, too; the donor files these awards under AI. Every award: [ai_grants.tsv](tables/ai_grants.tsv).

## The share, counted in other ways

| Counted | The ten largest have |
| --- | ---: |
| Names as printed on the list | 51.0% |
| Spellings of one organization joined | 51.8% |
| Without OpenAI | 52.0% |
| Grants since January 2023 | 53.5% |
| Grants since January 2025 | 58.4% |
| Grants up to December 2025 | 53.8% |

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. It counts every table and every number of this page again from [tables/ai_grants.tsv](tables/ai_grants.tsv). The whole list of 3,144 grants and the hashes of the pages it came from are in the [entry on August 2026](https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/coefficient_giving_ai_safety_352_million_in_august).

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, counts the tables again with its own rules (`build/count_card.py`), draws the card and compares it with this one. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels, `ALT.txt` may not. The rules behind every number on the card are in [REPRODUCE.md](REPRODUCE.md).
