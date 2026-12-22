# One grant to the Tarbell Center for AI Journalism is three times everything before it

![Four columns by date, $816,000, $2,888,000, $1,587,930 and $16,810,000, the last far taller than the others, under the total $22,101,930](CARD.png)

Coefficient Giving committed $22,101,930 in 4 grants to the Tarbell Center for AI Journalism. The first three together are $5,291,930. The fourth, of February 11, 2026, is $16,810,000, 3.2 times as much.

A copy of the same list saved on September 11, 2026 has only the first three. The fourth carries September 16, 2026 as its day of publication. So $5,291,930 was the right sum until then, and it is the one that was read out on the Principled podcast in December 2026.

Tarbell places reporters in newsrooms to cover AI, and their salaries come from Tarbell. In August 2026 its page offered senior fellows $90,000 to $110,000, in October 2026, for the next class, $115,000 to $135,000. Other fellows were offered $60,000 to $80,000 in August and $75,000 to $120,000 in October. The page does not say why.

| Awarded | Sum | Grantee | Title on the list | Published on the list | On the list of Sept. 11 | In the number |
| --- | ---: | --- | --- | --- | --- | --- |
| 2023-09-26 | $999,000 | Training for Good | Operating Costs and Tarbell Fellowship | 2024-01-18 | yes | no |
| 2024-11-17 | $816,000 | Tarbell Center for AI Journalism | General Support | 2025-10-28 | yes | yes |
| 2025-03-06 | $2,888,000 | Tarbell Center for AI Journalism | Operating Costs | 2025-10-28 | yes | yes |
| 2025-07-15 | $1,587,930 | Tarbell Center for AI Journalism | General Support | 2026-04-14 | yes | yes |
| 2026-02-11 | $16,810,000 | Tarbell Center for AI Journalism | General Support | 2026-09-16 | no | yes |

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): the 4 grants with the day of award and the day of publication, and one of 2023 to the group that first ran the fellowship, which is not counted
  - [pay.tsv](tables/pay.tsv): what Tarbell's page offered fellows in August and in October 2026, with the Archive's address of each copy
  - [words.tsv](tables/words.tsv): the words quoted from Tarbell's pages
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Coefficient Giving, the public list of grants, all years, read December 21, 2026: https://coefficientgiving.org/grants/
  - The same list as saved on September 11, 2026: https://coefficientgiving.org/grants/
  - Tarbell Center for AI Journalism, Fellowship, as saved by the Internet Archive on August 12, 2026: https://web.archive.org/web/20260812132116/https://www.tarbellcenter.org/fellowship
  - The same page as saved by the Internet Archive on October 19, 2026: https://web.archive.org/web/20261019153005/https://www.tarbellcenter.org/fellowship
  - Tarbell Center for AI Journalism, About, read November 24, 2026: https://www.tarbellcenter.org/about
  - Tarbell Center for AI Journalism, Fellowship, read November 24, 2026: https://www.tarbellcenter.org/fellowship
- **What it does not show:** that a donor told a reporter what to write, or why the pay went up. Tarbell says: "Our donors have no editorial control over the work of Tarbell, our fellows, or our grantees." See [LIMITS.md](LIMITS.md).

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
