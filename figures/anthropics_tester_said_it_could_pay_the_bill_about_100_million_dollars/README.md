# Anthropic’s tester said it could pay. The bill: about $100 million.

![Four bars to one scale. METR spent $13.3 million in all of 2025, had $21.4 million in net assets at the end of 2025, and raised commitments of about $71 million in six months to August 2026. The longest bar is about $100 million in free AI for one investigation at Anthropic, at public list prices. Below, METR on October 14, 2026, we can afford to pay for any free tokens we receive, and on December 22, used tokens on the order of $100M. At the foot, a proposed stock exchange rule asks for the fees paid to the evaluator, here $0.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

METR is one of the groups that test how dangerous the big AI models are. It takes no money from AI companies, and "Companies such as Anthropic, OpenAI, and xAI have [provided access and tokens](https://metr.org/risk-assessment/) for our evaluations, research, and engineering."

| Day | METR’s words |
| --- | --- |
| October 14, 2026 | "Though we accept a large amount of free model access, we ensure that we can afford to pay for any free tokens we receive without materially affecting our operations." ([Our approach to risk assessment](https://metr.org/blog/2026-10-14-our-approach-to-risk-assessment/)) |
| December 22, 2026 | "We were given a very large inference budget, and used tokens on the order of $100M at public API prices during our investigation." ([Report on Anthropic](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/)) |

A team of METR’s was inside Anthropic from September 28 to December 11, 2026. The sentence of October came out in the third week. Other METR staff had been at it since the summer: "From August 12 to October 29, 2026, METR staff performed a high-access evaluation at Anthropic", says [a report of November 5](https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/), with free tokens, too. Its checklist has this: "Note also that METR’s work with nonpublic models and use of free tokens incentivize a cordial relationship with AI companies." Further down the report says "roughly $100M at public API prices".

## METR’s own rule on free computing

| Version | The words |
| --- | --- |
| [1.0, last update August 28, 2026](https://metr.org/coi-policy-v1-0.pdf) | "Use of free compute credits is acceptable." |
| [1.1, for projects from October 9, 2026](https://metr.org/coi-policy-v1-1.pdf) | "Use of free compute credits can be acceptable so long as we could afford to entirely lose them without it materially affecting our operations." |

METR "applied version 1.1" when it selected the team for Anthropic, its report says. The policy asks if METR could do without the free computing. The sentence of October 14 asks if METR could pay for it. The policy’s own list of changes has "Clarity improvements" and no line on free computing.

## What METR has

- **$13,267,251** spent in all of 2025, by its [tax return](https://gt990datalake-rawdata.s3.amazonaws.com/EfileData/XmlFiles/202613159349303791_public.xml).
- **$21,381,516** in net assets at the end of 2025, by the same return. The return also names $2,752,428 in donated services and use of facilities, outside the total, and doesn’t say what they were.
- **"Around $71 million"** in commitments raised in six months, by its [update of August 14, 2026](https://metr.org/blog/2026-08-14-funding-update/).

[The four sums with their words](tables/the_sums.tsv)

## The rule that would show $0

On November 19, 2026 the Long-Term Stock Exchange [filed a proposed rule](https://www.federalregister.gov/documents/full_text/text/2026/12/07/2026-24702.txt) with the SEC for AI companies that join a voluntary segment. An outside evaluator would examine them each fiscal year. The company would publish "the fees paid to the Evaluator" and those fees "as a percentage of the Evaluator’s total revenues". The exchange says that these lines let investors "verify whether the Evaluator is truly independent or economically captured".

METR "did not request or receive compensation for this assessment", its report says. For work like this both lines would read zero. The company would also publish "the core terms of its engagement" with the evaluator, and has to commit to "fully completing and funding the Evaluator’s work". The rule text, pages 145 to 153 of [the filing](https://longtermstockexchange.com/regulation/rule-filings/), has [no word on computing, tokens or inference](tables/words_in_the_rule.tsv).

## What speaks against a big reading

1. **METR published the $100M itself,** in the first lines of its report.
2. **A list price isn’t a cost.** What the tokens cost Anthropic isn’t public, and a large customer can pay less than the list price. METR’s sentence of October doesn’t say at which price it could pay.
3. **METR turns money down.** It says that it has "declined offers of funding when an AI company would have influence over us".
4. **A tester needs computing.** METR read "over 100 million transcripts" with it.
5. **The exchange’s rule is a proposal,** joining would be voluntary, and METR’s work wasn’t done under it.

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the filing and `pdftotext`, `--papers FOLDER` counts the words of the rule again. [Addresses, dates and file hashes](sources.tsv). The marks on the three passages are ours.
