# Coefficient Giving committed $3 million to ChinaTalk, which names Anthropic among its givers, too

![One large number, $3 million, over a line with ChinaTalk's own words on its readers](CARD.png)

ChinaTalk is a podcast and newsletter on China, technology and American policy. Coefficient Giving, the charity behind much of AI safety, committed $3,000,000 to it on July 9, 2026, for "Podcast, Newsletter, and Related Content".

ChinaTalk says of its audience: "ChinaTalk readers quite literally write the policies that govern America's relations with and response to China". On the same page it answers the question who has funded it: "We've received grants in the past from Coefficient Giving, Emergent Ventures, Macroscopic Ventures, the Andrew Marshall Foundation, CSIS, Anthropic and the US-Japan Foundation".

In August 2026 it told its readers of the new grant: "Thanks to a generous new grant from Coefficient Giving, ChinaTalk is now hiring".

Corrected on Dec. 25, 2026: the card said "the AI safety charity" and not its name. Now it says Coefficient Giving.

| Date | Sum | Grantee | Title on the list |
| --- | ---: | --- | --- |
| 2026-07-09 | $3,000,000 | ChinaTalk | Podcast, Newsletter, and Related Content |

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): the grant on the charity's list
  - [words.tsv](tables/words.tsv): ChinaTalk's own words
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Coefficient Giving, the public list of grants, all years, read December 21, 2026: https://coefficientgiving.org/grants/
  - ChinaTalk, About, read December 22, 2026: https://www.chinatalk.media/about
  - ChinaTalk, "$50k ChinaTalk Submission + Hiring Contest!", August 3, 2026, read December 22, 2026: https://www.chinatalk.media/p/50k-chinatalk-submission-hiring-contest
- **What it does not show:** that a giver has a say in what ChinaTalk says. See [LIMITS.md](LIMITS.md).

## Check it

```sh
python3 -IB build/count.py --check
```

It counts every number of this page again from the tables, apart from the program that drew the card. The last line is `count: PASS`. It needs nothing but Python.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, makes the numbers, the card and this page again and compares them. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The rules behind every number are in [REPRODUCE.md](REPRODUCE.md).
