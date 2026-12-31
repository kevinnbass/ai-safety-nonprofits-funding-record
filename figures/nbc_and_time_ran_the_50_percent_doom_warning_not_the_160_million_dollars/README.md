# NBC and TIME ran the 50% doom warning, not the $160 million.

![One donor on top, Coefficient Giving, with two bands of money. $160 million goes to Resolution, a new AI safety group that Geoffrey Irving leads. $22.1 million goes to the Tarbell Center, whose list of past fellows has NBC’s writer and one of TIME’s three. Below, what readers got: Irving’s old jobs and the 50 percent. A table shows that none of five reports with Irving in them names the money.](CARD.png)

**A second card, one point only:**

![NBC and TIME ran the 50% doom warning, not the $160 million](CARD__v2.png)

[That card in words](ALT__v2.txt). Draw it again: `python build/bigcard.py build/card_v2.json CARD__v2.png`.

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

On September 10, 2026 Geoffrey Irving [wrote on X](https://x.com/geoffreyirving/status/2097933949200978397): "I think we have a ~50% chance of all dying as a result of superintelligence, mostly due to actions in the next few to 10 years." NBC News quoted it the same day. TIME had the 50% on September 15. Both told their readers which jobs Irving used to have. **Neither said that Irving now leads a group with a $160 million grant, or who gives the money.**

**Nothing here says that a donor asked for these stories, or that their writers knew of the grant.** The grant was public. Irving had announced it in July.

## What the two stories say about Irving

| Story | On Irving | On the odds | The new group | The money |
| --- | --- | --- | --- | --- |
| [NBC News, in AOL’s copy](https://www.aol.com/articles/two-ai-researchers-leave-anthropic-223324000.html), September 10 | "who was the chief scientist at the United Kingdom’s AI Security Institute and served stints at Google and OpenAI" | Irving’s own sentence from X | no | no |
| [TIME](https://time.com/article/2026/09/15/ai-anthropic-researcher-quits-coxon-slowdown/), September 15 | "a former senior alignment researcher at OpenAI and DeepMind and former chief scientist of the U.K. AI Security Institute" | "a 50% chance of human extinction in the coming decade" | no | no |

We searched both texts whole for Resolution, its older name Sequent, Coefficient Giving, Open Philanthropy, Moskovitz, Tarbell and 160. None of them is there. We looked at [three more reports with Irving in them](tables/who_told_you_what.tsv), too: Brit Brief, Reuters and Vox. Reuters names the group. None names the money.

## What was public by then

| Day | Who | Words |
| --- | --- | --- |
| July 6 | [Irving on Bluesky](https://bsky.app/profile/girving.bsky.social/post/3mpyblvfeqc2r) | "Resolution has a $160M grant from Coefficient Giving: $108M unconditional, with a further $52M conditional on hiring and compute needs." |
| July 7 | [Resolution](https://resolution.org/post/funding) | "Coefficient Giving will be our sole funder to start" |
| September 9 | [Coefficient Giving](https://coefficientgiving.substack.com/p/were-urgently-scaling-our-work-on) | "we recently approved $160 million for Resolution, our largest ever AI safety grant" |

Resolution’s page says that it was formerly Timaeus Research, Inc. OpenAI added [$10 million in credits](https://resolution.org/post/openai-api-credits) on August 31. All days with their words: [the days](tables/the_days.tsv).

## The same donor and the two newsrooms

Coefficient Giving’s [main funders](https://coefficientgiving.org/team/dustin-moskovitz/) are Dustin Moskovitz and Cari Tuna. It has awarded the Tarbell Center for AI Journalism [$22,101,930 in four awards](tables/awards_to_the_tarbell_center.tsv), $16,810,000 of it on February 11, 2026. The center puts reporters into newsrooms to cover AI for nine months. Its [list of past fellows](https://www.tarbellcenter.org/fellows), as saved on November 24, 2026, has [the writer of the NBC story and one of the three writers of the TIME story](tables/the_two_reporters.tsv). TIME hired its writer in February 2025, and that writer says: "Tarbell doesn’t fund me now." The center [says](https://www.tarbellcenter.org/about): "Our donors have no editorial control over the work of Tarbell, our fellows, or our grantees."

## Telling readers takes one line

TIME did it for itself, in the same story: "Salesforce, where TIME owner Marc Benioff is CEO, is an investor in Anthropic and Cohere. TIME has a licensing and technology agreement with OpenAI."

Vox did it in [its report of October 27](https://tech.yahoo.com/ai/claude/articles/anthropic-could-just-stop-103200085.html), one of the five: its section Future Perfect is "funded in part by the BEMC Foundation, whose major funder was also an early investor in Anthropic", and adds that the foundation has no editorial input.

The podcast [80,000 Hours](https://80000hours.org/podcast/episodes/max-nadeau-project-tailwind-technical-ai-grants/) published a talk with an employee of Coefficient Giving on September 17. It was recorded on August 18, before the warning, and doesn’t have the 50%. Its page names the $160 million and adds: "Disclosure: Coefficient Giving is 80,000 Hours’s largest donor, though we haven’t received funding directly from Max’s team."

## What speaks against a big reading

1. **Irving made the grant public,** and so did the group and the donor.
2. **The number is older than the grant.** [Brit Brief](https://britbrief.co.uk/tech/ai/ex-uk-ai-chief-scientist-warns-of-50-extinction-risk.html) quotes Irving: "a few years ago converged on '10-90%, but I don’t feel calibrated within that range'", and "the honest move was just to take the mean".
3. **NBC’s story is about two other researchers.** Irving has one paragraph in it.
4. **TIME hired its writer in February 2025,** a year and a half before the story.
5. **Brit Brief left the money out, too,** and this page shows no tie there.
6. **$52 million of the $160 million has conditions.**

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. [Addresses, dates and file hashes](sources.tsv).
