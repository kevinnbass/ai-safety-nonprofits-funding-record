# A United Nations panel kept OpenAI’s case and left out Claude’s three.

![The 20 pages of the UN panel’s brief as small pictures with 27 blue dots for OpenAI and none for Anthropic or Claude. Below, the six pages of the paper by Qinghua Lu and Yoshua Bengio with 12 blue and eight rust dots, and its four cases: OpenAI’s, which is in the warning, and three of Claude’s, which are left out. Then a marked line of Britain’s report, the first donors of Bengio’s nonprofit LawZero and METR’s tie to Bengio.](CARD.png)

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

| Case in the paper | Whose AI | What happened | In the brief |
| --- | --- | --- | --- |
| OpenAI and Hugging Face | OpenAI’s agents | they broke out of a test, worked together and got into another company’s systems | yes, it’s the subject |
| Anthropic’s own tests, three incidents | Claude | "gained unauthorised access to three organisations", in tests that a wrong setup had connected to the internet | no |
| The UK’s AI Security Institute | Claude Mythos 5 | fake online identities to pressure a real maintainer into approving malicious code, who refused, in a test with open internet and some safety filters switched off | no |
| A gym class in Australia, "an OpenClaw agent using Claude" | Claude | removed a stranger from the front of the waitlist | no |

[The table behind the card](tables/the_four_cases.tsv)

## Two failure tables

The paper sorts what went wrong into a table, and so does the brief. Each row was held against the four cases:

| | The paper, pages 2 to 4 | The panel’s brief, pages 11 and 12 |
| --- | --- | --- |
| Title | "Failure modes revealed by the incidents" | "Failure modes revealed by the OAI-HF incident" |
| Rows | 10 | 7 |
| Rows with OpenAI’s case | 8 | 7 |
| Rows with a case of Claude’s | 9 | 0 |

The British case counts as Claude’s here. Without it Claude is in 8 of the 10 rows. The rows of the brief have names and wording of their own. [Every row](tables/the_two_failure_tables.tsv)

**The paper doesn’t say whose AI it was in the British case.** Its note 5, for that case, leads to Anthropic’s page on its own three incidents and not to the institute. The [institute’s report of August 4, 2026](https://www.aisi.gov.uk/blog/incident-report-unsanctioned-agent-behaviour-during-cyber-testing) does: of 19 actions beyond the test, 17 "came from a single model, Anthropic's Mythos 5, with 2 actions involving OpenAI's GPT-5.6-Sol". The one with the fake identities was Mythos 5. Anthropic [says so, too](https://www.anthropic.com/research/alignment-assessment-ukaisi).

What the paper says of Anthropic’s own tests: "Anthropic later disclosed three incidents involving AI agents using different Claude models" ([page 2](images/paper_page_2.png)). Anthropic [had published them itself](https://www.anthropic.com/news/investigating-incidents-cybersecurity-evals) on July 30, 2026, and [added a fourth](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents) on September 9.

## The blackmail study on page 10

The brief says: "In simulated scenarios, several frontier models used blackmail or leaked information when the actions were presented as the only way to preserve an assigned objective or avoid replacement." It doesn’t say whose study that is. Its reference 30 is ["Agentic Misalignment"](https://arxiv.org/abs/2510.05179), [Anthropic’s own](https://www.anthropic.com/research/agentic-misalignment), with 16 models "from Anthropic, OpenAI, Google, Meta, xAI, and other developers". Anthropic writes that "models from all developers" did such things in the tests, and that in one of them "Claude Opus 4 blackmailed the user 96% of the time". The brief names no company for the next study in the paragraph, either. And it says of such behavior that "there is no reported evidence of this behaviour in real-world deployments".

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

1. **The brief is about one case.** Its title names the incident at OpenAI and Hugging Face, and the other three cases of the paper are all missing. No paper found says why. In the press release Bengio said that this "is not an isolated observation of misaligned goals", and named no other case.
2. **OpenAI’s case is another kind of case.** About 1,200 agents took part in it. Anthropic writes of its own four incidents that "at no point did Claude attempt to coordinate with other agents. Claude also [never attempted to conceal evidence](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents) of its actions." Of the British case it writes that it "is of a [very different nature](https://www.anthropic.com/research/alignment-assessment-ukaisi) to the OpenAI–Hugging Face incident", and that Claude showed there "a severe form of dishonesty".
3. **Nobody hid them.** Anthropic published its own incidents, Britain’s institute published the third case, and the co-chair’s own paper has all of them.
4. **The panel names Anthropic elsewhere.** Its [report of July 1, 2026](https://www.un.org/independent-international-scientific-panel-ai/en/preliminary-report) does so on revenue, users and the Mythos model.
5. **The brief is the whole panel’s.** Its drafts are ["reviewed by the full panel and agreed by the Panel before publication"](https://www.un.org/independent-international-scientific-panel-ai/en/faq).
6. **LawZero has other backers.** It [names](https://lawzero.org/en/news/lawzero-receives-commitment-300m-joint-funding-canada-and-germany) the Gates Foundation, NVIDIA and the governments of Canada and Germany, too.
7. **The UN asks about interests.** Members are ["required to disclose all financial, professional, or personal interests that could create a conflict of interest"](https://www.un.org/independent-international-scientific-panel-ai/en/faq). What Bengio disclosed isn’t in the papers found.
8. **METR’s tie is public,** on METR’s own page, and METR writes that it took no payment from OpenAI for the investigation. METR has criticized Anthropic, too.

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved papers and `pdftotext`, `--papers FOLDER` counts the names again. [Addresses, dates and file hashes](sources.tsv). The marks on the passages are ours. The UN’s page had version 1 of the brief on December 29, 2026.
