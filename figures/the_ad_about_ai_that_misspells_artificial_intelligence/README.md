# The political group that Anthropic funds misspelled "Artificial Intelligence" in its own ad about AI. Anthropic writes that the group "educates the public about AI"

![One frame of an ad by Public First Action, a cornfield with the large words Artificial Intellegence is changing Central Illinois, spelled with an e where the second i belongs, and a yellow ring around the word. Under it a print of Anthropic's sentence on the group, with yellow on the words that it teaches the public about AI. It's a typo, and no filing says whose money paid for the ad](CARD.png)

Public First Action is a political nonprofit. On March 5, 2026 it put an ad of 30 seconds on [YouTube](https://www.youtube.com/watch?v=FltEIR1mV9k), "Budzinski Fights for Central IL". The ad is about AI and jobs. The first thing it says on the screen is "Artificial Intellegence is changing Central Illinois ." That stands there for about three seconds, in big letters.

**It's a typo, and nothing here says that it's more than that.** The ad is the group's own. Congresswoman Nikki Budzinski, whom it thanks, has nothing to do with the typo as far as anybody knows.

- **The tables:** [what stands on the screen, second by second](tables/the_screen.tsv), [every quotation with its page](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md).

> **Who read it.** Claude, which is made by Anthropic, found the typo on December 24, 2026, while it was cutting a picture out of the ad for another page here. And Anthropic funds the group. So please look for yourself: [the ad](https://www.youtube.com/watch?v=FltEIR1mV9k), its first three seconds.

## What stands on the screen

| Second | The picture | On the screen |
|---|---|---|
| 0.0 | a road at sunset | nothing |
| 0.2 | the same road | Artificial Intellegence |
| 0.5 | the same road | Artificial Intellegence is changing |
| 1.3 | a windmill on a green field | Artificial Intellegence is changing Central Illinois . |
| 1.8 | a cornfield | Artificial Intellegence is changing Central Illinois . |
| 2.5 | a brown field from above | Artificial Intellegence is changing Central Illinois . |
| 2.8 | a red tractor | Artificial Intellegence is changing Central Illinois . |
| 3.2 | the same tractor | Artificial Intellegence is changing Central Illinois ., fading out |
| 3.6 | a man grinding metal | nothing |

The right spelling is "Artificial Intelligence". On December 24, 2026 the ad was still up with the typo, and YouTube counted 938,657 views.

## What the group is there for

[Anthropic](https://www.anthropic.com/news/donation-public-first-action) on Public First Action, July 21, 2026: "Public First Action is a nonpartisan organization that educates the public about AI and works with Republicans, Democrats, and Independents who are serious about putting sensible AI safeguards in place."

[The group's front page](https://publicfirstaction.us/): "Public First Action is a bipartisan organization designed to educate Americans on key AI issues and advance an AI policy agenda supporting safeguards."

[Its page on the issues](https://publicfirstaction.us/issues): "We must ensure that risks are identified and addressed before harm occurs, while holding AI developers accountable for the real-world impacts of their systems." And: "Companies developing potentially harmful or dangerous AI should be required to evaluate the safety of those systems before they are deployed."

## The money

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. ([The first](https://web.archive.org/web/20260212225202/https://www.anthropic.com/news/donate-public-first-action), [the second](https://www.anthropic.com/news/donation-public-first-action)) Anthropic says: "Both of our donations were made exclusively to support Public First Action's public education and policy mission, and cannot be used to influence the election of any candidate for federal, state, or local office." No filing says whose money paid for the ad.

## Check it

```sh
python3 -IB build/count.py --check
```

It holds every table against this page and every quotation against the table. Its last line is `count: PASS`. It needs Python 3 and nothing else. For the typo itself no program is needed, only the first three seconds of the ad.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. One frame and one print. The frame is number 54 of [the film](https://www.youtube.com/watch?v=FltEIR1mV9k), 1.8 seconds from the start, whole and with nothing changed, only the ring around the word is ours. The print is one whole sentence of [Anthropic's page of July 21, 2026](https://www.anthropic.com/news/donation-public-first-action), as the page shows it in a narrow window. The yellow is ours. Address and hash are in the `.json` beside each cut.
