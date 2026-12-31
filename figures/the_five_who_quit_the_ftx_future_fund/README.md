# Elon Musk asked if somebody vouched for Sam Bankman-Fried, and an adviser to Bankman-Fried's charity did. Where the five people who quit that charity's team are today

![You vouch for him? Very much so! Three prints from the court file of Twitter against Musk. On March 31, 2022, Elon Musk asks William MacAskill, an adviser to the charity of Sam Bankman-Fried, if MacAskill vouches for Bankman-Fried, MacAskill says yes, and Musk agrees 28 seconds later. On April 25, 2022, Musk asks a banker if Bankman-Fried has 3 billion dollars at hand. Below, the five people who quit the charity when FTX went broke, with the job of each today: Avital Balwit, Nick Beckstead, Ketan Ramakrishnan, Leopold Aschenbrenner and William MacAskill. For each of the five the answer to the question if FTX is on the page about them is no.](CARD.png)

In March 2022 William MacAskill, an adviser to the FTX Future Fund, offered Elon Musk a partner for Twitter: Sam Bankman-Fried. The texts are in the court file of Twitter against Musk. In November 2022 FTX went bankrupt, and the team of the fund quit. Five people signed its letter. Two of them now do work on the rules for AI, one is chief of staff to the CEO of Anthropic, one started a hedge fund for AI, which invested in Anthropic, and one is a philosopher who writes about AI. On the pages about them today the name FTX does not appear. Claude read the five on December 23, 2026.

- **The tables:** [the texts](tables/messages.tsv), [the five](tables/the_five.tsv), [every passage quoted](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What it does not show:** [LIMITS.md](LIMITS.md).

**A new card with one point only:** [An adviser to Bankman-Fried's charity vouched for him to Elon Musk](CARD__v2.png). [That card in words](ALT__v2.txt). Draw it again: `python build/bigcard.py build/card_v2.json CARD__v2.png`.

## The texts

From [Exhibits H and J](https://s3.documentcloud.org/documents/23112929/elon-musk-text-exhibits-twitter-v-musk.pdf). In the file Musk is called "Self". The times are those of the file, in Central time.

| Sheet | Time | From | Words |
|---|---|---|---|
| 6 | March 29, 2022, 8:12 AM | William MacAskill | my collaborator Sam Bankman-Fried |
| 6 | March 29, 2022, 9:24 PM | Elon Musk | Does he have huge amounts of money? |
| 8 | March 31, 2022, 9:24 PM | Elon Musk | You vouch for him? |
| 8 | March 31, 2022, 9:25 PM | William MacAskill | Very much so! Very dedicated to making the long-term future of humanity go well |
| 9 | March 31, 2022, 9:26 PM | Elon Musk | Ok then sure |
| 9 | April 1, 2022, 11:44 AM | William MacAskill | here's the Apr 1st tweet from his foundation, the Future Fund, which I'm advising on |
| 28 | April 25, 2022, 7:52 PM | a banker | Could do 5bn if everything vision lock. Would do the engineering for social media blockchain integration. |
| 28 | April 25, 2022, 7:54 PM | Elon Musk | Blockchain twitter isn't possible, as the bandwidth and latency requirements cannot be supported by a peer to peer network |
| 29 | April 25, 2022, 7:54 PM | Elon Musk | Disliked "Could do 5bn if everything vision lock. |
| 29 | April 25, 2022, 8:01 PM | Elon Musk | So long as I don't have to have a laborious blockchain debate |
| 29 | April 25, 2022, 8:08 PM | Elon Musk | Does Sam actually have $3B liquid? |

The banker worked on the purchase of Twitter. "Disliked" is what the file prints when somebody puts a thumbs down on a message on a phone. Musk marked the one row above that begins with "Could do 5bn", and the row between the two says why: the blockchain. The sheets are scans without text. Claude read them on enlarged pictures, and ten of the eleven rows were also compared with [a transcript on HackerNoon](https://hackernoon.com/youre-welcome-to-roll-texted-elon-musk-to-sbf-about-his-proposed-$100m-investment-in-twitter). The row with the thumbs down is not in that transcript.

## The fund and the letter

The FTX Future Fund [started on February 28, 2022](https://forum.effectivealtruism.org/posts/2mx6xrDrwiEKzfgks/announcing-the-future-fund-1), and the first of its areas of interest was "the safe development of artificial intelligence". On September 1, 2022 [its own page](https://web.archive.org/web/20221211230625/https://ftxfuturefund.org/our-grants/) said: "We have committed over $160 million to date." [The letter of November 2022](https://forum.effectivealtruism.org/posts/xafpj3on76uRDoBja/the-ftx-future-fund-team-has-resigned-1) begins: "We were shocked and immensely saddened to learn of the recent events at FTX." On the leadership of FTX, if it deceived people: "we condemn that behavior in the strongest possible terms". It is signed by Nick Beckstead, Leopold Aschenbrenner, Avital Balwit, Ketan Ramakrishnan and Will MacAskill. MacAskill was not paid staff. He wrote two days later of "a short email to resign from my unpaid advisor role at Future Fund" ([his statement](https://forum.effectivealtruism.org/posts/WdeiPrwgqW2wHAxgT)), and [Fortune](https://fortune.com/2022/11/14/bankman-fried-ftx-collapse-threatens-effective-altruism-billions-charity-philanthropy/) has him as the one "who also was an advisor to the FTX Future Fund". Bankman-Fried was sentenced to 25 years. In June 2026 he "loses appeal to overturn 25-year prison sentence" ([Cointelegraph](https://cointelegraph.com/news/sam-bankman-fried-loses-appeal-to-overturn-25-year-prison-sentence)).

## Where the five are today

| Who | At the fund | Today | The own page |
|---|---|---|---|
| Nick Beckstead | ran the fund as its chief executive | runs the Secure AI Project, which helps lawmakers with AI bills | [no FTX on it](https://secureaiproject.org/team/nick-beckstead/) |
| Avital Balwit | signed for the team | chief of staff to Dario Amodei, the CEO of Anthropic | [no FTX on it](https://www.avitalbalwit.com) |
| Ketan Ramakrishnan | signed for the team | law professor at Yale, works on the American Law Institute's principles on who pays when AI does harm | [no FTX on it](https://law.yale.edu/ketan-ramakrishnan) |
| Leopold Aschenbrenner | signed for the team | went to OpenAI, then founded an investment firm for AI, which invested in Anthropic in 2026 | [no FTX on it](https://situational-awareness.ai/leopold-aschenbrenner/) |
| William MacAskill | adviser to the fund, signed the letter | philosopher, writes about AI | [no FTX on it](https://www.williammacaskill.com) |

**Nick Beckstead.** The page at the Secure AI Project: "Previously, he worked at the Center for AI Safety as Policy Lead, as an AI safety and governance consultant, a philanthropic grantmaker, and a research fellow at the University of Oxford." The group writes about [its bills](https://secureaiproject.org/bills-we-support/): "We've supported prescient lawmakers in their efforts to develop, explain, negotiate, and advance such bills in nine states so far". Four on its list are signed into law, two in California, one in New York and one in Illinois. [Beckstead's own website](https://www.nickbeckstead.com/) does name the fund, "as CEO of the Future Fund", without FTX.

**Avital Balwit.** The page, whole: "Avital Balwit is Chief of Staff to Dario Amodei, CEO of Anthropic. Previously, she researched transformative AI at Oxford's Future of Humanity Institute and at UVA, campaign managed a House race, did grantmaking in AI safety and biosecurity, and won a Rhodes Scholarship." The House race was the one of Carrick Flynn in Oregon in 2022 ([Salon](https://www.salon.com/2022/04/19/unprecedented-dems-cry-foul/): "Flynn campaign manager Avital Balwit"). Protect Our Future PAC, by Salon "a group funded by Bankman-Fried", spent $10,452,690 for Flynn ([FEC](https://www.fec.gov/data/independent-expenditures/?candidate_id=H2OR06090&cycle=2022)). On Dario Amodei [TechCrunch](https://techcrunch.com/2026/06/10/anthropics-dario-amodei-has-just-one-direct-report/) wrote in June 2026 that "he reveals he has just one direct report", the chief of staff. "Everyone else on Anthropic's executive team reports to his sister, co-founder and president Daniela Amodei". FTX had bought shares in Anthropic for $500 million. In March 2024 its estate was selling two thirds of them for $884 million ([The Block](https://www.theblock.co/news/business/2024-03-25-ftx-to-sell-two-thirds-of-anthropic-stake-for-884-million-with-buyers-including-jane-street-and-funds-managed-by-fidelity-284480)).

**Ketan Ramakrishnan.** The page at Yale: "Ramakrishnan is the associate reporter for the American Law Institute's Principles of Civil Liability for Artificial Intelligence project." [The project](https://law.yale.edu/yls-today/news/professor-ketan-ramakrishnan-named-civil-liability-artificial-intelligence-project) is meant to "help courts, regulators, and technologists understand the legal implications of artificial intelligence".

**Leopold Aschenbrenner.** The page: "I recently founded an investment firm focused on AGI". [TechCrunch](https://techcrunch.com/2026/07/30/ai-hedge-fund-situational-awareness-may-have-sold-its-public-portfolio-but-it-still-has-its-anthropic-shares/) on the hedge fund: "Assets under management reportedly grew to as much as $45 billion during their peak". It lost a large part of that in the summer of 2026. [Anthropic](https://www.anthropic.com/news/series-h) wrote on May 28, 2026 about its round of $65 billion: "Significant investors in this round include", and a line on comes "Situational Awareness LP".

**William MacAskill.** [The website](https://www.williammacaskill.com) has books, papers and a list of nonprofits.

## The warnings, and what the investigations found

TIME wrote on March 15, 2023 ([excerpts](https://forum.effectivealtruism.org/posts/b83Zkz4amoaQC5Hpd)): "sources say that MacAskill and Beckstead were repeatedly told that Bankman-Fried was untrustworthy". And in the same story: "None of the early Alameda employees who witnessed Bankman-Fried's behavior years earlier say they anticipated this level of alleged criminal fraud."

Beckstead and MacAskill sat on the board of Effective Ventures, a charity. It had the law firm Mintz look into the matter: "Mintz found no evidence that anyone at EV (including employees, leaders of EV-sponsored projects, and trustees) was aware of the criminal fraud" ([Effective Ventures](https://forum.effectivealtruism.org/posts/HjsfHwqasyQMWRzZN)). The [British Charity Commission](https://www.gov.uk/government/news/charity-commission-concludes-its-inquiry-into-charity-with-links-to-failed-cryptocurrency-firm-ftx): "the inquiry found no evidence of any improper conduct by the trustees".

## Who read it

The texts, the letter and the five pages were read by Claude, an AI model made by Anthropic. One of the five works at Anthropic. So please open [sheet 8 of the court file](https://s3.documentcloud.org/documents/23112929/elon-musk-text-exhibits-twitter-v-musk.pdf) and [the letter](https://forum.effectivealtruism.org/posts/xafpj3on76uRDoBja/the-ftx-future-fund-team-has-resigned-1) yourself.

## Check it

`python3 -IB build/count.py --check` holds this page against its tables. The last line is `count: PASS`.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The prints in `page/` are real: rows of sheets 8, 9 and 29 of the scanned court file, cut before the column of names, enlarged four times and turned straight by less than half a degree. Nothing is set anew, address and hash are in the `.json` beside each, the yellow under the words is ours. The scan has no text, so the words in the `.json` were typed by hand and read against the sheet.
