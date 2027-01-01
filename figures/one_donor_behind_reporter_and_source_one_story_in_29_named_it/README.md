# One donor behind reporter and source. One story in 29 named it.

![The 29 stories, the one disclosure in Transformer, four Tarbell awards and two sources in The San Francisco Standard](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

Coefficient Giving awarded the Tarbell Center for AI Journalism $22.1 million. 12 Tarbell fellows wrote or co-wrote these stories. The groups in them had money from the same donor.

Of **235 stories by fellows that we could read in full**, 29 used AI research and safety groups that met the funding test below. **One story named the shared donor.** On September 17, 2026, [Transformer](https://www.transformernews.ai/p/ai-expansion-could-create-lots-of-smaller-environmental-problems) described Epoch AI as “funded by Coefficient Giving, Transformer’s primary funder”. [Tarbell publishes Transformer](https://www.tarbellcenter.org/about) and says the publication retains full editorial independence.

## 1. The 29 stories

The [story table](tables/stories.tsv) runs from September 18, 2025 to November 19, 2026. Each story quotes someone from a group, attributes a point to someone there, uses the group’s work or covers the group itself. A group qualifies if a tax return records a payment for a year that ended **before the day of the story**, or, for the Machine Intelligence Research Institute alone, if the donor’s list dates an award before that day. Stories whose only such group had an award but no payment in our tax records aren’t in the 29. There are at least four of them. A record can become public later. We use the grant year in the return to date a payment. The return may give no transfer date.

The donor comparison links Coefficient Giving’s award list with grants reported by Good Ventures Foundation and Coefficient Giving Action Fund. [The records](LIMITS.md) identify separate organizations. An award alone cannot establish that money changed hands.

The table has 37 rows, one for each story and group. The card has one row per story. An ellipsis marks a shortened headline. The filled circle marks the story that named the shared funder. The 28 empty circles mean that the saved texts have no such disclosure. A credit for Tarbell alone answers a different question.

The bars start at zero on one dollar scale. Solid green shows payments. Hatching shows the [five awards to the Machine Intelligence Research Institute](tables/institute_awards.tsv). Each bar adds the amounts for distinct groups once. The longest, for TIME on December 29, 2025, adds $56,250,000 and $11,052,288 to give **$67,302,288**. The same grants recur across stories, so adding the bars would count money more than once.

## 2. Who gives Tarbell its money

[Coefficient Giving’s list](tables/awards.tsv) shows four awards to the Tarbell Center, all on one scale in this panel.

| Award date | Purpose | Dollars |
| --- | --- | ---: |
| November 17, 2024 | General support | $816,000 |
| March 6, 2025 | Operating costs | $2,888,000 |
| July 15, 2025 | General support | $1,587,930 |
| February 11, 2026 | General support | $16,810,000 |
| **Total** | | **$22,101,930** |

Coefficient Giving stands first on [Tarbell’s list of supporters](https://www.tarbellcenter.org/about). The list gives no ranking by amount. In 2023 the donor awarded Training for Good $999,000 for operating costs and the Tarbell Fellowship. That separate award falls outside the total.

## 3. One of the 29: “they share funders”

[The San Francisco Standard, October 17, 2026](https://sfstandard.com/2026/10/17/who-watching-ai-companies-handpicked-berkeley-safety-groups/), questions whether AI companies’ outside evaluators can act independently. The story says the labs and watchdogs share funders. It names none of those funders. A note identifies the reporter as a senior fellow for Tarbell.

The story quotes the executive director of Palisade Research and attributes a point about the scarcity of donors to a researcher at the Machine Intelligence Research Institute. In its [2025 return](https://gt990datalake-rawdata.s3.amazonaws.com/EfileData/XmlFiles/202623209349325787_public.xml), Coefficient Giving Action Fund reported a **$280,000** cash grant to Palisade for policy advocacy related to AI safety risks. The donor [awarded the institute **$14,756,250**](tables/institute_awards.tsv) from 2016 to 2020. Together those amounts give **$15,036,250** in the October 17 row.

## Beside other writers

Each of the [99 pairs](tables/pairs.tsv) puts two AI stories from one newsroom side by side. The last two columns count stories using a group that met the funding test. The shorter intervals are subsets of the first row.

| Time between stories | Pairs | Fellows | Other writers |
| --- | ---: | ---: | ---: |
| All intervals | 99 | 15 | 7 |
| Within 30 days | 83 | 13 | 6 |
| On the same day | 30 | 4 | 3 |

**Two newsrooms account for seven of the eight extra matches.** The Standard had four against zero in 10 pairs. TechCrunch had three against zero in 23. The remaining 66 pairs had eight against seven. Six of the seven other stories used groups in the 29. The seventh used Americans for Responsible Innovation, which also met the funding test.

Chance alone can give a gap at least as wide as 15 to 7 about **one time in nine**. If the 22 matches were scattered at random across two sets of 99 stories, the chance of a gap that large in either direction would be 11.18%. [Keeping pairs together](LIMITS.md) gives 9.63%. Both calculations simplify how newsrooms assign stories.

## Tables and sources

- [Stories and groups](tables/stories.tsv) · [Paired stories](tables/pairs.tsv) · [Tarbell awards](tables/awards.tsv)
- [Institute awards](tables/institute_awards.tsv) · [Selected grants from two returns](tables/payments.tsv) · [Sage return extract](tables/sage.tsv)
- [Quotations](tables/quotations.tsv) · [Card text](tables/card.tsv) · [Source addresses, dates and hashes](sources.tsv)

## What speaks against it

**All 29 stories have a page about the fellow that names Tarbell.** Eleven also mention Tarbell on the story page. [Tarbell lists its supporters](https://www.tarbellcenter.org/about). Its [ethics policy](https://www.tarbellcenter.org/ethics-and-standards) asks fellows to name Tarbell on the author page and gives journalists and newsrooms “complete control over everything they publish”. **The count shows what the stories leave out, not that a donor asked for a story.** The Standard itself is critical of the ties between safety groups and the labs under scrutiny.

The institute’s awards date from 2016 to 2020, before the fellowship began. The first fellowship award in [these records](tables/awards.tsv) is dated 2023. Palisade’s payment came from the donor’s action fund in 2025. The records cannot trace a particular award to a fellowship or a source choice.

We could read 235 stories in full. [About 650 more](LIMITS.md) were known by address only. Of the 12 fellows who wrote or co-wrote the 29, one at TIME accounts for **nine**. Two stories have other writers alongside the fellow, in The San Francisco Standard on September 21, 2026 and Fortune on October 16, 2026.

Other writers use these groups too. Two newsrooms account for most of the gap, and chance could explain it. Among the 30 pairs published on the same day the gap is one story.

## How to check it

Use Python 3.11 or later and [Pillow with RAQM support](build/requirements.txt). From this directory run

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

The checker recounts the groups, profiles and pairs, compares the amounts and dates, checks the chart scales and layout, redraws the three images in memory and verifies the [manifest](MANIFEST.sha256). Changing record 40838 from 16810000 to 16810001 fails the award check even with an updated manifest. Success ends with `count: PASS`.

For the optional offline reconstruction, PAPERS holds the files in [the index](sources.tsv) except S46–S48. FACTS holds those review files, including the corrected story compilation in its papers subdirectory. POST_FILE is the separate post. The first command checks the saved evidence, tables and post. Only the two commands with `--write` replace files.

```sh
python3 -IB build/count.py --check --papers PAPERS --facts FACTS --post POST_FILE
python3 -IB build/evidence.py PAPERS --facts FACTS --write
python3 -IB build/draw_card.py --write
python3 -IB build/count.py --check
```
