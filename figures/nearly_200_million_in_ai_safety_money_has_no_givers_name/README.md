# Nearly $200 million in AI safety money has no giver's name

![All 47 groups ranked by contributions, the trust’s grant to Horizon and the total with and without a giver’s name.](CARD.png)

47 AI safety and policy groups took in $670,565,990 in contributions after subtracting government grants, by 136 tax returns for periods from January 2015 to March 2026. The count credits $471,389,918 to named givers. The other $199,176,072, about three dollars in ten, has no giver's name.

A giver counts as named when one of three says who gave and how much: the payer's own tax return, a funder's public list, or the group itself. Leaving contributors’ names off the public copy is generally legal. The IRS says that a tax-exempt organization is "[generally not required to disclose publicly the names or addresses of its contributors](https://www.irs.gov/charities-non-profits/public-disclosure-and-availability-of-exempt-organizations-returns-and-applications-contributors-identities-not-subject-to-disclosure)".

## Reading the picture

1. [All 47 groups](tables/groups.tsv) appear in order of contributions less government grants. Each row prints that amount and the dollars without a giver's name. Green marks the amount credited to named givers. An open rust frame marks the balance. Bars for ranks 25–47 use ten times the horizontal scale. The [full text](ALT.txt) expands shortened names. Horizon had the largest balance, $31,674,147. Fathom’s $99,300 with a name is the sum of $50,000 and $49,300 in [payments](tables/payments.tsv), sources S247 and S306. The percentage in the group table rounds to a whole percent.
2. The marked excerpt typesets three fields from the [National Philanthropic Trust grant record](papers/S250.xml), lines 129593–129608 of [the filed XML](https://gt990datalake-rawdata.s3.amazonaws.com/EfileData/XmlFiles/202511339349301311_public.xml). The [header fields](papers/S250.txt) give the period and the return timestamp. The currency formatting, field labels and highlighting are ours. The entry identifies the trust and Horizon. It does not identify the original donor, the type of account behind this grant or which other records might cover the same dollars. The $7,527,232 is an example, never an addition to the total.
3. The full-period bar uses the careful count in [results](tables/results.tsv). The [calculation](build/compute.py) compares sums across reporting periods, so it cannot assign named and unnamed amounts to individual years. The second figure gives the strict result.

**Which returns.** The [136 returns](tables/returns.tsv) report $671,096,228 in contributions, including $530,238 in government grants. The card retains Tarbell’s [October filing](https://gt990datalake-rawdata.s3.amazonaws.com/EfileData/XmlFiles/202632819349301338_public.xml) of $6,268,279. Its [November amendment](https://gt990datalake-rawdata.s3.amazonaws.com/EfileData/XmlFiles/202623239349301167_public.xml) reports $6,368,279 for the same year. Substituting the amendment raises the careful total to $670,665,990 and the named amount to $471,489,918. The unnamed amount stays $199,176,072. Under the strict rule the unnamed amount would be $242,574,130.

**Public First Action.** Its [only return in this set](https://gt990datalake-rawdata.s3.amazonaws.com/EfileData/XmlFiles/202603219349202255_public.xml) covers 2025. Anthropic announced [$20 million on Feb. 12, 2026](https://www.anthropic.com/news/donate-public-first-action), and [another $20 million on July 21](https://www.anthropic.com/news/donation-public-first-action). Anthropic says the money can’t be used to influence elections. Neither announcement enters the 2025 row.

## Two rules, and the years to 2024 alone

| Rule | Returns | Took in | Giver named | No giver named | Share |
| --- | --- | ---: | ---: | ---: | ---: |
| careful | all returns, to March 2026 | $670,565,990 | $471,389,918 | $199,176,072 | 29.7% |
| careful | returns to December 2024 alone | $362,698,175 | $254,674,531 | $108,023,644 | 29.8% |
| strict | all returns, to March 2026 | $670,565,990 | $428,091,860 | $242,474,130 | 36.2% |
| strict | returns to December 2024 alone | $362,698,175 | $220,575,583 | $142,122,592 | 39.2% |

The card uses the careful rule, the one that is easiest on the groups. It counts an award up to a year before a group's first return, and it counts METR's [$17 million through The Audacious Project](https://metr.org/blog/2024-10-09-new-support-through-the-audacious-project/) as named, though the givers behind that project aren't named one by one. It counts the whole [list of contributors](https://intelligence.org/topcontributors/) that the Machine Intelligence Research Institute prints, $39,845,920 from 184 names, though the list goes back to before 2015. Only the $15,592,829 of 2021 that the institute itself calls [anonymous](https://intelligence.org/2021/05/13/two-major-donations/) stay without a name there. The strict rule does none of this. The years to 2024 stand alone because many payers' returns for 2025 aren't public yet.

## The twelve groups with the most money without a name

| Group | Took in | Giver named | No giver named | Share |
| --- | ---: | ---: | ---: | ---: |
| Horizon Institute for Public Service | $45,924,422 | $14,250,275 | $31,674,147 | 69% |
| Center for AI Safety | $42,036,198 | $17,063,937 | $24,972,261 | 59% |
| Fathom | $22,379,459 | $99,300 | $22,280,159 | 100% |
| METR | $42,242,808 | $26,270,199 | $15,972,609 | 38% |
| Machine Intelligence Research Institute | $54,312,691 | $38,719,862 | $15,592,829 | 29% |
| Transluce | $13,420,000 | $835,180 | $12,584,820 | 94% |
| Alignment Research Center | $20,222,553 | $8,608,000 | $11,614,553 | 57% |
| Berkeley Existential Risk Initiative | $33,118,256 | $26,478,518 | $6,639,738 | 20% |
| Institute for Law & AI | $14,420,455 | $7,932,665 | $6,487,790 | 45% |
| Ought | $14,577,902 | $9,368,333 | $5,209,569 | 36% |
| Secure AI Project | $5,540,879 | $520,000 | $5,020,879 | 91% |
| EleutherAI Institute | $8,539,207 | $4,048,031 | $4,491,176 | 53% |

Both rules for all 47 groups appear in [the table of groups](tables/groups.tsv).

## What stands behind the count

- **Funds of other people's money.** A donor-advised fund reports the payment and not the person whose money it was. Silicon Valley Community Foundation reported $130,410,171 to 28 of the groups in years that touch theirs. Where a funder's public list explains such money, it counts as named.
- **What such a payment can look like.** The National Philanthropic Trust reported $7,527,232 to the Horizon Institute for Public Service. On [its return](https://gt990datalake-rawdata.s3.amazonaws.com/EfileData/XmlFiles/202511339349301311_public.xml) the trust files each of the 18,583 groups on its Schedule I under one of eight headings, from "RELIGION" to "HEALTH". This one stands under "HEALTH".
- **Advances.** The [Survival and Flourishing Fund](https://survivalandflourishing.fund/2025/recommendations) prints an advance beside some awards of 2025. Where the advance is larger than the award, only the advance was meant to be paid, by its own note, so it counts here. Of the 47 that touches the Center for AI Safety ($433,911) and the Secure AI Project ($520,000).
- **Old names and sponsors.** An award counts for a group under its older name, too, and when it went through a sponsor: the Legal Priorities Project is the Institute for Law & AI today, the Fund for Alignment Research is FAR.AI, and Sage makes the AI Village.
- **Never twice.** For each group and each funder the larger of two sums counts, the one on the tax returns or the one on the funder's list, and never more than the group took in.
- **The groups' own words.** The Berkeley Existential Risk Initiative [prints a table of its givers](https://www.existence.org/transparency-donations), year by year. For each year the larger sum counts, its table or what the funders print. The Machine Intelligence Research Institute [wrote about a gift worth $4,378,159](https://intelligence.org/2021/05/13/two-major-donations/) from a named donor. The Frontier Model Forum is ["funded by fees from its member firms"](https://www.frontiermodelforum.org/about-us/), and MLCommons [by its members](https://mlcommons.org/our-members/). All of that counts as named.
- **Which 47 groups.** Every group that the public [table of tax returns of AI groups](https://kevinnbass.github.io/frontier-ledger/data/tables/safety-group-returns.csv) marks as an AI group, less one. That table was made before this count and for another purpose.
- **The one left out.** The [Future of Life Institute](https://futureoflife.org/about-us/funding/) names its "largest donor by far". It reported $670,530,459 in contributions for 2021 alone, as much as the 47 groups in eleven years. With it the dollars without a name don't shrink, but the share does.

## The tables and the sources

- **The tables:** [results](tables/results.tsv), [the groups](tables/groups.tsv), [their returns](tables/returns.tsv), [payments on the payers' returns](tables/payments.tsv), [awards on public lists](tables/awards_on_public_lists.tsv), [the Berkeley initiative's own list by year](tables/beri_own_list_by_year.tsv), [what other groups say themselves](tables/named_by_the_groups.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md).

- [Evidence from the grant record and the footnotes](tables/evidence.tsv) links each field by source ID to [sources.tsv](sources.tsv). S339 and S340 cover the excluded institute and IRS guidance. S343 and S344 cover the announcements. S129 and S345 are Tarbell’s two filings. The [extractor](build/evidence.py) checks selected passages and fields offline. To reproduce those selections from the complete saved files, use Beautiful Soup 4 and run `python3 -IB build/evidence.py --extract DIR --write` with the files under their names in the register.

## How to check it

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/evidence.py
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

The count rebuilds the group and summary tables, checks the filing excerpts and the amendment calculation, then compares the card and both previews pixel by pixel. Its last line is `count: PASS`. Run `python3 -IB build/draw_card.py --write` to rebuild the images and full text.
