# Utah had two AI bills in 2026. One said what a chatbot may not do with a child. The billboards were for the other one

![The title says One bill said what a chatbot may not do with a child. The billboards were for the other one. Two columns. H.B. 438, the chatbot bill, forbids a chatbot to give a child sexual material or to encourage it to drink or take drugs, have sex, harm itself or break the law. Under H.B. 286, the billboards' bill, stands the word nothing. The House passed the first one 68 to 1, and the second never got a floor vote. The White House didn't have a problem with the first one, says Utah's governor, and called the second an unfixable bill. Below is one printed line of H.B. 286, in which a covered risk is a catastrophic risk or a child safety risk](CARD.png)

In the winter of 2026 Representative Doug Fiefia, a Republican, had two bills on AI in Utah's legislature. [H.B. 438](https://le.utah.gov/Session/2026/bills/introduced/HB0438S01.pdf) was on companion chatbots, the ones that act like a relationship, and on the children who use them. [H.B. 286](https://le.utah.gov/Session/2026/bills/introduced/HB0286S01.pdf) was on the biggest AI models. The White House wrote against H.B. 286, and then a parents' group in Utah answered with billboards. [Mashable](https://me.mashable.com/tech-industry/79156/ads-turn-chatbot-transcripts-with-kids-into-alarming-videos) writes that it:

> put up digital billboards pointedly asking the administration's AI czar, David Sacks, to "stay away" from the state's transparency bills.

[Axios](https://ifstudies.org/in-the-news/utah-billboards-call-out-david-sacks-over-ai-bill) in February: "Supporters of a Utah AI transparency bill are escalating their fight with the White House, taking it public with digital billboards in downtown Salt Lake City aimed at Trump AI adviser David Sacks."

**H.B. 286 had something for children, too.** The companies would have had to publish a plan for the protection of children and keep to it. The group behind the billboards, the Child First Policy Center, spoke for both bills. And the White House had written against one of them only.

- **The tables:** [the two bills side by side](tables/the_two_bills.tsv), [which lines are on what](tables/the_lines.tsv), [the words of California's law](tables/the_shared_words.tsv), [every vote](tables/the_votes.tsv), [every quotation](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md).

> **Who wrote this.** Claude, which is made by Anthropic, read both bills and wrote this page. Anthropic is one of the companies that H.B. 286 was written for. So please open the bills yourself.

## The two bills side by side

The numbers are the line numbers in the two prints.

| | [H.B. 438](https://le.utah.gov/Session/2026/bills/introduced/HB0438S01.pdf), as the House passed it | Lines | [H.B. 286](https://le.utah.gov/Session/2026/bills/introduced/HB0286S01.pdf) | Lines |
|---|---|---|---|---|
| **Which chatbots** | "companion chatbots", the ones that act like a relationship, of any company | 446 to 455 | chatbots with 1,000,000 users a month, run by a company that takes in $500 million a year and trained one of the biggest models itself | 94 to 98, 121 to 135, 180 |
| **What the chatbot may not do with a child** | give it sexual material; encourage it to use drugs, alcohol or tobacco, to "engage in sexual conduct", to "engage in self-harm" or to "engage in illegal conduct" | 510 to 519 | nothing | - |
| **What it has to tell a child** | every hour, that it isn't human and that it's time for a break | 496 to 501 | nothing | - |
| **The child's data** | no selling, no ads aimed at the child without a parent's consent | 520 to 526 | nothing | - |
| **What the company has to write down** | a report to the state every year | 554 to 560 | a plan against catastrophes, a plan for the protection of children, a summary of the risks, a report on every incident | 145 to 148, 180 to 183 |
| **What a catastrophe is** | - | - | "the death or serious bodily injury of more than 50 individuals", or more than $1,000,000,000 in damage | 60 to 62 |
| **The highest fine for one violation** | $2,500 | 571 to 572 | $1,000,000 the first time, then $3,000,000 | 293 to 294 |

"That's it. No content mandates, no government pre-approval, no micromanaging algorithms." So said Representative Fiefia of H.B. 286 before the committee on January 27, 2026 ([the Transparency Coalition](https://www.transparencycoalition.ai/news/tcai-bill-guide-utahs-hb-286-the-ai-transparency-act), a group that campaigns for AI rules).

## One line with both in it

H.B. 286 has two plans, "Public safety plan for catastrophic risks" and "Child protection plan". Line 99 puts the two together:

> "Covered risk" means a catastrophic risk or a child safety risk.

A catastrophic risk is one of a "catastrophic loss" by a chemical, biological, radiological, or nuclear weapon, by a cyberattack or a crime that an AI commits without a human watching, or by a model "evading control of the frontier developer or user." (lines 60 to 72). By [the lines of the print](tables/the_lines.tsv) there's more on catastrophes alone (95) than on children alone (58). Most of the bill, 234 lines of 387, is on both or on neither.

## The words of California's law

California's AI law is SB 53, signed on September 29, 2025, four months before H.B. 286. The two bills of Utah were laid over it, every run of five words in a row, from "Be it enacted" to the end. As a control the same was done with [SB 243](https://leginfo.legislature.ca.gov/faces/billNavClient.xhtml?bill_id=202520260SB243), California's own law on companion chatbots.

| Bill | Laid over | Runs of five words | Of them the same | Longest run, in words |
|---|---|---|---|---|
| H.B. 286 | SB 53, the largest AI models | 3,911 | 870 | 41 |
| H.B. 438 | SB 53, the largest AI models | 5,476 | 21 | 9 |
| H.B. 286 | SB 243, companion chatbots | 3,911 | 52 | 15 |
| H.B. 438 | SB 243, companion chatbots | 5,476 | 79 | 14 |

H.B. 286 repeats whole sentences of [SB 53](https://leginfo.legislature.ca.gov/faces/billNavClient.xhtml?bill_id=202520260SB53). H.B. 438 has none of them, its longest run is a stock phrase of lawyers. The start of one sentence, first in H.B. 286, then in SB 53:

> "Catastrophic risk" means a foreseeable and material risk that a frontier developer's development, storage, use, or deployment of a frontier model will materially contribute to a catastrophic loss

> "Catastrophic risk" means a foreseeable and material risk that a frontier developer's development, storage, use, or deployment of a frontier model will materially contribute to the death of, or serious injury to, more than 50 people

Anthropic endorsed SB 53 on September 8, 2025: "Anthropic is endorsing SB 53" ([Anthropic](https://www.anthropic.com/news/anthropic-is-endorsing-sb-53)). And its chief executive, Dario Amodei, wrote on [December 6, 2026](https://x.com/DarioAmodei/status/2129813875638100084): "And indeed passing SB 53 allowed us to then advance bills that were stronger than SB 53 in FL, TN, UT, LA, and MA." UT is Utah. The post names no bill in Utah. Shared words don't say who sent them: other states' bills repeat SB 53 as well, and nobody from Anthropic stands in the [minutes](https://le.utah.gov/interim/2026/html/00000663.htm) on H.B. 286. The Secure AI Project does: "Rep. Fiefia presented the bill with assistance of Joseph Gordon-Levitt, actor and activist, and Scott Wisor, Policy Director, Secure AI Project."

## What the White House and the speaker said

- The [memo](https://npr.brightspotcdn.com/ec/0f/705bb8ed45d99cda638364fea73f/ut-hb286-opposition-white-house.pdf) of February 12, 2026 on H.B. 286, all of it: "We are categorically opposed to Utah HB 286 and view it as an unfixable bill that goes against the Administration's AI Agenda."
- On H.B. 438 the White House "didn't have a problem with" it, said Governor Spencer Cox on the last night of the session ([the Salt Lake Tribune](https://www.sltrib.com/news/politics/2026/04/01/artificial-intelligence-white/)).
- Mike Schultz, the Republican speaker of the House, on H.B. 286: it "went well beyond protecting kids" ([Deseret News](https://www.deseret.com/politics/2026/03/03/trump-white-house-pressures-utah-lawmakers-to-back-off-ai-transparency-law-as-parents-call-for-state-regulations/)). And on H.B. 438: "the bill we're going to move forward with for sure." ([Deseret News](https://www.deseret.com/politics/2026/02/17/utah-legislature-responds-to-trump-administration-letter-targeting-state-regulations-for-artificial-intelligence/))

## The votes

| Bill | Day | Where | Result |
|---|---|---|---|
| H.B. 286 | 2026-01-27 | House committee | 8 to 0, two absent |
| H.B. 438 | 2026-02-12 | House committee | 8 to 1, one absent |
| H.B. 438 | 2026-02-20 | House | 68 to 1, six absent |
| H.B. 438 | 2026-03-02 | Senate committee | 5 to 1, two absent |
| H.B. 438 | 2026-03-05 | Senate | 12 to 15, two absent |
| H.B. 286 | 2026-03-06 | House | no vote on the floor, struck |
| H.B. 438 | 2026-03-06 | House | struck |

The two records: [H.B. 286](https://le.utah.gov/data/2026GS/HB0286.json), [H.B. 438](https://le.utah.gov/data/2026GS/HB0438.json). In the Senate H.B. 438 was replaced twice, by its second and by its fifth version, and [the last version](https://le.utah.gov/Session/2026/bills/introduced/HB0438S05.pdf) was put in 15 minutes before the vote. It needed 15 of 29. In the Senate committee "several AI industry representatives spoke against the bill", says [the Tribune](https://www.sltrib.com/news/politics/2026/04/01/artificial-intelligence-white/).

## Who stood where

- H.B. 286: "Elizabeth Jenkins, advisor, Child First Policy Center, spoke in favor of the bill." ([minutes](https://le.utah.gov/interim/2026/html/00000663.htm) of January 27, 2026)
- H.B. 438: a representative of the same center "testified in support of a Utah bill that would have introduced additional safeguards for users of AI companion chatbots." ([Newsweek](https://www.newsweek.com/ai-chatbots-kids-dystopian-ad-child-safety-regulation-12828953))

## What comes next

Fiefia sits in the state's Senate from 2027 on. [The Financial Times](https://www.tovima.com/financial-times/the-people-who-really-write-the-rules-on-ai/) writes that Fiefia plans for the next session:

> a package of "pro-family" AI bills, governing the use of chatbots by minors, addressing catastrophic risk and even regulating the use of artificial intelligence in children's toys.

Corrected on Dec. 25, 2026: the page said that Dario Amodei's post names no bill. It names California's, but none in Utah.

## Check it

```sh
python3 -IB build/count.py --check
```

It holds the tables against this page. Its last line is `count: PASS`. It needs Python 3 and nothing else.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. Two bills side by side, H.B. 438 light and H.B. 286 dark, with three rows and one print. The five things on the left are lines 510 to 519 of H.B. 438 in short words, the votes are in [the_votes.tsv](tables/the_votes.tsv). The print is line 99 of [H.B. 286](https://le.utah.gov/Session/2026/bills/introduced/HB0286S01.pdf), page 4 of the PDF, nothing set anew, the underline is the bill's own and the yellow is ours. The PDF names the font Times and doesn't carry it, so the letters are our computer's own Times. Address and hash are in the `.json` beside the cut.
