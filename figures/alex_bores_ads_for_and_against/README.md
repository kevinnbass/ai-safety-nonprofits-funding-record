# On the day Alex Bores wrote that Silicon Valley was spending $10 million against his campaign, super PACs had spent $14.7 million for it and $8.2 million against it

![Two lines from December 2025 to the primary of June 23, 2026: what super PACs had spent on ads against Alex Bores, up to $8.2 million, and for Bores, up to $21.1 million. The second line crosses the first on May 2. Two days are marked: February 27, when Bores said that the other side had "20 times more", and June 16, when The Nation printed the article](CARD.png)

Alex Bores sponsored the RAISE Act, New York's law on AI safety, and ran in the Democratic primary of June 23, 2026 for the House seat of the 12th district in Manhattan. On June 16 The Nation printed an article by Bores with the title "Silicon Valley Is Spending $10 Million Against My Campaign" ([The Nation](https://www.thenation.com/article/politics/alex-bores-super-pac-money-ai/)). It names the super PAC on the other side, Leading the Future. It does not mention the super PACs that were spending for Bores, and by that day they had spent more.

**This is a count of ads and dates. Bores did not run these groups, and nothing here says that Bores hid them.** A day later Bores spoke of that side to the Associated Press.

- **The tables:** [every ad, 226 lines](tables/every_ad.tsv), [day by day](tables/day_by_day.tsv), [the same count by two rules](tables/counted_twice.tsv), [who gave to three of the groups](tables/gifts_to_three_groups.tsv), [the money for and against the other candidates](tables/the_other_candidates.tsv), [the 16 reports, with addresses](tables/reports.tsv), [the certified votes](tables/votes.tsv), [every passage quoted](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What it does not show:** see [LIMITS.md](LIMITS.md).

## The two sides

| Super PAC | | Dollars | Who paid it |
| --- | --- | ---: | --- |
| Jobs and Democracy PAC | for Bores | 15,034,048 | 98 percent of what it was given came from Public First Action, which Anthropic funds, and a super PAC of the same group ([every gift](../where_jobs_and_democracy_pac_got_its_money/)) |
| Think Big | against Bores | 8,155,898 | the arm of Leading the Future for Democrats |
| You Can Push Back | for Bores | 3,338,530 | Chris Larsen of Ripple, $4,514,412, all but $1,500 of what it was given |
| Dream NYC | for Bores | 2,482,688 | the largest gift is $1,150,000 from a group named Elevate America, the person who gave the most is Daniel Ziegler, a researcher at Anthropic, $740,000 |
| Guardrails Alliance | for Bores | 284,975 | 27 people and 5 groups |
| **All for Bores** | | **21,140,241** | |
| **All against Bores** | | **8,155,898** | |

That is 2.6 dollars for Bores for each dollar against.

## $562 a vote

| | |
| --- | ---: |
| Super PAC money for Bores, in dollars | 21,140,241 |
| Votes for Bores | 37,637 |
| **Dollars for each of these votes** | **562** |

The votes are those of the [certified return](https://vote.nyc/sites/default/files/pdf/election_results/2026/20260623Primary%20Election/01101600012New%20York%20Democratic%20Representative%20in%20Congress%2012th%20Congressional%20District%20Recap.pdf) of July 14, 2026: 37,637 for Bores, 41,940 for Micah Lasher, 107,890 in all ([votes.tsv](tables/votes.tsv)). The sum divides the money by the votes. It does not say what won a vote, and it leaves out what Bores's own campaign spent.

## Four days

| Day | For Bores so far | Against Bores so far | What happened |
| --- | ---: | ---: | --- |
| Feb. 27, 2026 | 404,508 | 1,632,155 | Bores on a podcast: "the pro AI regulation PAC has spent I think just less than $500,000 in support of me, whereas Leading the Future has pledged at least $10 million opposing me, right? 20 times more." ([Equity](https://podcasts.apple.com/us/podcast/whos-really-running-ai-inside-the-billion-dollar/id1215439780?i=1000751951981)) |
| May 2, 2026 | 2,896,081 | 2,419,559 | The money for Bores passes the money against, and stays ahead |
| June 16, 2026 | 14,736,726 | 8,155,898 | The Nation prints the article |
| June 23, 2026 | 21,140,241 | 8,155,898 | The primary. Bores loses to Micah Lasher ([certified return](https://vote.nyc/sites/default/files/pdf/election_results/2026/20260623Primary%20Election/01101600012New%20York%20Democratic%20Representative%20in%20Congress%2012th%20Congressional%20District%20Recap.pdf)) |

**It could be looked up.** In the notices that the Federal Election Commission had received by June 14, two days before the article, the sums were $10.6 million for Bores and $7.7 million against ([both rules](tables/counted_twice.tsv)).

## What Bores said

- In February, on super PACs: "I don't think super PACs should exist in general." And on the new one on that side: "if they can provide a little bit of support that can help" ([Equity](https://podcasts.apple.com/us/podcast/whos-really-running-ai-inside-the-billion-dollar/id1215439780?i=1000751951981)).
- Behind the "20 times more": "And so they would love to say, 'Oh, this is just an equal civil war fight.'" Bores said that it was not one ([Equity](https://podcasts.apple.com/us/podcast/whos-really-running-ai-inside-the-billion-dollar/id1215439780?i=1000751951981)).
- On June 16: "Leading the Future is spending $10 million in a single Democratic primary to prevent that from happening." "The only answer to organized money is organized people." And at the end: "Leading the Future's spending is, in its way, a credential. And I welcome it, too." ([The Nation](https://www.thenation.com/article/politics/alex-bores-super-pac-money-ai/)).
- On June 17, in a statement: "everyone who supports AI regulation and safety - from teachers to tech workers, from AI safety advocates to progressive activists - has united to take the other side" ([Associated Press](https://wtop.com/business-finance/2026/06/a-new-york-house-primary-has-become-an-ai-industry-family-feud-with-millions-in-corporate-spending/)). Teachers are in the reports: two funds of the American Federation of Teachers gave $200,000 to two of the groups, about one dollar in a hundred of the $21.1 million.

## What speaks for Bores

- **In February the comparison was fair.** Leading the Future had promised at least $10 million, and by that day $1.6 million had been spent against Bores and $404,508 for.
- **It was the other side that began.** Its first ad is of Dec. 10, 2025, the first ad for Bores of Feb. 6, 2026.
- **A candidate may not steer a super PAC.** Bores could not call these ads off.
- **The other candidates had help, too.** Stand for New York PAC spent $10.8 million for Micah Lasher, who won. Added to the money against Bores that is $18.9 million, still less than the $21.1 million for Bores. Fortune writes of "a $10 million contribution from former New York City Mayor Michael Bloomberg" ([Fortune](https://fortune.com/2026/06/26/anthropic-openai-ny12-proxy-war-no-winners-election-super-pac-donations/)).
- **Bores spoke of that side elsewhere,** in the podcast and to the Associated Press. And The Nation told its readers three days later, in a story of its own, that groups partly funded by Anthropic "have spent more than $10 million boosting Bores' campaign" ([The Nation, June 19](https://www.thenation.com/article/politics/alex-bores-ai-new-york-12-primary/)).

## Who told part of it

NY1 wrote on May 20 that "the $4.59 million that's been spent supporting Bores now exceeds the amount spent opposing him, $3.27 million" ([NY1](https://ny1.com/nyc/all-boroughs/politics/2026/05/20/ai-money-floods-manhattan-congressional-race)). The Associated Press had both sides on June 17: "Political groups partly funded by Anthropic, the maker of the chatbot Claude, have spent more than $10 million boosting Bores' campaign." Leading the Future "has spent $7.6 million through a subsidiary against Bores" ([AP](https://wtop.com/business-finance/2026/06/a-new-york-house-primary-has-become-an-ai-industry-family-feud-with-millions-in-corporate-spending/)). Gizmodo wrote after the primary that super PACs and AI safety groups had "spent roughly $20 million to support Bores, with the bulk of that money coming from an organization backed by Anthropic", and named two more: "Dream NYC, backed by Anthropic AI safety researcher Daniel Ziegler, and You Can Push Back, backed by crypto billionaire Chris Larsen" ([Gizmodo](https://gizmodo.com/ai-super-pacs-first-major-target-loses-new-york-congressional-primary-2000776808)). On the day of the primary Leading the Future made the charge itself: "Their network of outside groups has spent $21 million across 5 dark-money super PACs to prop up Alex Bores's campaign." ([The New Republic](https://newrepublic.com/post/212194/ai-spending-pac-alex-bores-new-york)). Nobody was found who had set the article of June 16 beside the sums of that day.

## What the group said of the winner

The Associated Press asked Brad Carson, who runs the group of Jobs and Democracy PAC, before the vote. "Carson said his group wants Bores to win but is comfortable with Lasher." In Carson's words: "We win either way." ([AP](https://wtop.com/business-finance/2026/06/a-new-york-house-primary-has-become-an-ai-industry-family-feud-with-millions-in-corporate-spending/)). Lasher had backed the RAISE Act, too.

Corrected on Dec. 26, 2026: this page said that Chris Larsen alone gave to You Can Push Back. $1,500 stands in its report for May as a gift of the law firm Rutan & Tucker, which had paid an expense for it.

## Check it

```sh
python3 -IB build/count.py --check
```

It adds up every ad again, finds the day on which the lines cross, and holds this page against the tables. The last line is `count: PASS`. It needs Python 3 and nothing else.

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its gifts can't be used for elections. Public First Action is the nonprofit in the group of Jobs and Democracy PAC.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. Both lines are drawn from `tables/day_by_day.tsv`, which adds up `tables/every_ad.tsv`: a step on every day with an ad, level until the next one, both on one scale from zero. The colors are those of the other cards on these ads, green for ads that support a candidate and black for ads against.
