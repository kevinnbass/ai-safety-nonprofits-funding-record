# Coefficient Giving, the charity behind much of AI safety, also committed $46 million to the welfare of fish

![One large number, $46 million, committed to the welfare of fish, and the title of three of the grants](CARD.png)

Coefficient Giving files 71 grants under "Farm Animal Welfare; Fish Welfare", $46,507,761 together, from 2017 to 2026.

Three of them, $1,933,502 together, have the title "Developing a Method of Humane Slaughter for Fish". They are of May and July 2026.

| Date | Sum | Grantee | Title on the list |
| --- | ---: | --- | --- |
| 2026-08-31 | $2,924,985 | Nofima | Fish Welfare Research |
| 2021-11-18 | $2,672,830 | fair-fish international association | Wild-Caught Fish Welfare Standards |
| 2017-06-22 | $2,528,678 | Humane Slaughter Association | Fish, Crustacean, and Cephalopod Welfare |
| 2026-08-11 | $2,100,000 | One Health and Development Initiative | Fish Welfare Policy Development and Implementation in Africa |
| 2026-10-01 | $2,100,000 | Institute of Marine Research | Fish Welfare Research |
| 2026-10-31 | $2,040,000 | FishEthoGroup | Wild Fish Welfare Research |
| 2025-11-25 | $1,998,533 | FAI Farms | Tilapia and Poultry Welfare Industry Outreach |
| 2023-08-08 | $1,919,600 | FAI Farms | Aquaculture Welfare Reforms |
| 2023-10-30 | $1,736,622 | Eurogroup for Animals | Fish Welfare |
| 2024-04-09 | $1,504,198 | Compassion in World Farming | Farmed Fish Welfare |
| 2026-07-09 | $1,430,000 | Dyrevernalliansen (The Norwegian Animal Protection Alliance) | Fish Welfare Policy Work in Norway |
| 2026-07-06 | $1,378,618 | Meritens | Developing a Method of Humane Slaughter for Fish |
| 2025-12-18 | $1,089,625 | The Center for Responsible Seafood | Fish Welfare Research and Outreach |
| 2026-09-08 | $970,000 | Nautilus Collaboration | Fish Welfare Research |
| 2022-09-06 | $904,610 | Dave Little | Fish Welfare Research |

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): all 71 grants that the list files under fish welfare. The table above shows the fifteen largest
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Coefficient Giving, the public list of grants, all years, read December 21, 2026: https://coefficientgiving.org/grants/
- **What it does not show:** that this money was taken from AI safety. The charity funds many things and says so. See [LIMITS.md](LIMITS.md).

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
