# Small donations help an AI group "convey to lawmakers that their work is widely supported", says a guide for donors. The same guide says that such donations aren't publicly disclosed

![The title says, why send a small check to a group that lobbies for AI laws? To show lawmakers that its work is widely supported. A print of a guide for donors of December 24, 2026: small donations from individuals are valuable to SAIP, as it helps them convey to lawmakers that their work is widely supported. Three bars on one scale: $520,000 from one fund in 2025, $255,000 to its lobbying firm in Sacramento since April 2025, and a thousand dollars, which is a hairline, with the guide's words that for less than that the group might be the top recommendation. At the bottom the guide's sentence that such donations are not publicly disclosed](CARD.png)

The guide came out on [LessWrong](https://www.lesswrong.com/posts/actouvW98B3heB3qv/non-political-ai-safety-donation-recommendations), a forum for people who worry about AI, on December 24, 2026. It's by Eric Neyman, who writes: "I advise donors on political and 501(c)(4) giving." It's about where to give for AI safety if you don't want to give to politicians. The group is the Secure AI Project (SAIP).

## The two sentences

- **What small donations are good for:** "Small donations from individuals are valuable to SAIP, as it helps them convey to lawmakers that their work is widely supported."
- **Who can see them:** "Donations to both 501(c)(3)s and 501(c)(4)s are not publicly disclosed."

**The guide isn't by the group.** The group itself hasn't said that its small donors are for that, as far as we know.

## It isn't mainly about the money

The guide has its groups in order. The Secure AI Project comes second: "I ended up putting them below AIPN because they're in a better funding situation (further into diminishing marginal returns)." (AIPN is the AI Policy Network, the first one on the list.) But for small donors: "(If you're giving under $1k, SAIP might be my top recommendation!)"

What the group has, from two registers of others:

| What | How much | Where it stands |
|---|---:|---|
| Paid to its lobbying firm in Sacramento, April 2025 to September 2026 | $255,000 | six reports of Capitol Connection in [the state's export](https://campaignfinance.cdn.sos.ca.gov/dbwebexport.zip), see [the table](tables/lobbying.tsv) |
| From one fund that hands out money of Jaan Tallinn, for 2025 | $520,000 | [Survival and Flourishing Fund](https://survivalandflourishing.fund/2025/recommendations) |

- **How we read the fund's page:** it recommended $383,000 for the group and had already awarded it a grant of $520,000 before that. "If the Speculation Grant amount was higher than the S-Process recommendation, it subsumed the S-Process recommendation, so only the Speculation Grant amount is meant to be granted."
- **It was paid out.** The fund prints what went out above its recommendations: "($0.59M) In excess of recommendations; already distributed through Speculation Grants". We added up the whole list. Its 88 recommendations are $34,334,950. Seven grants are above theirs, together $589,911, and the $137,000 of this group is one of the seven.
- **Tallinn led Anthropic's first big funding round:** "The Series A round was led by Jaan Tallinn, technology investor and co-founder of Skype." ([Anthropic](https://www.anthropic.com/news/anthropic-raises-124-million-to-build-more-reliable-general-ai-systems), May 2021)

## What the group does

- **It was a sponsor of California's AI law, SB 53:** "The bill is sponsored by Encode Justice, Secure AI Project, and Economic Security California Action" ([Assembly](https://apcp.assembly.ca.gov/system/files/2025-07/sb-53-wiener-apcp-analysis_0.pdf))
- **The guide says of it:** "SAIP has been advising the sponsors of California's AB 1 and SB 27 on drafting the bills." And that they "have helped pass a number of frontier AI regulations, such as SB 53 in California, the RAISE Act in New York, and SB 315 in Illinois".

More on the group stands on [our page about its job board](../the_sponsor_of_californias_ai_law_looks_for_the_people_who_enforce_it).

## What speaks for it

- **A small donation from a real person is real support.** Campaigns talk about their small donors, too.
- **The polls.** The head of the group said on December 21, 2026: "So if you look at polls of support for these kinds of measures, you're looking at 75%, 80%, 85% support on both sides of the aisle in every state where we've run a poll." ([80,000 Hours](https://80000hours.org/podcast/episodes/nick-beckstead-california-ai-regulation/), printed text). We haven't seen these polls.
- **It says openly that the donations aren't like those to a charity:** "Please note, as we are a 501(c)(4), contributions or gifts to us are not tax deductible." ([how to donate](https://secureaiproject.org/donate/)) And on its money: "Our work is funded by individual donors and nonprofit institutions who believe in our mission. We do not accept corporate funding or funds from foreign governments." ([about the group](https://secureaiproject.org/about/))
- **A group like this doesn't have to name its donors.**
- **There are other reasons for the guide:** "This post is for anyone who don't want to make political donations, whether that's because you're not a U.S. citizens/permanent resident, have a sensitive job, or are concerned about privacy."

- **The tables:** [the lobbying firm's reports](tables/lobbying.tsv), [every quotation](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md).

> **Who wrote this.** Claude, which is made by Anthropic, read the papers and wrote this page. Please read them yourself, every address is here.

## Check it

```sh
python3 -IB build/count.py --check
```

It holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources and adds up the lobbying and the fund's list again (it needs `pdftotext`).

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The three bars are drawn on one scale, 2,740 dots for the longest, so a thousand dollars are five dots wide. The program adds the lobbying up out of [lobbying.tsv](tables/lobbying.tsv) and refuses if a report is missing. The three prints are whole sentences of the guide as a browser shows them, with our yellow on a few words. The `.json` beside each has its source, its hash and its place.
