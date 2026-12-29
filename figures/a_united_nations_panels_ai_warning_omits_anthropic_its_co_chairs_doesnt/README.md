# A United Nations panel’s AI warning omits Anthropic. Its co-chair’s doesn’t.

![The 20 pages of the UN panel’s brief as small pictures with 27 blue dots for OpenAI and none for Anthropic or Claude. Below, the six pages of the paper by Qinghua Lu and Yoshua Bengio with 12 blue dots for OpenAI and eight rust dots for Anthropic and Claude, and its passage on three incidents. At the foot, three of the five first donors that Bengio’s nonprofit LawZero named lead back to Anthropic’s first investors, and METR lists Bengio as an advisor.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

On September 21, 2026 the UN’s Independent International Scientific Panel on AI published its [brief](https://www.un.org/independent-international-scientific-panel-ai/en/thematic-briefs/ai-agents-misalignment-risks) "AI Agents, Misalignment and the Risk of Losing Human Control: Evidence from the OpenAI-Hugging Face Incident". A note on page 7 says: "Parts of this report have been adapted from Lu, Q., & Bengio, Y. (2026)."

[That paper](https://arxiv.org/abs/2609.10630) went online on September 9. Its authors, Qinghua Lu and Yoshua Bengio, are [members of the panel](https://www.un.org/independent-international-scientific-panel-ai/en/panel-members), and Bengio was one of its two first co-chairs, from March to November 2026. The brief says of itself that it "does not represent the views of the United Nations". It is the panel’s.

| Name | In the UN’s brief, 20 pages | In the paper, 6 pages |
| --- | --- | --- |
| OpenAI | 27 | 12 |
| Anthropic | 0 | 5 |
| Claude | 0 | 3 |

Counted without web addresses, references included. The panel’s [press release](https://www.un.org/independent-international-scientific-panel-ai/sites/default/files/2026-09/Press%20Release_Thematic%20Brief_AI%20Agents%2C%20Misalignment%20and%20the%20Risk%20of%20Losing%20Human%20Control_AI%20Scientific%20Panel.pdf) names OpenAI, too, and not Anthropic. [Every mention with its place on the page](tables/every_mention.tsv) · [All counts](tables/names_in_both_texts.tsv)

## Four cases, one kept

| Case in the paper | In the brief |
| --- | --- |
| OpenAI and Hugging Face | yes, it’s the subject |
| Three incidents at Anthropic, with Claude | no |
| A test by the UK’s AI Security Institute | no |
| A gym class in Australia, "an OpenClaw agent using Claude" | no |

What the paper says of the second: "Anthropic later disclosed three incidents involving AI agents using different Claude models". The agents "gained unauthorised access to three organisations". Anthropic [had published them itself](https://www.anthropic.com/news/investigating-incidents-cybersecurity-evals) on July 30, 2026.

## The blackmail study on page 10

The brief says: "In simulated scenarios, several frontier models used blackmail or leaked information when the actions were presented as the only way to preserve an assigned objective or avoid replacement." It doesn’t say whose study that is. Its reference 30 is ["Agentic Misalignment"](https://arxiv.org/abs/2510.05179), [Anthropic’s own](https://www.anthropic.com/research/agentic-misalignment), with 16 models "from Anthropic, OpenAI, Google, Meta, xAI, and other developers". Anthropic writes that "models from all developers" did such things in the tests, and that in one of them "Claude Opus 4 blackmailed the user 96% of the time". The brief names no company for the next study in the paragraph, either.

## Two ties of the co-chair

**LawZero.** The paper names LawZero, the nonprofit that Bengio founded, as an affiliation. On June 3, 2025 LawZero [named five donors](https://lawzero.org/en/news/yoshua-bengio-launches-lawzero-new-nonprofit-advancing-safe-design-ai) of its first phase. Three lead back to [Anthropic’s first round of investors](https://www.anthropic.com/news/anthropic-raises-124-million-to-build-more-reliable-general-ai-systems), announced on May 28, 2021:

| Donor of LawZero | In Anthropic’s first round |
| --- | --- |
| Jaan Tallinn | led the round |
| Schmidt Sciences, ["created and funded by Eric and Wendy Schmidt"](https://www.schmidtsciences.org/about/) | Eric Schmidt took part |
| Open Philanthropy, now Coefficient Giving, [main funders Dustin Moskovitz and Cari Tuna](https://coefficientgiving.org/team/dustin-moskovitz/) | Dustin Moskovitz took part |
| Future of Life Institute | not among the named investors |
| Silicon Valley Community Foundation | not among the named investors |

LawZero wrote in 2026 that Tallinn’s money comes "via the Silicon Valley Community Foundation", so two of the five names may stand for one giver.

**METR.** Beside OpenAI’s own report the brief builds on [METR’s investigation](https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/) and calls METR "an independent nonprofit commissioned to audit the incident". METR [lists Bengio as an advisor](https://metr.org/team/yoshua-bengio/), and [already did in January 2025](https://web.archive.org/web/20250107002813id_/https://metr.org/about). The brief doesn’t mention it.

## What speaks against a big reading

1. **The brief is about one case.** Its title names the incident at OpenAI and Hugging Face, and the other three cases of the paper are all missing, not only Anthropic’s. No paper found says why. In the press release Bengio said that this "is not an isolated observation of misaligned goals", and named no other case.
2. **Nobody hid them.** Anthropic published them, and the co-chair’s own paper has them.
3. **The panel names Anthropic elsewhere.** Its [report of July 1, 2026](https://www.un.org/independent-international-scientific-panel-ai/en/preliminary-report) does so on revenue, users and the Mythos model.
4. **The brief is the whole panel’s.** Its drafts are ["reviewed by the full panel and agreed by the Panel before publication"](https://www.un.org/independent-international-scientific-panel-ai/en/faq).
5. **LawZero has other backers.** It [names](https://lawzero.org/en/news/lawzero-receives-commitment-300m-joint-funding-canada-and-germany) the Gates Foundation, NVIDIA and the governments of Canada and Germany, too.
6. **The UN asks about interests.** Members are ["required to disclose all financial, professional, or personal interests that could create a conflict of interest"](https://www.un.org/independent-international-scientific-panel-ai/en/faq). What Bengio disclosed isn’t in the papers found.
7. **METR’s tie is public,** on METR’s own page, and METR writes that it took no payment from OpenAI for the investigation. METR has criticized Anthropic, too.

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved papers and `pdftotext`, `--papers FOLDER` counts the names again. [Addresses, dates and file hashes](sources.tsv). The marks on the passages are ours. The UN’s page had version 1 of the brief on December 29, 2026.
