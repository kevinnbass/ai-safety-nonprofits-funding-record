# "Kinda pretending to be" conservative: AI safety's problem with Republicans

![Title: ”Kinda pretending to be” conservative: AI safety's problem with Republicans. Panel 1, a sentence cut out of a post by AE Studio's people on LessWrong, November 15, 2024: ”This suggests we need more genuine conservatives (not just people who are kinda pretending to be) explaining these realities to lawmakers”. Panel 2, its survey: 6 of about 375 people called themselves conservative. One dot a person for the 329 published answers: 134 moderately progressive, 96 strongly progressive, 39 centrist, 30 something else, 24 libertarian, 4 moderately and 2 strongly conservative. Panel 3, two more passages: substantial government funding for ”neglected approaches”, and the footnote, ”it happens to be exactly what we are doing at AE Studio”. Foot: the post warns against ”feigning allegiance”, its authors call themselves ”conservative-leaning”, and people volunteered for the survey.](CARD.png)

**A second card, one point only:**

![AI firm: send Republicans real conservatives, not just "kinda pretending" ones](CARD__v2.png)

[That card in words](ALT__v2.txt). Draw it again: `python build/bigcard.py build/card_v2.json CARD__v2.png`.

An AI company told the AI safety movement whom to send to Republican lawmakers: "genuine conservatives (not just people who are kinda pretending to be)". It had asked about 375 people for their politics. Six called themselves conservative.

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [1000 px](preview1000.png) · [430 px](preview430.png) · [390 px](preview390.png)

## The post

The company is AE Studio, which does AI work for clients and research on AI safety. Its people wrote ["Making a conservative case for alignment"](https://www.lesswrong.com/posts/rfCEWuid7fXxz4Hpa/making-a-conservative-case-for-alignment) on the forum LessWrong on November 15, 2024. "Alignment" is their word for making AI do what people want. They had been "actively pitching to Republican lawmakers over the past months". The advice, the whole sentence:

> This suggests we need more genuine conservatives (not just people who are kinda pretending to be) explaining these realities to lawmakers, as we've found them quite capable of grasping complex technical concepts and being motivated to act in light of them despite their initial unfamiliarity.

Whom they had talked with, and how it went:

> Over recent months, we've built relationships with Republican policymakers and thinkers—notably including House AI task force representatives, senior congressional staffers, and influential think tank researchers. These discussions revealed significant receptivity to AGI risk concerns when we approached as authentically in-group.

Explaining the technology, they write, "consistently led to "oh shit, this seems like a big deal" moments".

## What lawmakers should do

The post speaks of "lawmakers’ receptivity to a Manhattan Project-scale public/private effort on AI safety". It says: "When they asked how to actually solve the challenge of aligning AGI, this emerged as our clearest tangible directive." And on money:

> We think substantial government funding should be directed toward ambitious set of neglected approaches to alignment.

Footnote 3 says who does that kind of work:

> Initially, we felt disinclined to advocate in DC for neglected approaches because it happens to be exactly what we are doing at AE Studio. However, we received feedback to be more direct about it, and we're glad we did

[Every quotation, with its document, day and address](tables/quotations.tsv).

## The survey

The company published [the survey](https://www.lesswrong.com/posts/XTdByFM6cmgB3taEN/key-takeaways-from-our-ea-and-alignment-research-surveys) on May 3, 2024. "Approximately 250 EAs and 125 alignment researchers." EA stands for effective altruism, a movement that wants to do the most good with money and work. On politics it says:

> While there appear to be a negligible number of self-identified conservatives in either community (n=4 in alignment, n=2 in EA), there do appear to be a diversity of other political views at play in both samples

The company also published [the answers themselves](https://github.com/agencyenterprise/alignment-survey-dashboard). We counted all of them:

| How would you describe your political orientation? | AI safety researchers | Effective altruists | Together | Percent |
| --- | ---: | ---: | ---: | ---: |
| Moderately progressive | 49 | 85 | 134 | 40.7% |
| Strongly progressive | 18 | 78 | 96 | 29.2% |
| Centrist | 23 | 16 | 39 | 11.9% |
| Something else, in their own words | 19 | 11 | 30 | 9.1% |
| Libertarian | 9 | 15 | 24 | 7.3% |
| Moderately conservative | 3 | 1 | 4 | 1.2% |
| Strongly conservative | 1 | 1 | 2 | 0.6% |
| All answers | 122 | 207 | 329 | 100.0% |

[The same as a table](tables/political_views.tsv). The rule: one row of the company's two files is one person. Whoever picked one of the six ready answers is counted there. Everybody else, 30 people, wrote something in their own words. The four lines at the top of each file that hold settings and no answers are left out. The percentages are the same as in the company's own chart in the post.

**Two numbers for one survey.** The company writes of about 375 people. The answers that it published are 329, and its own chart fits 329. The six conservatives are the same in both.

## What speaks against a big reading

1. **The post warns against faking it.** "Others looking to engage with Republican policymakers should focus on building authentic relationships around shared values rather than pursuing immediate policy commitments or feigning allegiance." The advice is to send real conservatives.
2. **The authors lean conservative themselves.** They write of "while maintaining credibility as conservative-leaning voices who understand the importance of American leadership".
3. **The survey asked volunteers.** "We recruited virtually all of these participants by simply posting on LW and the EA Forum". That isn't a fair sample of the movement.
4. **Most of the people asked are effective altruists, and most of those don't work on AI safety.** 139 of the 207 effective altruists in the published answers said that they hadn't really engaged with AI safety or weren't really familiar with it. [All their answers to that question](tables/effective_altruists_and_ai_safety.tsv). Among the 122 AI safety researchers alone, four called themselves conservative.
5. **The post names nobody who pretended.** It doesn't say whom it means, either.
6. **It says openly that the company does this work.** At first they didn't want to push for it in Washington for that reason. And the post says that many organizations should do such work.
7. **It isn't a call for strict rules.** The post wants to "channel American ingenuity toward solving core alignment problems rather than imposing restrictive regulations".
8. **It's one post by one company.** It doesn't speak for the movement.

## What this page does not show

[The limits, one by one](LIMITS.md).

## Check it

Open the post and search it for "kinda pretending". With Python 3.11 or later and [Pillow](build/requirements.txt), from this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. The program draws the card again and compares every pixel. With the saved documents, `--papers FOLDER` finds every quotation and counts all answers again. [Addresses, days and file hashes](sources.tsv). The three passages on the card are cut out of the saved post, drawn in a browser with the site's own type. The marks are ours.
