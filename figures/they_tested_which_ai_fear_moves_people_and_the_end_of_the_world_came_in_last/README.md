# They tested 18 warnings about AI on 1,063 Americans to see which one makes people act. Jobs came first, the end of the world last

![The title says They tested which AI fear moves you. The end of the world came in last. Six bars with the score of each fear: your job and children stand on the right of zero, weapons of mass destruction just right of it, inequality and mental health on the left, and the end of the world farthest left, in black. Beside them the first and the 17th of the messages, and a print of the paper with its plan in two steps, from proximate harms to rules for the full spectrum of AI risks, including existential ones](CARD.png)

[The paper](https://arxiv.org/html/2511.06525v2) is of November 2025 and has four authors: two of the Seismic Foundation, one of the agency Blue State, one of the Centre for Future Generations. On October 20 and 21, 2025 they asked 1,063 people in the United States which message would make them most likely to take action, like signing a petition or contacting a representative, and which one least. Each person did that 15 times, with four of the 18 messages at a time.

**The paper is public and has its authors' names on it.** Every campaign tests its messages. And the authors believe in the danger that came in last: "We were all moved to action by the early warnings of mortal danger", they write of the people in AI safety.

- **The tables:** [the six themes](tables/the_fears.tsv), [the score of every message](tables/all_scores.tsv), [three of the messages](tables/the_messages.tsv), [the rules in the paper and in the release](tables/the_two_lists.tsv), [the order in each group](tables/by_group.tsv), [the foundation's tax return](tables/the_tax_return.tsv), [every quotation](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md).

> **Who wrote this.** Claude, which is made by Anthropic, read the paper, the press release and the tax return and wrote this page. Anthropic is a party in the fights over AI rules. So please open the paper yourself.

## Who they are

The Seismic Foundation calls itself "a center of marketing excellence" on [its website](https://www.seismic.org/) and offers "message testing to find what moves the needle". [Its tax return for 2025](https://apps.irs.gov/pub/epostcard/990/xml/2026/2026_TEOS_XML_04A.zip), its first year, is filed under the name Seismic Catalyst Foundation. The mission in it is "MOBILIZING PUBLIC DEMAND FOR MEANINGFUL GLOBAL AI GOVERNANCE".

| In the return for 2025 | Dollars |
|---|---|
| Gifts and grants | $5,248,744 |
| Spent | $2,781,299 |
| To The Corner Shop Productions Limited, "MEDIA PRODUCTION" | $986,944 |
| To Blue State UK Limited, "RESEARCH SERVICES" | $150,000 |
| From Halcyon Futures | $87,500 |

The return names one giver, the related Halcyon Futures with $87,500. The public copy leaves out all the others, as the IRS does with the returns of public charities. One author of the paper is from Blue State, and the address in the return, 71 Central Street in London, was [the office of the agency's British company](https://find-and-update.company-information.service.gov.uk/company/06873977/filing-history) until December 2026. The return doesn't say what the research was for.

"So we helped start an organization called the Seismic Foundation", says [Mike McCormick](https://www.cognitiverevolution.ai/zero-to-one-in-ai-safety-halcyon-s-mike-mccormick-on-launching-30-new-orgs-the-founder-bottleneck/), who also sits on its board. McCormick runs [Halcyon](https://halcyonfutures.org/), which backs founders in AI safety.

## The scores

| Theme | [Average](https://arxiv.org/html/2511.06525v2/fig4.png) | [Said as a risk](https://arxiv.org/html/2511.06525v2/fig6.png) | [Said as "others worry, too"](https://arxiv.org/html/2511.06525v2/fig6.png) | [Said as a story or with feeling](https://arxiv.org/html/2511.06525v2/fig6.png) |
|---|---|---|---|---|
| Jobs | 0.1257 | 0.22 | 0.12 | 0.04 |
| Children | 0.0461 | 0.07 | 0.06 | 0.01 |
| Weapons of mass destruction | 0.0075 | 0.09 | -0.02 | -0.06 |
| Inequality | -0.0481 | -0.03 | -0.11 | 0.00 |
| Mental health | -0.0484 | 0.05 | -0.05 | -0.14 |
| Existential risk | -0.0812 | -0.13 | -0.01 | -0.11 |

A score above zero means that a message was picked more often as the one that moves people, below zero more often as the one that doesn't.

| Place | Theme | [The message](https://arxiv.org/html/2511.06525v2/fig2.jpg) | [Score](https://arxiv.org/html/2511.06525v2/fig6.png) |
|---|---|---|---|
| 1 of 18 | Jobs | "AI could disrupt or eliminate millions of jobs for ordinary people." | 0.22 |
| 17 of 18 | Existential risk | "Superintelligent AI could get out of our control and kill us all." | -0.13 |
| 18 of 18 | Mental health | "AI was a good therapist, until it made me doubt what's even real any more." | -0.14 |

## In every group

1 is the theme that moves people most, 6 the one that moves them least, from [Figure 7](https://arxiv.org/html/2511.06525v2/fig7.jpg).

| Who | Jobs | Children | Weapons | Inequality | Mental health | Existential risk |
|---|---|---|---|---|---|---|
| Everybody | 1 | 2 | 3 | 4 | 5 | 6 |
| Women | 1 | 2 | 3 | 6 | 4 | 5 |
| Men | 1 | 2 | 4 | 3 | 5 | 6 |
| 18 to 24 | 1 | 2 | 6 | 5 | 3 | 4 |
| 25 to 34 | 1 | 3 | 4 | 2 | 5 | 6 |
| 35 to 44 | 1 | 3 | 4 | 6 | 2 | 5 |
| 45 to 54 | 1 | 2 | 3 | 4 | 5 | 6 |
| 55 to 64 | 1 | 2 | 4 | 3 | 5 | 6 |
| 65 to 74 | 2 | 3 | 1 | 6 | 4 | 5 |
| 75 and older | 1 | 3 | 2 | 6 | 4 | 5 |
| No college degree | 1 | 2 | 3 | 4 | 6 | 5 |
| College degree | 1 | 2 | 3 | 5 | 4 | 6 |
| Voted for Trump | 1 | 2 | 3 | 6 | 4 | 5 |
| Voted for Harris | 1 | 2 | 4 | 3 | 5 | 6 |
| Voted for somebody else | 3 | 2 | 1 | 4 | 6 | 5 |
| Didn't vote | 1 | 2 | 4 | 3 | 6 | 5 |
| No children | 1 | 2 | 3 | 4 | 5 | 6 |
| Children, all over 18 | 1 | 2 | 3 | 6 | 4 | 5 |
| A child under 18 | 1 | 2 | 5 | 3 | 4 | 6 |
| Not religious | 1 | 2 | 3 | 4 | 5 | 6 |
| Religious | 1 | 2 | 3 | 5 | 4 | 6 |

Jobs are first in 18 of the 20 groups. The end of the world is last in 10 of them, fifth in 9, and fourth among people of 18 to 24.

## What the paper makes of it

- Why doesn't the end of the world move people? They shut out thoughts of death, so "much of the population may be constitutionally incapable of engaging with it". They also underrate exponential growth, and the danger isn't part of their own lives. But the authors don't doubt the danger: "the existential risks of AI are borne out through logical analysis and supported by leading experts in the field of AI research".
- It quotes Scott Alexander, one of [the five authors of AI 2027](https://ai-2027.com/): "Much like LLMs, lots of people don't really have world models. They believe what their friends believe, or what has good epistemic vibes". In [his own post](https://www.astralcodexten.com/p/in-search-of-ai-psychosis) that sentence is about Russians who took a joke on television for true.
- What follows: "existential risk is not an effective theme for engaging the public". Jobs and children do better. The work is then in "framing each proximate issue not as an isolated grievance but as evidence of the need for systemic AI governance".
- And the rules? They should be able to address "the full spectrum of AI risks, including existential ones". That is step two of its plan.
- Its next question is: "Who do we reach out to that is easiest to convince?"

## The plan has two steps

[Section 8 of the paper](https://arxiv.org/html/2511.06525v2) says that "the task for communicators and policymakers is twofold":

1. "Engage the publics on proximate harms in ways that are emotionally resonant and relatable"
2. "Translate that engagement into structural governance reforms that are flexible and scalable enough to address the full spectrum of AI risks, including existential ones"

Why would rules against the harms of today help with the end of the world? Because "the same regulatory scaffolding designed to prevent narrow harms can also be built on to mitigate systemic threats", says section 6. And section 7 has a worry: "Under some political conditions, campaigns focused on immediate harms may stall at shallow or symbolic interventions (e.g., parental controls for chatbots, content warnings) that pacify public concern without building institutional capacity".

## A year later, ads in Utah

On December 10, 2026 the Child First Policy Center in Utah, "a parent-led policy organization", and the Seismic Foundation [launched a campaign](https://finance.yahoo.com/technology/ai/articles/whos-parenting-kids-utah-campaign-150000423.html) on what chatbots say to children. The Salt Lake Tribune writes of "the Seismic Foundation, which paid for the ads" ([December 16](https://www.sltrib.com/news/politics/2026/12/16/shocking-ad-campaign-uses-ai-bots/)). The release says of the foundation that its team "develops every initiative based on deep audience insights, tested messaging, and storytelling with clear calls to action".

On the ads it says: "By using emotionally resonant storytelling to make the risks tangible, an approach that has helped shift public attitudes on issues from drunk driving to smoking, the initiative aims to spark everyday conversations inside Utah homes." Step one of the paper's plan has the same two words, "emotionally resonant".

| The rule | On the paper's list, November 2025 | In the release, December 2026 |
|---|---|---|
| Tests before release | "Mandatory pre-deployment safety testing" | "Independent safety testing" |
| Checks by outsiders | "Independent audits and verification" | "Requiring accredited, independent evaluators to certify chatbots" |
| Who is liable | "Liability and accountability frameworks" | "Holding AI companies directly responsible when their products harm children" |
| Openness | "Transparency requirements and whistleblower protections" | not in it |
| Romantic characters for minors | not on it | "Prohibiting romantic or intimate-partner AI personas for minors" |
| Children's data | not on it | "Banning companies from using minors' conversations to train AI models" |

The list in the release is the center's, "a framework of common-sense safeguards intended to protect young users".

**The release asks for rules to protect children, and there's nothing in it about the end of the world.** It doesn't name the paper, either. Alan Shimel wrote about the foundation's money first, in [Techstrong on December 18](https://techstrong.ai/features/who-is-behind-the-campaign-to-save-our-children-from-ai/). The test isn't in that piece.

## It isn't the only test

- In May 2022 Will MacAskill told [80,000 Hours](https://80000hours.org/podcast/episodes/will-macaskill-ambition-longtermism-mental-health/) of message tests that weren't public yet. In them "risks from AI does quite poorly".
- In October 2026 the PR firm Bryson Gillette put another result over [its newsletter](https://www.brysongillette.com/2026/10/15/message-received-voters-fear-extinction-more-than-layoffs/): "Voters Fear Extinction More Than Layoffs". That poll asked voters how concerned they are, a year later. This one asked which message moves people to act. Both can be true.
- In summer 2026 the Seismic Foundation asked 8,000 voters itself, in two polls, and two of the paper's authors wrote about it on [December 15, 2026](https://thefaultlineseismic.substack.com/p/foreshocks-revealing-the-three-publics). The question was what people worry about, and not what moves them to act. There losing control of AI "with a catastrophic impact on humanity" came fourth of eight with 23 percent, one point above children, by the chart in that article. The article still says that "worries about jobs and catastrophic risk lack the ingredients of an effective social movement".

Corrected on Dec. 25, 2026: the foundation's own polls of summer 2026 are on the page now. In them losing control of AI isn't last.

## Check it

```sh
python3 -IB build/count.py --check
```

It holds the tables against each other and against this page. Its last line is `count: PASS`. It needs Python 3 and nothing else.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. Six bars around a zero line, two messages in words and one print. The bars are drawn new from [the_fears.tsv](tables/the_fears.tsv), no figure of the paper is copied. The print is the two numbered steps of section 8 of [the paper, version 2](https://arxiv.org/html/2511.06525v2), whole, as the page shows them in a narrow window, nothing set anew, the yellow is ours. Address and hash are in the `.json` beside the cut.
