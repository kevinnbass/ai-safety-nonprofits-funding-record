# Congress asked. Anthropic's co-founder answered "N/A".

![The same question on two House forms, the typed answer "N/A" in 2024 and a red "NO" in 2025. Below them two letters from the printed hearing with SeedAI among the signers, and a line of years with Jack Clark's seat at SeedAI and three awards.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

On **February 6, 2024** Jack Clark, a co-founder of Anthropic, testified before two subcommittees of the House Committee on Science, Space, and Technology. The [form for witnesses](https://docs.house.gov/meetings/SY/SY15/20240206/116790/HHRG-118-SY15-TTF-ClarkJ-20240206.pdf) asks:

> Are you a fiduciary—including, but not limited to, a director, officer, advisor, or resident agent—of any organization or entity that has an interest in the subject matter of the hearing? If so, please list the name of the organization(s) or entities.

The typed answer is **"N/A."** The form doesn't say what counts as an interest.

On **June 25, 2025** Clark testified again, before the House committee on China. [That form](https://docs.house.gov/meetings/ZS/ZS00/20250625/118428/HHRG-119-ZS00-TTF-ClarkJ-20250625.pdf) has the same question with two answers, YES and NO. The answer is **NO**, and Clark signed it on June 20. SeedAI's page of June 11 still had Clark on the board. No paper found shows that SeedAI had anything to do with that hearing, and SeedAI's return for 2025 doesn't have the name.

In February 2024 Clark was the **secretary of SeedAI**, a nonprofit for AI policy, by its [tax returns](tables/seedai_board_by_returns.tsv). SeedAI had signed two letters to Congress for the program that Clark asked for at the first hearing.

## The program and the two letters

The first hearing was about the National AI Research Resource (NAIRR) among other things, by the [committee's own paper](https://docs.house.gov/meetings/SY/SY15/20240206/116790/HHRG-118-SY15-20240206-SD002.pdf). It's a public program that gives researchers computers, data and tools for AI. In the [written testimony](https://docs.house.gov/meetings/SY/SY15/20240206/116790/HHRG-118-SY15-Wstate-ClarkJ-20240206.pdf) Clark calls it "critical that the United States invests ambitiously in a National AI Research Resource" and says that Anthropic is "proud to have endorsed the CREATE AI Act," the bill for it.

| Day | Letter | To | Signers |
| --- | --- | --- | --- |
| July 19, 2023 | "Our organizations urge policymakers to authorize the National AI Research Resource (NAIRR) this Congress." | Lucas and Lofgren, chairman and ranking member of the House science committee, and Cantwell and Cruz of the Senate commerce committee | 14, SeedAI among them |
| November 15, 2023 | "We write to urge you to cosponsor H.R. 5077," the CREATE AI Act | "Dear Representative" | 13, SeedAI among them |

When the bill came into the Senate on July 28, 2023, its sponsors [named their backers](https://www.heinrich.senate.gov/newsroom/press-releases/heinrich-young-booker-rounds-introduce-bipartisan-bill-to-expand-access-to-artificial-intelligence-research), "Anthropic, NewMexico.AI, and SeedAI" among them, in one sentence.

Both letters stand in the [printed hearing](https://www.govinfo.gov/content/pkg/CHRG-118hhrg54724/pdf/CHRG-118hhrg54724.pdf), pages 196 to 199, handed in by Rep. Anna Eshoo. They are pictures there, so a search for the word SeedAI doesn't find them. Anthropic signed neither.

## The seat

| Return for | Jack Clark | Hours a week |
| --- | --- | ---: |
| 2021 | Secretary | 1 |
| 2022 | Secretary | 15 |
| 2023 | Secretary | 2 |
| 2024 | Secretary | 1 |
| 2025 | not on it | |

The seat was unpaid. SeedAI's [page of June 11, 2025](https://web.archive.org/web/20250611035756/https://www.seedai.org/about) has Clark first among its board members: "Jack is a co-founder at Anthropic, an AI safety and research company." On its [page of January 28, 2026](https://web.archive.org/web/20260128223907/https://www.seedai.org/about) the name is gone.

The [biography](https://docs.house.gov/meetings/SY/SY15/20240206/116790/HHRG-118-SY15-Bio-ClarkJ-20240206.pdf) for the committee names Stanford's AI Index, a working group of the OECD and the National AI Advisory Committee. It doesn't name SeedAI.

## The money

**Anthropic itself** stands on SeedAI's [list of 38 "current and past funding partners"](https://www.seedai.org/about), without a day or a sum. The list has other AI companies, too.

| Awarded | Sum | For |
| --- | ---: | --- |
| April 8, 2024 | $1,500,000 | senior operations staff, AI events and a "policy shop" to "handle inbound requests from policymakers" |
| March 24, 2025 | $1,610,178 | general support, with work on AI testing and evaluation |
| April 22, 2026 | $1,884,282 | general support |

The awards come from [Coefficient Giving](https://coefficientgiving.org/wp-content/uploads/Coefficient-Giving-Grants-Archive.csv), called Open Philanthropy until November 2025. Its [main funders](https://coefficientgiving.org/team/dustin-moskovitz/) are Dustin Moskovitz and Cari Tuna, and Moskovitz was among [Anthropic's first investors in May 2021](https://www.anthropic.com/news/anthropic-raises-124-million-to-build-more-reliable-general-ai-systems). The first award was paid by June 30, 2024, by the tax return of Moskovitz and Tuna's Good Ventures Foundation. The donor's text on the award doesn't name Clark. [Every day with its source](tables/the_days.tsv).

## What speaks against a big reading

1. **The box leaves out Anthropic, too,** which Clark helped to found and which stands in the box right above. That looks like a form filled in as routine, not like one name kept out on purpose.
2. **The form gives no meaning of "interest."** A nonprofit that signs a letter for public computers may not be what it asks for. Another witness of that day wrote "None."
3. **The seat was public.** It stood in SeedAI's returns and, in June 2025, on its own page, and Clark told the committee that Anthropic backs the bill.
4. **SeedAI isn't Anthropic's group.** Its page of today lists 38 current and past funders from industry, foundations and government, and it says that regulation "should grow from practice, not precede it."
5. **No paper found ties Clark to an award** or shows that Clark told SeedAI what to say about a bill.

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

The checker tests the four returns, the three awards and the days, and draws the card again in memory. Success ends with `count: PASS`. The addresses, dates and hashes of the papers are in [sources.tsv](sources.tsv).
