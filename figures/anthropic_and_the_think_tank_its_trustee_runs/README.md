# Anthropic donated $450,000 to a think tank whose head is its own trustee, at $400,000 a year

![Two sums side by side, $400,000 a year for the head of a think tank and $450,000 for the think tank, over the marked sentence on the donation in Anthropic's prospectus](CARD.png)

The Center for a New American Security, CNAS, is a think tank in Washington. In November 2026 two of its program directors told Congress, in two articles, what to do after the Nvidia scandal. Anthropic makes the AI model Claude. Its prospectus says that it donated $450,000 to the center in August 2026, and that the center's head is one of its trustees. Neither article mentions that.

| When | What | Where it stands |
| --- | --- | --- |
| April 2025 | Richard Fontaine, chief executive of the Center for a New American Security, becomes a trustee of Anthropic. The pay today is $400,000 a year. | [Prospectus](https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm), page 254 |
| August 2026 | Anthropic donates $450,000 to the center. | The same, page 255 |
| November 12, 2026 | Two of the center's program directors publish "The Nvidia Scandal Is a Wake-Up Call for Congress". | [The center's site](https://www.cnas.org/publications/cnas-insights/cnas-insights-the-nvidia-scandal-is-a-wake-up-call-for-congress) |
| November 24, 2026 | The same two publish "The Real Nvidia Scandal". | [Foreign Affairs](https://www.foreignaffairs.com/china/real-nvidia-scandal-kilcrease-chilukuri) |

- **The tables:** [the dates](tables/timeline.tsv), [what the articles say of the money](tables/what_the_articles_say.tsv), [the two lists for Congress](tables/two_lists.tsv), [the center's donors named here](tables/donors_of_the_center_named_here.tsv), [Coefficient Giving's grants to it](tables/coefficient_giving_to_the_center.tsv), [every quotation](tables/words.tsv).
- **The sources:** the filing, both articles and the center's own pages, with addresses and hashes, in [sources.tsv](sources.tsv).
- **What it does not show:** that the money had anything to do with the articles. See [LIMITS.md](LIMITS.md).

## What the prospectus says

- "Each Trustee receives annual cash compensation of $400,000 for their service as a Trustee." (page 254)
- The trust pays, with money from Anthropic: "We provide funding to the LTBT, which holds all of our Class T common stock, to support its operations and the compensation of its Trustees." LTBT is the Long-Term Benefit Trust. "During the nine months ended September 30, 2026, we paid $8,425,213 to the LTBT." (page 254)
- The trust elects directors "who together will constitute a majority of the authorized members of our board of directors".
- The "compensation will not vary with or be conditioned upon the profits or any action or inaction of our company", and trustees may not hold its stock. (page 255)
- "in August 2026, we made a $450,000 charitable donation to CNAS, of which Mr. Fontaine is the Chief Executive Officer." (page 255)
- "The donation will be used to support CNAS research examining how AI is reshaping global competition, national security, international security, democratic governance, and other issues related to emerging technology and security." (page 255)

## What the articles tell a reader

| Article | On which page | The word Anthropic | The donation | The trustee |
| --- | --- | --- | --- | --- |
| "The Nvidia Scandal Is a Wake-Up Call for Congress" | the center's site | 0 times | no | no |
| "The Real Nvidia Scandal" | Foreign Affairs, the whole article | 1 time | no | no |
| "The Real Nvidia Scandal" | [the center's site](https://www.cnas.org/publications/commentary/the-real-nvidia-scandal), the beginning of the article | 0 times | no | no |

The one mention is of a scientist: "a researcher at Anthropic announced that AI helped him untangle the Riemann hypothesis". Near its end the same article says that "Congress needs to help insulate policymaking decisions from corporate influence". Foreign Affairs shows the whole article to subscribers.

The center says of its donations that "CNAS retains intellectual independence and full control over any content funded in whole or in part by the contribution".

## Two lists for Congress

The first article came on November 12. On November 30 Anthropic's chief executive, Dario Amodei, published [an essay](https://darioamodei.com/post/we-must-pace-the-frontier-part-2) with requests of his own. Three subjects stand on both lists.

| Subject | The center's two authors, November 12 | Dario Amodei, November 30 |
| --- | --- | --- |
| Chinese use of American chips over the cloud | "closing loopholes that let Chinese entities remotely access U.S. chips" | "blocks on remote access to datacenters by China" |
| Machines that make chips | "purchase legacy equipment to make powerful chips of their own" | "strong export controls blocking the shipment of chips and semiconductor equipment to China" |
| Copying American AI models | "permitting more industry coordination to fight techniques that enable Chinese entities to distill America's frontier models" | "crack down on distillation" |

They do not agree on everything. Amodei urges Congress to pass the MATCH Act. In Foreign Affairs the two authors write of it: "It is a rather rude approach".

## Who else gives to the center

The center prints [its donors](https://www.cnas.org/support-cnas/cnas-supporters) by its fiscal year. The list online on December 22, 2026 ends on September 30, 2025, so a donation of August 2026 cannot be on it.

- Four names stand in its top group, $500,000 and above: Amazon, Coefficient Giving, Northrop Grumman and an office of the Pentagon. Amazon is an investor in Anthropic: "In May 2026 (unaudited), Amazon invested $5.0 billion in the Company's Series H redeemable convertible preferred stock financing", says the prospectus in its notes.
- Nvidia stands on it too, at $50,000 to $99,999. The two articles do not mention that either.
- Coefficient Giving, the AI safety charity that was called Open Philanthropy, has committed $14,626,356 to the center in 8 grants since August 2017. The largest, $8,324,325, is of June 2025.
- [Michael Sellitto](https://www.cnas.org/people/michael-sellitto), "Head of Global Affairs, Anthropic", is an adjunct senior fellow of the center.

## Check it

```sh
python3 -IB build/count.py --check
```

It holds every number and every quotation on this page against the tables and adds up the grants again. The last line is `count: PASS`. It needs nothing but Python.

## Who read it

Claude, an AI model, read both articles whole, the pages of the prospectus on the trust and the center's pages. Claude is made by Anthropic, the company this page is about. The rest of the prospectus was searched for the center and for Fontaine by a program.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. `page/CUT.png` is a cut from page 255 of Anthropic's prospectus, https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm , as an ordinary browser showed the saved filing on December 22, 2026. The filing sets its text in fixed lines. The sentence runs over two of them, and the first is cut once more, so that it can be read on a phone. All three pieces are at one scale, nothing is set anew. The filing asks for the font Georgia. The computer did not have it and used its own serif, so the letters look different on a computer that has it. The color under the words is ours. The hash of the filing and the place of the cut are in `page/CUT.json`. The two sums and their dates come from `tables/timeline.tsv`, and that neither article mentions the money from `tables/what_the_articles_say.tsv`.
