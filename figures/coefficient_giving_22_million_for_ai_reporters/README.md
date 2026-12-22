# Coefficient Giving committed $22 million to a group that places AI reporters in newsrooms

![One large number, $22 million, over a cut from the Tarbell Center's own page on what its senior fellows earn](CARD.png)

Coefficient Giving committed $22,101,930 in 4 grants to the Tarbell Center for AI Journalism, from 2024 to 2026. The largest is $16.8 million, of February 2026.

Tarbell's own page says: "Fellows are placed as reporters at a newsroom covering artificial intelligence for nine months." Their salaries come from Tarbell, for senior fellows "from $115,000 to $135,000". And it says: "Host newsrooms in the past have included CBS News, The Bureau of Investigative Journalism, MIT Technology Review, TIME, and many other leading outlets."

| Date | Sum | Grantee | Title on the list | In the number |
| --- | ---: | --- | --- | --- |
| 2023-09-26 | $999,000 | Training for Good | Operating Costs and Tarbell Fellowship | no |
| 2024-11-17 | $816,000 | Tarbell Center for AI Journalism | General Support | yes |
| 2025-03-06 | $2,888,000 | Tarbell Center for AI Journalism | Operating Costs | yes |
| 2025-07-15 | $1,587,930 | Tarbell Center for AI Journalism | General Support | yes |
| 2026-02-11 | $16,810,000 | Tarbell Center for AI Journalism | General Support | yes |

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): the 4 grants, and one of 2023 to the group that first ran the fellowship, which is not counted
  - [words.tsv](tables/words.tsv): the words quoted from Tarbell's page
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Coefficient Giving, the public list of grants, all years, read December 21, 2026: https://coefficientgiving.org/grants/
  - Tarbell Center for AI Journalism, Fellowship, read November 24, 2026: https://www.tarbellcenter.org/fellowship
  - Tarbell Center for AI Journalism, About, read November 24, 2026: https://www.tarbellcenter.org/about
  - The same page on the fellowship, seen December 22, 2026, Central time, for the cut on the card: https://www.tarbellcenter.org/fellowship
- **What it does not show:** that a donor told a reporter what to write. Tarbell says that its donors have no control over that. See [LIMITS.md](LIMITS.md).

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
