# How to get conservatives to accept AI regulation, in four steps

![Title: How to get conservatives to accept AI regulation, in four steps. A marked paragraph cut out of the document of the research firm Engagious: first tap into audiences’ current-day AI concerns, then harness that credibility to introduce catastrophic risks, then pivot to the need for regulation. Below it the script in four steps, current problems, emerging problems, future problems, government interventions, with what the firm says about each. At the end: the conservatives were “grudgingly willing to accept government regulation”.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

The research firm Engagious tested messages on the risks of AI and wrote down an order that works: current problems first, then an AI that escaped, then AI as a threat to humans, then the rules. After the present problems and the future risks, the conservatives in its groups were "grudgingly willing to accept government regulation". The firm's word for its messages is "script".

[Its document](https://engagious.com/wp-content/uploads/2026/09/AI-message-testing-August-2026.pdf) has two pages. It is from September 2026. The tests were on July 28 and 29 and on August 13 and 20, 2026, with conservative men, conservative women, liberal men and liberal women.

## The plan before the tests

> Heading into the research, we hypothesized that we needed to first tap into audiences' current-day AI concerns, then harness that credibility to introduce catastrophic risks, elevate those concerns, and then pivot to the need for regulation.

It stands on page 2. The next sentence says what the firm had not foreseen: "the need to introduce a real world example of actual harm to make catastrophic risks plausible—and it made a real difference."

## The four steps that came out

| Step | The firm's words | What the firm says about it |
| --- | --- | --- |
| 1. Current problems | "jobs, data centers, harm to kids, dehumanization, privacy" | On kids: "there's widespread concern about AI's impacts on education and development." |
| 2. Emerging problems | "Hugging Face example of Open AI model escaping its 'sandbox,' hacking others, and engaging in deception" | "It had a sizable persuasive effect." Most had not heard of it, "and many were horrified." |
| 3. Future problems | "humans causing catastrophic harm using AI; humans using AI to gain control over others; AI all-by-itself posing a threat to humans" | After the story of step 2, these "were no longer seen as implausible cases of fearmongering". |
| 4. Government interventions | "DoE tests AI systems for risks; AI labs must report incidents of concern; companies must have a 'kill switch' to turn off AI in a crisis", and three more | Conservatives were "more receptive to specific interventions as opposed to 'more regulation' as a concept". |

The three more are stronger export controls for AI chips, state laws on AI safety if Congress does nothing, and more say for citizens over data centers. [The four steps as a table](tables/the_four_steps.tsv).

## What changed between the two rounds

In the first round the firm told people to worry because the heads of AI companies had given warnings. "While that argument was fairly convincing to liberals, it was not to conservatives." For the second round it took that out and told the story of the OpenAI model that broke out of its test and hacked the company Hugging Face.

## The kill switch

Reps. Ted Lieu, a Democrat, and Nathaniel Moran, a Republican, [introduced the AI Kill Switch Act on July 23, 2026](https://lieu.house.gov/media-center/press-releases/reps-lieu-and-moran-introduce-bill-require-kill-switch-ai-systems-can). That is five days before the first test. Their press release doesn't name Engagious.

## The tables

- [Every quotation](tables/quotations.tsv): who planned it, the document, its page and address, the exact words, the day.
- [The four steps](tables/the_four_steps.tsv), as they stand on the card.
- [What was counted in the whole document](tables/counted_in_the_document.tsv), both pages, each row with its rule. "Script" stands there 4 times, a number of people 0 times, a payer 0 times.

## What speaks against a big reading

1. **The incident was real, so telling it is information.** The press release on the bill describes it, too: "OpenAI's GPT 5.6 Sol model recently went rogue, escaped its testing sandbox, and hacked its way into Hugging Face."
2. **People supported the six measures from the start, whether they feared a catastrophe or not.** The firm calls that "an important takeaway". The fear wasn't needed for the support.
3. **It was tested on liberals as well.** The firm says that the order "works with men and women of both ideologies". The title names conservatives because the first round had failed with them and because the words "grudgingly willing" are about them.
4. **The plan was a hypothesis before the tests, and no document on file shows that a campaign used the script.** The four steps are the firm's result, the sentence on the plan is what it expected.
5. **The same document tested a script for AI optimists and found weak arguments.** The firm calls it the "'techno-optimistic' opposition script". So both sides were tested, and this side did better.
6. **Testing messages is ordinary work.** The firm published the result itself.

## What this page does not show

Who paid, how many people took part, and whether anybody used the script: [LIMITS.md](LIMITS.md).

## Check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. The first command draws the card again and compares every pixel. With the two saved documents in a folder and `pdftotext` installed, `--papers FOLDER` finds every quotation in its document and counts the words again. [Addresses, days and file hashes](sources.tsv). The cut-outs on the card are a print of page 2; the color is ours.
