# A program inside USAID applied to a private charity for money and was awarded $45 million

![$45 million, awarded by Coefficient Giving to a program inside USAID in January 2023, over a cut from USAID's own newsletter](CARD.png)

In 2022 the charity Open Philanthropy, today Coefficient Giving, held a contest for foundations that hand out grants. One of the winners was a part of the American government: Development Innovation Ventures, a program inside USAID. Its award of January 12, 2023 was $45,000,000. The same charity is behind many of the grants for AI safety.

| Winner, as the charity prints it | Awarded |
| --- | ---: |
| Development Innovation Ventures | $45,000,000 |
| Eleanor Crook Foundation | $25,000,000 |
| Global Education, Bill & Melinda Gates Foundation | $5,000,000 |
| Global Health Innovation, Bill & Melinda Gates Foundation | $65,000,000 |
| Tara Climate Foundation | $10,000,000 |
| **Together** | **$150,000,000** |

- **The tables behind the card:** [the contest](tables/contest.tsv), [the grants for staff at USAID](tables/staff_grants.tsv), [the lines of the White House budget office](tables/budget_office.tsv), [the grants after the shutdown](tables/after_the_shutdown.tsv), [the words quoted here](tables/words.tsv).
- **The source:** the charity's own announcement and USAID's own newsletter, both of January 12, 2023. Addresses and hashes are in [sources.tsv](sources.tsv).
- **What it does not show:** how much of the award was spent, or that anybody broke a rule. See [LIMITS.md](LIMITS.md).

## How it went, in their own words

- **The contest.** "We received over 100 expressions of interest from foundations around the world." The charity then "invited over 60 of the most promising candidates to submit written applications (with a 5,000-word limit)", and ten finalists sent a proposal. Of the written applications its page of the contest says: "This round will have a limit of 5,000 words (approximately 10 single-spaced pages). The deadline for submissions is Tuesday, May 31, 2022." The Gates Foundation won $70 million in it for two of its programs.
- **USAID's newsletter.** The program "was selected to receive a $45 million award from Open Philanthropy to identify and help scale cost-effective interventions in global development". Its chief wrote: "it is humbling for donors to be on the other side of the funding application process!"
- **What it was for.** The program was "launching a new “Stage 4” initiative". "With Stage 4 grants, we intend to help scale up some of the most promising programs in our portfolio through partnerships with Missions and Bureaus across USAID." And: "We hope these awards will help integrate innovations that have been rigorously demonstrated to cost-effectively improve development outcomes into broader USAID programming."
- **The two parts.** The charity's page of the grant says: "This includes a $42,500,000 grant to USAID as well as a grant of $2,500,000 to CRI Foundation for its work to support DIV."
- **The end.** "DIV shut down in 2025 as a result of changes to USAID's structure. As a result, we terminated our grant agreement and recovered our unspent funding."
- **What came after.** The program is now a private nonprofit, the DIV Fund. The Associated Press wrote in February 2026 that this "is thanks to $48 million raised from two private donors", and that Coefficient Giving is one of them. "The other funder is anonymous." The charity's list has $25,200,000 for "DIV Fund 2.0", October 2025.

## The grants for staff at USAID

The same charity committed $2,590,006 more for people who were to work at USAID.

| Date | To | Committed | In the charity's own words |
| --- | --- | ---: | --- |
| September 2022 | Center for Global Development | $1,411,409 | "to support their work placing two fellows in the Office of the Chief Economist at the United States Agency for International Development (USAID)" |
| January 2023 | International Rescue Committee | $1,071,597 | "to support the placement of a senior IRC staffer at the United States Agency for International Development (USAID) via the Intergovernmental Personnel Act" |
| July 2023 | Center for Global Development | $107,000 | "to support a staff placement at the United States Agency for International Development (USAID), via the Intergovernmental Personnel Act" |

USAID says of that office: "in 2023, USAID established the independent Office of the Chief Economist". Its former chief said in April 2025 that building it meant "even raising some funds from private philanthropies which allowed us to move faster and more flexibly", and that "USAID's money was tightly allocated by Congress, which makes it hard to start new initiatives". He did not say which philanthropies.

## What the government's own books show

USAID kept gifts in an account of their own, and the White House budget office approved what could be used from it, line by line. In both years the lines of the projects add up to all new gifts of the year. Money left over from the year before has a line of its own, so the two sums of $9,000,000 are separate.

| Fiscal year | Line in the budget office's file | Approved |
| --- | --- | ---: |
| 2023 | Development Innovation Ventures | $9,000,000 |
| 2024 | Development Innovation Ventures | $9,000,000 |
| 2024 | Office of the Chief Economist | $499,980 |

For the program that is $18,000,000 in two years. **The files do not name the giver of these three lines.**

On January 14, 2025 the same office approved $300,000 from "Good Ventures Foundation". That is a separate body. It says of Coefficient Giving that it "is our primary philanthropic advisor". The file does not say what the money was for. It has $300,000 from the Gates Foundation as well, and most of the rest is from other governments.

## The law

USAID may take gifts. Section 635(d) of the Foreign Assistance Act (22 U.S. Code 2395) says: "The President may accept and use in furtherance of the purposes of this chapter, money, funds, property, and services of any kind made available by gift, devise, bequest, grant, or otherwise for such purpose." The Intergovernmental Personnel Act lets a federal agency borrow staff from outside.

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. It adds up the tables and looks whether this page gives the same numbers and words. The charity's whole list of 3,144 grants is in the [entry on August 2026](https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/coefficient_giving_ai_safety_352_million_in_august).

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. `page/CUT.png` is a cut from USAID, DIV Newsletter, January 12, 2023, https://content.govdelivery.com/accounts/USAIDHQ/bulletins/341fa73. Whole lines, as an ordinary browser 330 points wide showed the page on December 22, 2026, nothing set anew. The hash of the page and the place of the cut are in `page/CUT.json`.
