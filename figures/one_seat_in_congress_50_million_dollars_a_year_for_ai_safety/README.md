# One seat in Congress: $50 million a year for AI safety.

![Three sums drawn to one scale: $85,000 more on the first day raises the candidate’s chance to win by one point, $1.5 million is what named givers gave Bores that day, $50 million is what Eric Neyman expected for AI safety research each year if Bores won. Below, four marked passages of the blog post: $85,000 for one point, $1 billion in the budget, a big AI law when people become more scared of AI, $50 million a year. At the foot the chance to win, 5 percent before the effort and 30 percent after it. Bores lost in June 2026.](CARD.png)

**A second card, one point only:**

![Researcher's guess: One House seat brings AI safety $50 million a year](CARD__v2.png)

[That card in words](ALT__v2.txt). Draw it again: `python build/bigcard.py build/card_v2.json CARD__v2.png`.

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

On October 20, 2025 New York Assemblymember Alex Bores announced a run for Congress in Manhattan. The same day Eric Neyman, an AI alignment researcher, [asked the readers of a blog to give](https://ericneyman.blog/2025/10/20/consider-donating-to-alex-bores-author-of-the-raise-act/). The post is "Written in my personal capacity". It works out what a gift does, and what the seat could bring.

| Step | The words |
| --- | --- |
| The gift | "My best guess is that a marginal $85,000 donated on Monday, October 20th raises his chances of winning by 1%." |
| The budget | One way a member can help is "influencing big spending bills on the margin, to direct more government money toward AI safety." "A representative whose first priority is AI safety could plausibly cause a line item allocating $1 billion to AI safety to be included in the budget." |
| The sum | "I think the expected amount of counterfactual funding for AI x-risk focused technical safety work is quite large: on the order of $50 million/year if Bores is elected" |
| The donors | "The billionaires have it covered. I think a lot of the low-hanging fruit of funding the best technical AI safety agendas has been picked." The new grants "won’t be as good as the marginal technical AI safety grants funded by members of this community, but would still be pretty good." |
| The law | "While we are not currently in a political environment in which major AI safety legislation can pass, this could easily change, either because people become more scared of AI, or because we get a presidential administration that is more favorable to AI regulation (e.g. in 2029)." |
| Later | If elected to the House, Bores had a 4% chance of becoming "Cabinet-level official" one day and a 0.2% chance of becoming president, by the same post. |

[The three sums with their words](tables/the_sums.tsv) · [the chance to win](tables/the_odds.tsv)

## What came of it

That day named givers gave Bores $1,478,472, by [the campaign’s own report](https://docquery.fec.gov/dcdev/posted/1958064.fec). People from the AI safety world gave $488,340 of it, [a third](tables/first_day.tsv). [How that day was counted](https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/what_one_more_vote_and_a_better_future_cost_by_the_ai_safety_donors_advisers).

Bores [lost the primary](https://gizmodo.com/ai-super-pacs-first-major-target-loses-new-york-congressional-primary-2000776808) in June 2026. On June 26 Neyman [wrote on LessWrong](https://www.lesswrong.com/posts/aCQe8FQJXBtfkESoR/vaniver-s-shortform?commentId=wBXHKepJDM2sWc7wn), after a reader asked if the money had burned a bridge to the winner: "I think that raising Alex’s a priori win probability from 5% to 30% was dramatically larger (like, by more than a factor of 100) than the bridge-burning effect". In October 2025 he had put the chance at 20%. He doesn’t say how the two fit together.

On December 23, 2026 he published ["For most US AI safety donors, I recommend political giving"](https://www.lesswrong.com/posts/5Z5TeCBkaxeAa2p3v/for-most-us-ai-safety-donors-i-recommend-political-giving). A footnote says of the posts of 2025: "at a high level, I stand by those posts." He "would revise some numbers up" and "others down (e.g., how large of an effect a newly elected Democratic AI safety champion would have on Congress, in part because I’ve updated toward shorter timelines)." The same post says: "My new organization, Citizens for Safe AI, advises its members on political giving."

Two days after the post on Bores, Neyman [wrote](https://ericneyman.blog/2025/10/22/consider-donating-to-ai-safety-champion-scott-wiener/) of Scott Wiener’s run in San Francisco: "today I’m doing the exact same thing for Scott Wiener". The $50 million isn’t in that post. Wiener [won the seat](https://www.ktvu.com/news/scott-wiener-defeats-connie-chan-californias-district-11-race) in November 2026.

## What Bores proposed

In 2026 Bores put out a plan for federal AI policy. By [one description of it](https://blackeconomicdevelopment.com/ai-policy-economic-policy-data-labor-ownership/) it "proposes funding the Center for AI Standards and Innovation within NIST", the government’s own AI testing center. In April Bores proposed an "AI dividend". Part of that money would go to government capacity to "govern AI safely and fund independent oversight", in the words of the plan’s memo [as Axios printed them](https://yro.slashdot.org/story/26/04/20/204204/former-palantir-employee-running-for-congress-unveils-ai-dividend-plan). It would come from a tax on AI use and from shares in AI companies. Neither page has a sum for safety research. That’s what others wrote on the two plans, not the plans themselves.

## The word that isn’t there

The blog post runs to about 8,500 words. "Government money" stands in it once, "taxpayer" never.

## What speaks against a big reading

1. **It’s one person’s guess.** The $50 million is an expected value "on the order of", the $1 billion is "could plausibly".
2. **Nothing was hidden.** The post is public, with its own doubts in it: "you shouldn’t trust my numbers very much".
3. **He makes no claim that a seat has a price.** A footnote says: "I’m not making any claim like ‘giving the Bores campaign $8.5 million will make him win the election’."
4. **More money for safety research was one reason of several.** He also liked the candidate’s law, honesty and work on democracy.
5. **Fear is one of two ways to a law in the post,** and he didn’t ask anybody to spread it.
6. **Today he’d put the effect of one new member lower.**

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. [Addresses, dates and file hashes](sources.tsv). The marks on the four passages are ours.
