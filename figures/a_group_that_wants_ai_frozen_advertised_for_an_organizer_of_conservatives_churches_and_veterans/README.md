# They want new AI frozen. First they need conservatives, churches and veterans.

![Title: They want new AI frozen. First they need conservatives, churches and veterans. The pay: $60,000 to $90,000 a year. Two sentences cut out of the ad of the group Humans in Control for New Hampshire or Iowa. The first: "We are especially interested in candidates who know how to organize in conservative, faith-based, veterans, parent, rural, or politically mixed communities." The second: "There is no existing volunteer base or local infrastructure in your state." Below, a map with the six states of its "sharpest focus": New Hampshire, Iowa and South Carolina in the strong color, Nevada, Michigan and Virginia in the light one. Beside it two passages of its page for Iowa, on farms and on churches and veterans groups, and its first demand, a freeze of the frontier of AI until there are real safety rules.](CARD.png)

Humans in Control, a group that wants the development of the most advanced AI frozen until there are real safety rules, [advertised for a State Organizer](https://www.aisafetycareers.com/jobs/370b3a8a-bd6b-42fa-9d43-43b9ebf1eb63) in New Hampshire or Iowa, at $60,000 to $90,000 a year. The ad has been on a board for AI safety jobs since June 21, 2026. Whom the group wanted, word for word:

> We are especially interested in candidates who know how to organize in conservative, faith-based, veterans, parent, rural, or politically mixed communities.

And what it had in the two states:

> This is a build-from-zero role. There is no existing volunteer base or local infrastructure in your state.

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

[Every quotation, with the group, the document, its address, the exact words and the day](tables/quotations.tsv)

## Why Iowa and New Hampshire

The group [introduced itself on LessWrong](https://www.lesswrong.com/posts/bs4ayLuE5aAhnBArL/announcing-humans-in-control-cross-partisan-grassroots), a forum for people who worry about AI, on September 4, 2026:

> We are building in states likely to vote early in the 2028 presidential primaries, alongside a national distributed program.

It speaks there of "prioritizing early-primary states where even modest organizing can get outsized attention". And what it is for:

> Our near-term goal is to increase the likelihood that the winner of the 2028 presidential election takes meaningful executive action on AI safeguards in early 2029.

[Its strategy](https://humansincontrol.org/strategy) names six states:

> Our sharpest focus is on New Hampshire, Iowa, Nevada, South Carolina, Michigan, and Virginia – states with strong traditions of direct voter-to-politician contact and outsized political influence.

What the documents show for each of them ([table](tables/six_states.tsv)):

| State | What the documents show |
| --- | --- |
| Iowa | named in the ad of June 2026; now on the team page: Iowa State Director |
| New Hampshire | named in the ad of June 2026 |
| South Carolina | ad open on December 30, 2026 |
| Nevada | on the team page: Nevada State Director |
| Michigan | named on the strategy page only |
| Virginia | named on the strategy page only |

## What it tells Iowa, and what it wants

[Its page for Iowa](https://humansincontrol.org/state/iowa) speaks to farmers about tractors and the data that they collect:

> Every one of these fights comes down to one question: who controls the technology that runs your farm?

The same page offers to "Host a screening":

> For your church, co-op, county fair booth, or veterans group.

[The first of its three demands](https://humansincontrol.org/demands/):

> Freeze the Frontier of AI development – starting now, until there are real safety rules.

And right below it:

> The AI you already use, and AI for medicine and science, keeps going.

The page for Iowa doesn't have the word "freeze". The demand is on the group's page of demands.

## South Carolina is next

[The ad for South Carolina](https://humansincontrol.org/careers/state-director-sc) was open on December 30, 2026, at the same pay:

> There is no existing volunteer base or local infrastructure in South Carolina.

> We are especially interested in candidates who know how to organize in and across political ideologies/parties, faith-based communities, parent and student communities, and rural/exurban areas.

How often the words are in the two ads, from "About the role" to the pay ([table](tables/two_ads_of_the_group.tsv)):

| Word | New Hampshire or Iowa, June 2026 | South Carolina, December 2026 |
| --- | ---: | ---: |
| conservative | 2 | 0 |
| faith | 3 | 3 |
| veteran | 4 | 1 |
| parent | 4 | 4 |
| rural | 2 | 2 |
| worker | 2 | 2 |
| student | 0 | 3 |
| progressive | 0 | 0 |
| union | 0 | 0 |

## What was counted

We opened 56 ads of AI safety groups and their neighbors whole on December 30, 2026. One of them was on two job boards, so they are 55 different ads. The rule: the words in the text of the ad, capital letters or not. For "faith" and "veterans" the sentences on equal chances for applicants are left out. "Faith" also counts inside longer words and in "good faith".

| Words | Ads |
| --- | ---: |
| conservative | 7 |
| faith | 13 |
| veterans | 7 |
| rural | 3 |
| existing volunteer base | 2 |
| zebra quartz (made up, as a control) | 0 |

The two ads with "existing volunteer base" are both by Humans in Control. [The count, with the names of the ads](tables/words_in_the_56_ads.tsv) · [All 56 ads, with group, title, day and address](tables/all_56_ads.tsv)

## What speaks against a big reading

1. **The group says all of it in the open and organizes left, right and center.** Its strategy is on its website: "That's why we organize left, right, and center." The ad asks for the "Ability to build trust across political and demographic lines".
2. **"No existing volunteer base" is about those two states in June 2026.** It isn't about the country. By November the group counted [62 events in 32 states](https://realitycheckhq.org/) for its AI Reality Check, and in September it wrote that it "has begun forming volunteer teams". [Its team page](https://humansincontrol.org/about/team/) now lists a state director for Iowa and one for Nevada.
3. **The ad names workers, too, and the newer ad for South Carolina no longer has the word conservative.** That one speaks of "political ideologies/parties", of students and of rural areas.
4. **Every campaign hires organizers before it has volunteers.** That is what an organizer is for.
5. **The freeze has an end and a limit.** The demand goes on: "until there are real safety rules". It is about the newest and most powerful AI. "The AI you already use, and AI for medicine and science, keeps going."
6. **The head of the group came after the ad.** The co-founder of the climate group 350 took over on August 10, 2026. The ad is from June.

## Check it

Open the ad and the group's pages. If one is gone, the words above are what it said on December 30, 2026. For the card and the tables: Python 3.11 or later and [Pillow](build/requirements.txt), from this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved documents, `--papers FOLDER` finds every quotation in its document and counts the 56 ads and the two ads of the group again. [Addresses, days and file hashes](sources.tsv). The passages on the card are cut out of the saved pages, drawn in a browser; the marks are ours. The outlines of the states are the US Census Bureau's, made simpler.
