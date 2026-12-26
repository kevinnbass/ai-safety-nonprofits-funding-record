# The plan of the people behind AI 2027 would tax AI that tries to persuade people, with an agency that keeps persuasion at a target level. The paper beside it wants the government to look at tests for truth before an AI may grow

![A print of page 62 of the plan AI 2040 with the words on the tax and its rate. One small square for a dollar of AI persuasion and a thousand squares for the tax on it. In large words the target that an agency would aim for, and a print of side note 5 on how it might measure that. At the end a print of the two sentences on the government and the Constitution. Only AI would be taxed, good arguments should stay free, and it's a recommendation and not a bill](CARD.png)

[AI 2040](https://ai-2040.com/AI-2040.pdf) is a plan by the AI Futures Project, the group behind AI 2027. It came out in July 2026. Its Appendix O is about AIs that talk people into things, and Appendix Q is about how people find out what's true. [A paper beside the plan](https://ai-2040.com/supplements/ai-for-epistemics), "AI for Epistemics" by Eli Lifland, one of the plan's authors, says more on the second one. ("Eli Lifland did project management, helped edit the main scenario, and wrote several supplements.", [About](https://ai-2040.com/about)) This page has their ideas word for word.

**They want to protect people from being manipulated, by companies and by governments.** Good arguments are meant to stay free of the tax. Nothing here says that anybody has asked Congress for any of it.

- **The tables:** [the ideas](tables/the_ideas.tsv), [every quotation with its page](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md).

> **Who read it.** The plan and the paper were read by Claude, which is made by Anthropic. Claude is one of the AIs that such a tax and such tests would be about. So please open them yourself: [the PDF](https://ai-2040.com/AI-2040.pdf), pages 61 to 63 with the side notes, and [the paper](https://ai-2040.com/supplements/ai-for-epistemics).

## The ideas, in their own words

| Idea | Where | Words |
|---|---|---|
| a tax | page 62 | "Heavily tax AI persuasion. When AI labor is applied to an objective that effectively reduces to "get this person (or these people) to believe or do X," tax it heavily—at rates that keep the total persuasion optimization pressure applied to individuals not that far above today's levels, i.e., that make AI persuasion cost about as much as hiring human professionals. As AI labor gets cheaper, this requires increasingly high rates (perhaps well above 1000x)." |
| an agency with a target | page 62 | "Our current best guess is to delegate authority to an agency which adjusts the tax rate over time to roughly hit some target level of persuasion activity. While the agency also needs some measure of persuasion activity, cap-and-trade by default requires a precisely defined, fungible, tradeable unit of "persuasion," whereas the agency only needs a rough aggregate measure (and intuition/anecdotes might be acceptable) to adjust the rate over time." |
| an AI that answers every post | the paper | "AIs could also automatically generate counter-arguments to each post." |
| lie detectors for politicians | the paper | "Allow for politicians and other public figures to prove that they're telling the truth, via privacy-preserving auditing and potentially automated lie detection." |
| and for whom else | the paper | "This would be dual use, for example it could be used by those in power to purge dissidents. However, our best guess is that it's still good to develop, especially in the environment of Plan A where the world is set up well to ensure it's used as a check on those in power." |
| tests for truth before an AI may grow | the paper | "In Plan A, we recommend that the government pushes for AGI projects to do well on epistemic evaluations as part of decisions regarding whether they are able to scale their capabilities, similar to how they would use alignment and control evaluations." |
| the Constitution | the paper | "Figure out how to overhaul the government for the age of superintelligence. Plausibly the Constitution should be radically amended." |

## What they are afraid of

"Absent intervention, anyone could hire the equivalent of a large team of expert persuaders—tireless and coordinated—to work full-time on a single person." "Millions of AIs could be assigned to finding the best way to change one politician's mind on one issue."

## What would be taxed, and what wouldn't

"It's fine for AIs to get better at using valid arguments and evidence to convince people of things for the right reasons. That kind of persuasion is asymmetric: it works much better when the argument pushes towards the truth. What's concerning is symmetric persuasion—e.g., charisma, rapport, and exploiting psychological weaknesses—which works about as well regardless of whether the conclusion is true." On telling the two apart: "It's unclear how to classify, for the purposes of the tax, whether AI labor is being applied to persuasion/manipulation."

## What politicians would be expected to do

"We recommend that norms are established such that politicians are expected to submit to privacy-preserving auditing." That means: "People can ask you questions, and if you'd like, you can have an AI read through your private data, and report back an answer that preserves your privacy as much as possible while still answering the question." And: "You could refuse to have the AI answer any given question, but people could then judge you appropriately." The lie detector isn't for politicians alone. The paper also wants it because it "would dramatically increase ability to detect covert projects and significantly improve deal stability".

## What a test for truth is

The plan has it as the second of six ideas: "Create evaluations of AIs' epistemic virtue and incentivize AGI projects to make their AIs perform well on these evaluations." The paper gives examples: "For example, one could measure to what extent AIs figure out what's true rather than giving answers users want to hear, or how calibrated AIs' quantitative forecasts are."

## The prototype

One more idea of the paper: "Shared epistemic infrastructure, for example knowledge bases." It says: "Wikipedia is an obvious reference point". And it names one example: "See https://www.longtermwiki.com/organizations/anthropic for a prototype of an AI-generated knowledge base." On December 24, 2026 [that page](https://www.longtermwiki.com/organizations/anthropic) began with this line: "Longterm Wiki has not been actively maintained since May 2026. Some data is still updated occasionally, but please don't rely on this site being current or accurate."

## The Constitution

The sentence stands in a list near the end. The list begins with: "Some other ideas that we think are promising but haven't fleshed out as much as the above:" The paper doesn't say which part of the Constitution.

Corrected on Dec. 25, 2026: LIMITS.md said that the lie detector is meant for politicians and other public figures, and that they could refuse. The paper also wants it to find secret AI projects, and it speaks of refusing only with the look into private data.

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

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. Three prints, one square beside a thousand, and a few large words. The first two prints are from page 62 of [the PDF](https://ai-2040.com/AI-2040.pdf), the words stand at their places in the line. The dashed line stands for the words in between, the whole passage is quoted above on this page. The print of side note 5 is the end of its last sentence. The third is from [the paper](https://ai-2040.com/supplements/ai-for-epistemics), as the page shows it in a narrow window. The yellow is ours. Address and hash are in the `.json` beside each cut. The squares are the number in the plan's own words, 1,000 of them for one, and the plan says that the rate could be higher.
