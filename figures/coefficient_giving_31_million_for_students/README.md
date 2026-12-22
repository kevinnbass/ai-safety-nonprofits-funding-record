# Coefficient Giving committed $31.6 million to campus groups, scholarships and summer programs for students

![One large number, $31.6 million, over three bars for campus groups, scholarships and courses, and summer programs](CARD.png)

Coefficient Giving's own list has 23 grants to groups, scholarships and programs for students, $31,638,260 together, from 2016 to 2026.

Among them are the "University Organizer Fellowship", the "Atlas Fellowship" and the "European Summer Program on Rationality".

| Date | Sum | Grantee | Title on the list | Kind |
| --- | ---: | --- | --- | --- |
| 2022-09-09 | $8,122,990 | University Organizer Fellowship | Support for Student Group Organizers | campus groups |
| 2022-03-16 | $5,000,000 | Atlas Fellowship | Scholarships and Summer Program for Students | scholarships and courses |
| 2022-05-06 | $4,715,000 | European Summer Program on Rationality | General Support | summer programs |
| 2022-06-10 | $2,250,788 | Various Individuals | Open Philanthropy Undergraduate Scholarships | scholarships and courses |
| 2023-04-13 | $2,000,000 | Atlas Fellowship | General Support | scholarships and courses |
| 2022-12-13 | $1,800,000 | Atlas Fellowship | General Support | scholarships and courses |
| 2024-10-16 | $1,170,000 | Cambridge Boston Alignment Initiative | Student AI Safety Groups | campus groups |
| 2024-10-21 | $886,285 | Kairos Project | AI Safety University Group Support | campus groups |
| 2022-08-29 | $700,000 | Center for Applied Rationality | SPARC | summer programs |
| 2024-01-09 | $652,465 | Condor Camp | Summer Program for Brazilian Students | summer programs |
| 2018-01-18 | $560,000 | Center for Applied Rationality | Summer Program on Applied Rationality and Cognition | summer programs |
| 2026-07-27 | $525,000 | Class Action | Student Organizing on Career Choice at US Universities | campus groups |
| 2019-07-05 | $510,000 | European Summer Program on Rationality | General Support | summer programs |
| 2024-01-23 | $500,000 | FABRIC | Rationality Camp Programs | summer programs |
| 2023-11-22 | $405,254 | Arcadia Impact | University Group Support | campus groups |
| 2017-05-17 | $340,000 | Center for Applied Rationality | European Summer Program on Rationality | summer programs |
| 2016-05-17 | $304,000 | Center for Applied Rationality | SPARC | summer programs |
| 2023-06-23 | $301,197 | Condor Camp | Summer Program for Brazilian Students | summer programs |
| 2021-10-05 | $250,275 | Bit by Bit Coding | High School Courses on Neural Networks | scholarships and courses |
| 2022-08-16 | $250,000 | Kuhan Jeyapragasan | University Group Organizing | campus groups |
| 2024-08-20 | $180,000 | Summer Program on Applied Rationality and Cognition | General Support | summer programs |
| 2025-03-26 | $165,000 | Stanford University | Transformative AI Summer Program (Philip Trammell) | summer programs |
| 2023-12-18 | $50,006 | Cambridge Existential Risk Initiative | Student Group Expenses | campus groups |

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): all 23 grants, with the kind in the last column
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Coefficient Giving, the public list of grants, all years, read December 21, 2026: https://coefficientgiving.org/grants/
- **What it does not show:** what the students did afterwards. See [LIMITS.md](LIMITS.md).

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
