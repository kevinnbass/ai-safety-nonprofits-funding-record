# $26.3 million in ads for and against 16 candidates, by two super PACs of the group that Anthropic funds, more than half of it for Alex Bores

![The 16 candidates, each with a bar for the dollars of the ads for or against and how it ended: six by Jobs and Democracy PAC, $18.4 million, of it $15,034,048 for Alex Bores, who lost, and ten by Defending Our Values PAC, $7.9 million](CARD.png)

Public First Action is a nonprofit that wants rules for AI companies. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. The nonprofit is the largest giver of two super PACs, one on the side of the Democrats and one on the side of the Republicans: 77.0 percent of what Jobs and Democracy PAC was given came from it ($15,398,985 of $19,988,485), and 93.7 percent for Defending Our Values PAC ($7,935,068 of $8,466,068). This page adds up every ad for or against a candidate in their reports to the Federal Election Commission (FEC), through November 23, 2026.

Anthropic says of its own money that it "cannot be used to influence the election of any candidate for federal, state, or local office" ([July 21, 2026](https://www.anthropic.com/news/donation-public-first-action)). The group has not said whose money it gave to the super PACs.

- **The tables:** [the 16 candidates](tables/candidates.tsv), [every ad with its day and its price](tables/every_ad.tsv), [how each election ended](tables/elections.tsv), [who funds the two](tables/who_funds_the_two.tsv), [a refund](tables/refunds.tsv), [the reports](tables/reports.tsv) and [the passages quoted](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses, days and SHA-256.
- **What it does not show:** whose money paid for the ads. See [LIMITS.md](LIMITS.md).

## Jobs and Democracy PAC, $18,417,061

| Candidate | Party | Race | Ads | | The election of the ads | In the end |
| --- | --- | --- | ---: | --- | --- | --- |
| Alex Bores | Democratic | House, New York 12 | $15,034,048 | for | lost the primary | lost |
| Valerie Foushee | Democratic | House, North Carolina 4 | $1,621,658 | for | won the primary | won |
| Gabe Evans | Republican | House, Colorado 8 | $599,445 | against | lost in November | lost |
| Brian Poindexter | Democratic | House, Ohio 7 | $512,484 | for | won the primary | won |
| Colin Allred | Democratic | House, Texas 33 | $399,676 | for | won the runoff | won |
| Bob Brooks | Democratic | House, Pennsylvania 7 | $249,750 | for | won the primary | won |

## Defending Our Values PAC, $7,880,855

| Candidate | Party | Race | Ads | | The election of the ads | In the end |
| --- | --- | --- | ---: | --- | --- | --- |
| Carlos De La Cruz | Republican | House, Texas 35 | $1,492,321 | for | won the runoff | lost |
| Celeste Maloy | Republican | House, Utah 3 | $998,739 | for | won the primary | won |
| Rhett Marques | Republican | House, Alabama 2 | $959,908 | for | won the special primary | lost |
| Alex Mealer | Republican | House, Texas 9 | $904,612 | for | won the runoff | lost |
| Scott Singer | Republican | House, Florida 25 | $857,426 | for | won the primary | lost |
| Kevin Hern | Republican | Senate, Oklahoma | $808,341 | for | won the primary | won |
| John Cowan | Republican | House, Georgia 11 | $758,576 | for | won the runoff | won |
| Dan Franzese | Republican | House, Florida 25 | $740,265 | against | lost the primary | lost |
| Pete Ricketts | Republican | Senate, Nebraska | $262,625 | for | won the primary | won |
| Briscoe Cain | Republican | House, Texas 9 | $98,042 | against | lost the runoff | lost |

Together $26,297,917. Ads for Alex Bores are 57 percent of it. Bores got 37,637 votes in the primary of June 23.

## How it ended

The two backed 13 candidates. Eight of them will be in Congress in January, four Democrats and four Republicans. All three that they were against lost.

On November 4 the group put out a [statement](https://publicfirstaction.us/news/pro-safeguards-candidates-win-in-both-parties-as-voters-reject-big-techs-bid-to-buy-congress) with the names of its winners. It says that the three "have been active in at least 78 districts and states", counting polls and gifts as well. It does not name Alex Bores, Carlos De La Cruz, Rhett Marques, Alex Mealer or Scott Singer, the five it had backed who lost.

## The ads and AI

A website, [Tech Influence Watch](https://influence.citationneeded.news/2026/ai/analysis/ads), wrote down the words of ads that it found at Google. By its table none of the seven ads of Defending Our Values PAC mentions AI. Ads on TV and in the mail are not in that count. On February 12 the group's release called Pete Ricketts "a strong advocate for controls that keep advanced AI chips out of the hands of adversaries" ([release](https://publicfirstaction.us/news/public-first-action-and-defending-our-values-pac-launch-first-ads-supporting-responsible-ai-regulation)). The editor of Transformer, a newsletter on AI, wrote that day that the ad for Ricketts "doesn't talk about AI or chip policy at all" ([on X](https://x.com/ShakeelHashim/status/2021952887467696128)). Some of the ads for Alex Bores do speak of AI.

## What is not in the sum

- **An ad that was taken back.** Jobs and Democracy PAC lists $57,720 for Brian Poindexter on April 22. Its notice of April 25 has that ad at $0, and the money came back on April 27.
- **Ads against Jesse Jackson Jr.** in Illinois. The PAC gave notice of them on March 6 and set them to $0 a day later, and the vendor gave back the price of both ad buys.
- **The nonprofit's own ads.** They praise 20 members of Congress and are on [another page](https://github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts/tree/main/figures/PF1-public-first-actions-ads-the-members-named-and-the-asks).
- **Its gifts to other groups,** $6,050,000 to four political committees that have other givers as well. They are on [the page of the $43 million](../public_first_action_43_million_without_names/).

## Check it

```sh
python3 -IB build/count.py --check
python3 -IB build/count.py --reports
```

The first one adds up every ad again and holds this page against the tables, the last line is `count: PASS`. The second one loads the 15 reports from the FEC, less than 1 MB, takes every ad from them again and compares, the last line is `reports: PASS`. They need Python 3 and nothing else.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. Every bar is worked out from the column dollars of `tables/candidates.tsv`, all on one scale, the largest first in each block. The words won and lost are its column in_the_end, the last election of each candidate. The two shares are counted from `tables/who_funds_the_two.tsv`, without the refund of the vendor. The colors are ours: green for ads for a candidate, black for ads against one.
