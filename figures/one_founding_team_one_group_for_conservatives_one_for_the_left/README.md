# One founding team. One group for conservatives. One for the left.

## The card with the post, Dec. 30, 2026

![One loan. One founding team. Two groups: right and left.](card_dec30/CARD.png)

Humans First began with a loan from the Center for AI Safety. The sum of the loan isn't given. The lender took in $26,589,799 in gifts from 2022 to 2024, by its own tax returns: $1,398,698, $15,594,432 and $9,596,669. On April 17, 2026 the founding team announced a split: Humans First for conservatives, a new group for the left. A job ad says it: "We are the left-of-center arm, spun out of the same founding team."

- [card_dec30/EVIDENCE.tsv](card_dec30/EVIDENCE.tsv): every word and number on this card, the exact words of its source, the address and the place.
- [card_dec30/tables/money.tsv](card_dec30/tables/money.tsv): every sum on the card, with the line of the tax return or the ad
- [card_dec30/tables/strings.tsv](card_dec30/tables/strings.tsv): every sentence on the card and the words behind it

**What stands against it**

- The split was public, and Humans First names its lender on its own website.
- The lender's tax returns don't say whose gifts went into the loan, and no source on this page says that the lender pays the new group.
- The gifts of 2022 are counted after a refund: the first return had $6,658,500, the return for 2024 takes off $5,259,802.
- Humans First's chair says that the loan is being repaid, and that no money comes from Open Philanthropy.
- Four of the five jobs are six-month contracts. The pay is what the ads offer, at a yearly rate.

**Sources of this card**

- Center for AI Safety, tax return for 2024: https://projects.propublica.org/nonprofits/full_text/202503219349323615/IRS990
- Center for AI Safety, tax return for 2023: https://projects.propublica.org/nonprofits/full_text/202511609349300741/IRS990
- Humans First, "Our History": https://humansfirst.com/about
- The job ads, Transformer, Fox News and the San Francisco Standard: in the column "address" of the tables

**Make it again.** `draw.py` reads the two tables in card_dec30/tables; `check.py` holds every number against the saved pages.

The earlier card of this page stays below as `CARD.png`.

![Five panels. The paragraph of a job ad with its last two sentences marked. A line that starts as one group and splits into two on April 17, 2026. The same opening in two wordings. Three demands side by side, and what only Humans First wants. Who paid.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

Humans First is a group against "Big AI", as it calls the large AI companies. It started for both sides of politics. On April 17, 2026 it turned into a group for conservatives only, with Amy Kremer as chair. Kremer is an early leader of the Tea Party movement and had led the group’s conservative side.

Two weeks later a group without a name advertised for organizers. Its job ads say:

> We exist because Humans First — the bipartisan organization that opened this fight — concluded that the fastest path to federal legislation runs through two grassroots organizations pushing for similar policy goals: one organizing conservatives, one organizing progressives and liberals. Humans First is now the conservative arm. We are the left-of-center arm, spun out of the same founding team.

The ads open their case with the same words as Kremer’s news release. For each of their three core demands there is something close on the site of Humans First. The biggest difference is the AI race, which Humans First wants America to win.

## The four ads

The paragraph above, the opening and the demands are word for word the same in all four. All four were still online on December 29, 2026.

All four send applicants to a mailbox at humansfirst.com, two weeks after the split was announced. That may be a leftover from the start.

| Job | Posted | Pay a year |
| --- | --- | ---: |
| [Lead organizer, Michigan](https://jobs.arena.run/jobs/michigan-lead-organizer-rectr2lr-env9-xsc-wm/) | 2026-05-01 | $120,000 |
| [Organizer, Michigan](https://jobs.arena.run/jobs/michigan-organizer-rec6q2o7e1-qv-zc-wz-u/) | 2026-05-01 | $90,000 |
| [Organizer, New York](https://jobs.arena.run/jobs/new-york-organizer-recqq-im-wx-ob-9-yrgbv/) | 2026-05-01 | $90,000 |
| [Organizer, Virginia](https://jobs.arena.run/jobs/virginia-organizer-rec2c-uh-czo-81-kcfja/) | 2026-05-01 | $90,000 |

A fifth ad, for the new group’s director, tells the same in other words. [All four with their passages](tables/the_four_ads.tsv)

## The same opening, worded for each side

**For conservatives.** [Amy Kremer in the release of April 17, 2026](https://humansfirst.com/press/amy-kremer-to-chair-humans-first):

> We are at a critical crossroads in the fight to protect American children, American workers, American consumers and American values. The same Big Tech billionaires who deplatformed President Trump and who silenced anyone who questioned the COVID narrative, now want the unfettered ability to develop dangerous Artificial Intelligence technology.

**For the left.** [The job ads of May 1, 2026](https://jobs.arena.run/jobs/michigan-lead-organizer-rectr2lr-env9-xsc-wm/):

> We are at a critical crossroads in the fight to protect American workers, American families, American consumers, and the communities we call home. The same Big Tech billionaires and corporations who have spent the last decade concentrating wealth, gutting labor protections, and turning public discourse into an attention-economy slot machine now want unfettered control over an even more powerful technology that will reshape every corner of American life.

[Both as a table](tables/the_same_opening.tsv). On the card every run of two or more words that stands in both is marked, and single words of nine letters or more.

## The three demands

| Subject | The left group’s job ads | Humans First’s site |
| --- | --- | --- |
| Freedom | "Defend the essential freedoms of Americans – life, liberty, and the pursuit of happiness – from harmful impacts of AI." | ["Protect American liberty and national security from AI threats"](https://humansfirst.com/policies/america-first-ai-policy) |
| The economy | "Ensure the economy works for all Americans, not just Big AI and tech billionaires." | ["Direct the gains of AI leadership to American workers."](https://humansfirst.com/policies/america-first-ai-policy) |
| Superintelligent AI | "Don't put our humanity at risk: no development of superintelligent AI at home or abroad or replacement of humans." | ["A red-line on the development of vastly superhuman AI. Prohibit its development at home and abroad"](https://humansfirst.com/policies/america-first-ai-policy) |
| Superintelligent AI | "Don't put our humanity at risk: no development of superintelligent AI at home or abroad or replacement of humans." | ["Our vision is of a future where AI serves human flourishing, not replaces us."](https://humansfirst.com/about) |

The ads call these "Our core demands for politicians". We picked the passages beside them, by subject. Freedom is the loosest of the three, because the line of Humans First is about "national security", too. Superintelligence is the closest. The ads are of May 1, 2026, and the site was read on December 29, 2026. [As a table](tables/three_demands.tsv)

**What only Humans First asks for.** None of this is in the five ads:

| Subject | Humans First’s site |
| --- | --- |
| The AI race | ["America can and must win the AI Race, but we also need to make sure Americans win as well."](https://humansfirst.com/policies/america-first-ai-policy) |
| China | ["Tighten export controls on high-end chips and other critical AI technologies to China and other adversaries"](https://humansfirst.com/policies/america-first-ai-policy) |
| Voting | ["Require photo ID"](https://humansfirst.com/policies/america-first-ai-policy) |
| Jobs | ["a pause on H-1B visas"](https://humansfirst.com/policies/america-first-ai-policy) |
| Cameras | ["Terminate federal use of Flock and similar camera networks."](https://humansfirst.com/policies/america-first-ai-policy) |
| State laws | ["Oppose federal preemption of state AI laws."](https://humansfirst.com/policies/america-first-ai-policy) |

[As a table](tables/only_humans_first.tsv). Its policy page has more that the ads don’t name as a demand: testing for extreme risks, reports of incidents, liability, the protection of children, limits on censorship by AI, rights to a person’s name and likeness.

## From one group to two

| Day | Side | What | The words | Where |
| --- | --- | --- | --- | --- |
| 2025-12-30 | one group | The earliest ad we found looks for a coalition lead for the left | "Position: Coalition Lead (Left)" | [paper](https://www.jobsthatareleft.org/p/humans-first-coalition-lead-left) |
| 2026-02-19 | one group | Its site calls it nonpartisan | "a nonpartisan social movement" | Internet Archive, humansfirst.com, capture 20260219143615 |
| 2026-03-17 | one group | Town hall in New York. Its list of "Big AI" has Anthropic on it | "a list of 11 companies including Palantir, Anthropic, OpenAI, and X" | [paper](https://spitfirenews.com/p/humans-first-ai-advocacy-steve-bannon) |
| 2026-03-18 | one group | David Sacks shares a critical article, and Elon Musk calls it "troubling". Joe Allen, a senior fellow of the group, rejects it | "The article claimed Humans First was set up to lure in conservative supporters by people with strong links to Effective Altruism" | [paper](https://www.yahoo.com/news/articles/maga-leftists-unite-push-back-193306378.html) |
| 2026-04-17 | conservatives | Amy Kremer becomes chair of Humans First | "Humans First will focus solely on organizing conservatives" | [paper](https://humansfirst.com/press/amy-kremer-to-chair-humans-first) |
| 2026-04-17 | conservatives | Kremer on the split | "I wish my friends on the left the best of luck in their efforts, but we conservatives know first-hand just how dangerous Big Tech can be to our movement and our values, which is why Humans First will focus solely on organizing conservatives." | [paper](https://humansfirst.com/press/amy-kremer-to-chair-humans-first) |
| 2026-04-17 | left | The others are to get their own group | "The former non-conservative team members will spin out into their own organization" | [paper](https://humansfirst.com/press/amy-kremer-to-chair-humans-first) |
| 2026-05-01 | left | The new group looks for organizers | "We are the left-of-center arm, spun out of the same founding team." | [paper](https://jobs.arena.run/jobs/michigan-lead-organizer-rectr2lr-env9-xsc-wm/) |
| 2026-06-03 | left | Last day to apply as its director, $250,000 to $300,000 | "They are now the conservative arm, and we are building the left-of-center movement" | [paper](https://jobs.johotalent.com/companies/summer-search-2/jobs/78112133-new-grassroots-ai-org-executive-director) |
| 2026-08-13 | conservatives | Transformer on the criticism from the right | "seems to have played a significant role in leading Humans First to rebrand in April as a purely conservative organization chaired by Kremer" | [paper](https://www.transformernews.ai/p/the-jan-6-organizer-getting-conservatives-angry-about-ai) |
| 2026-08-13 | conservatives | Transformer on how Kremer and others tell the split | "Kremer and others involved paint the split as a practical decision." | [paper](https://www.transformernews.ai/p/the-jan-6-organizer-getting-conservatives-angry-about-ai) |
| 2026-11-18 | the lender | The Center for AI Safety organizes a public statement against Anthropic | "Anthropic “not a safe AI company”" | [paper](https://thenextweb.com/news/misanthropic-statement-anthropic-not-safe-ai-company-cais-ipo) |
| 2026-12-29 | conservatives | Humans First on its own history | "The conservative wing of the organization then took over" | [paper](https://humansfirst.com/about) |

[As a table](tables/from_one_group_to_two.tsv). December 29, 2026 is the day we read Humans First’s own history.

## Who paid

| Group | Question | The words | Where |
| --- | --- | --- | --- |
| Humans First | Who paid at the start | "with an initial loan from the Center for AI Safety" | [paper](https://humansfirst.com/about) |
| Humans First | What else the lender did | "Humans First had been incubated by the Center for AI Safety" | [paper](https://www.yahoo.com/news/articles/maga-leftists-unite-push-back-193306378.html) |
| Humans First | What the lender’s managing director and a colleague did in January 2026 | "incorporated in California what would become Humans First" | [paper](https://www.transformernews.ai/p/the-jan-6-organizer-getting-conservatives-angry-about-ai) |
| Humans First | To be paid back | "an initial loan that would be paid back after the group raised donations" | [paper](https://www.yahoo.com/news/articles/maga-leftists-unite-push-back-193306378.html) |
| Humans First | Paid back by August 13, 2026? | "Humans First has not yet repaid its loan to CAIS and plans to accelerate fundraising efforts to repay it over the next several months." | [paper](https://www.transformernews.ai/p/the-jan-6-organizer-getting-conservatives-angry-about-ai) |
| Humans First | How much | "She declined to state how much the loan is for." | [paper](https://www.transformernews.ai/p/the-jan-6-organizer-getting-conservatives-angry-about-ai) |
| Humans First | Who pays, as Kremer told it in October 2026 | "who believe in AI safety and who want guardrails put around this technology" | [paper](https://sfstandard.com/2026/10/06/flag-wrapped-anti-ai-bus-sf-conservative-group-drove/) |
| The new group | Who pays | "real funding, serious backers" | [paper](https://jobs.johotalent.com/companies/summer-search-2/jobs/78112133-new-grassroots-ai-org-executive-director) |
| The new group | Who pays | "We are well-funded" | [paper](https://jobs.arena.run/jobs/michigan-lead-organizer-rectr2lr-env9-xsc-wm/) |

[As a table](tables/who_paid.tsv)

## What speaks against a big reading

1. **Humans First doesn’t hide where it began.** Its own site says that it launched "originally as a cross-partisan coalition, with an initial loan from the Center for AI Safety".
2. **Humans First itself has told the split in two ways:** as a practical split in April and August, as a takeover on its site in December 2026. In its release Kremer wished "my friends on the left the best of luck in their efforts", but said that Humans First "will focus solely on organizing conservatives". Transformer wrote in August that "Kremer and others involved paint the split as a practical decision". The site says: "it became clear to the conservatives in the organization that a different approach was required. The conservative wing of the organization then took over".
3. **The split was public.** Humans First announced it in its release of April 17, 2026, and Transformer reported on it on August 13, 2026 and mentioned a job posting. The words quoted from the ads are those of the people who left Humans First, not of Humans First.
4. **There is a plain reason for two groups.** Kremer told Transformer: "you have to be respected and trusted by the people in the movement". Many causes have a group on each side.
5. **The goals aren’t all the same.** Humans First also says "America can and must win the AI Race", and it asks for photo ID for voting and a pause on H-1B visas. The ads have none of it. The three demands are broad, and many people could sign them.
6. **The ads are from May.** They show what the new group said while it was hiring. It may have changed since.
7. **None of this ties either group to Anthropic.** In March 2026 Anthropic was on Humans First’s list of "Big AI" companies whose money politicians should refuse. On November 18, 2026 the Center for AI Safety, the lender, organized a public statement that calls Anthropic "not a safe AI company". There is a thread the other way, too: Transformer writes that Open Philanthropy, now called Coefficient Giving, had given the center more than $10.5 million as of early 2024, and that its backer also invested in Anthropic. The donor’s last grant to the center on its list is of October 2023, more than two years before Humans First: [an "exit grant"](https://www.openphilanthropy.org/grants/center-for-ai-safety-exit-grant-october-2023/) for "approximately one year of operational support". Transformer says that Coefficient Giving is its own main funder.

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved papers, `--papers FOLDER` finds every quotation in its paper. [Addresses, days and file hashes](sources.tsv). The paragraph on the card is set in our type; the marks are ours.
