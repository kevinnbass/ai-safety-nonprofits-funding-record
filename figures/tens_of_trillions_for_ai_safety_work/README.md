# The plan of the people behind AI 2027 wants "tens of trillions of dollars" for AI safety work, and "very strong compensation" for work that shows more danger. More openness by the funders it doesn't want to push

![A print of page 72 of the plan AI 2040 with the sentence on the money for safety work. A long bar with an open end for that sum, and on the same scale a shorter one for the $7.4 trillion that Washington spent in all of fiscal 2026. A print of the sentence in the plan's notes on work that shows more danger, under the line that prizes could go to work that lowers or measures the risk. At the end the plan's answer on more openness by the funders. It's a recommendation and not a bill, and the page doesn't say if the money is for one year or for all of them](CARD.png)

[AI 2040](https://ai-2040.com/AI-2040.pdf) is a plan and a story by the AI Futures Project, the group behind AI 2027. It came out in July 2026. Its Appendix Z, on page 72, is about paying for safety work: "We want to heavily incentivize high-quality safety research (both financially and by ensuring doing this work is desirable/high status)." And how much: "The total amount of funding should be very large, as in, tens of trillions of dollars by the mid-2030s." The appendix links to [a page of notes](https://docs.google.com/document/d/1sR-O1saeB-LPUz2WIpc3BfnjJDzCNUgfShAayp-ApE8/edit), with more on who should be paid for what. This page has both, sentence by sentence, with sums to compare.

**In the plan's story there is much more money by then, and the authors see the danger of bad incentives themselves.** Both stand below in their own words. Nothing here says that anybody has asked for this money.

- **The tables:** [the sums](tables/the_sums.tsv), [the rules for the money](tables/the_rules.tsv), [every quotation with its page](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md).

> **Who read it.** The plan and the notes were read by Claude, which is made by Anthropic, an AI company. So please open them yourself: [the PDF](https://ai-2040.com/AI-2040.pdf), page 72 with side notes 4 and 5, and [the notes](https://docs.google.com/document/d/1sR-O1saeB-LPUz2WIpc3BfnjJDzCNUgfShAayp-ApE8/edit), also [as a PDF](https://docs.google.com/document/d/1sR-O1saeB-LPUz2WIpc3BfnjJDzCNUgfShAayp-ApE8/export?format=pdf).

## The sums

| What | Dollars |
|---|---:|
| safety work by the mid-2030s, in the plan | "tens of trillions" |
| taken in by the U.S. government in 2034, in the plan's story | $180 trillion |
| spent by the U.S. government in fiscal 2026, in fact | $7.4 trillion |
| protection against pandemics and new weapons, a year, in the plan's story | about $1 trillion |
| 5 million safety researchers for a year, by the notes | $0.75 trillion |

"Tens of trillions" is at least 20 trillion. That is more than twice what the federal government spent in all of fiscal 2026, by [the Treasury's statement](https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/mts/mts_table_1?filter=record_date:eq:2026-09-30&page%5Bsize%5D=100). In the plan's story the money comes out of a much bigger economy: "In 2034, when the AIs and robots will be even more capable and valuable, the permits generate $180T." In the same story the world spends this on protection against pandemics and new weapons: "So governments, nonprofits, and private actors apply some of their new wealth to hardening the world against these threats: on the order of $1T/year, or 0.2% of the world economy."

The number of researchers in the plan's own chart: 1,200 in 2027 (page 2). The notes do the math for more: "Funding 5 million safety researchers with an average salary of $150k per year would only cost $0.75 trillion, which is highly affordable, especially towards the end of the deal."

## The rules for the money

| Question | Page | In their own words |
|---|---:|---|
| Who decides? | 72 | "It might help if most funding decisions are made by people who spend (or used to spend) much of their time doing direct safety work rather than by dedicated grantmakers." |
| And public money? | 72 | "Public money could be allocated across funders based on the safety field's views about which have the best track record and expertise." |
| What gets paid very well? | the notes | "As part of this, work that demonstrates that proceeding with AI is much more dangerous than we otherwise would have thought should receive very strong compensation." |
| Do the AI companies have to show their research? | 10 | "Make almost all AI research fully visible to the public." |
| Do the funders have to explain themselves? | 72 | "You might hope that transparency by funders would help with this, but it seems unclear to us if increased transparency or legibility about funding decisions would be helpful, and by default we wouldn't recommend pushing for this. Some narrower types of transparency could be robustly good." |

The notes call themselves rough: "This document contains some rough notes based on some initial thinking on this topic." On money from the AI companies they say: "Industry funding for safety work could distort epistemics among safety researchers, so it's important there are other reliable funders and that third-party risk assessors use other funding."

## The danger, in their own words

"If funders have poor judgment, worse safety work might end up better funded, incentivizing researchers to do that work. In the extreme, these incentives could massively corrupt the epistemics of the field. Unfortunately, we're not aware of great institutional mechanisms for solving this (other than generally trying to use reasonable funding models)."

## Their own group

"Our funding comes primarily from the Survival and Flourishing Fund and a major individual donor, along with other smaller charitable donations and grants." ([AI Futures Project, "About"](https://www.aifutures.org/about)) The big donor isn't named there.

Corrected on Dec. 26, 2026: the card promised a pool of prizes for work that lowers the risk. The plan's notes only say that there could be one, and another for work that helps to understand how big the risk is.

## Check it

```sh
python3 -IB build/count.py --check
```

It holds every table against this page and every quotation against the table. Its last line is `count: PASS`. It needs Python 3 and nothing else.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. Two prints, two bars and one large quotation. The first print is from page 72 of [the PDF](https://ai-2040.com/AI-2040.pdf), the second from page 1 of [the notes as a PDF](https://docs.google.com/document/d/1sR-O1saeB-LPUz2WIpc3BfnjJDzCNUgfShAayp-ApE8/export?format=pdf). Each is one whole sentence, the words stand at their places in the line. The yellow is ours. Address and hash are in the `.json` beside each cut. The bars stand on one scale and come from [the sums](tables/the_sums.tsv). The upper one is drawn for 20 trillion, the least that the plan's words can mean, and its end is open. The large quotation at the end is from side note 5 on page 72, which stands whole in the table above.
