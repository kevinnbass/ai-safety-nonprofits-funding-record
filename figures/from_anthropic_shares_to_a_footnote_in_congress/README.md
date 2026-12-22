# From Anthropic stock to a footnote in Congress in five steps: seven documents cite stories by Tarbell fellows

![A pipe with five stations. 2021, Dustin Moskovitz invests in Anthropic's first round. $22.1 million, committed by Coefficient Giving to Tarbell. 51 fellows. 31 newsrooms. 7 papers of Congress and its China commission that cite them. Below, footnote 3 of a House committee's letter to Jensen Huang, April 16, 2025, a TIME story by a Tarbell fellow. At the foot: who funds whom, not the path of one dollar. Tarbell says its donors have no editorial control](CARD.png)

A footnote tells the reader where a fact comes from. In seven documents of the House, the Senate and Congress's own commission on China, one footnote or more leads to a story by a reporter whom the Tarbell Center for AI Journalism had placed in that newsroom. None of the seven says so. This page has the five steps, each with its paper.

| Step | From | To | The paper |
| --- | --- | --- | --- |
| 1 | Anthropic | a foundation | Dustin Moskovitz joined Anthropic's first round in 2021 ([Anthropic](https://www.anthropic.com/news/anthropic-raises-124-million-to-build-more-reliable-general-ai-systems)) and wrote on March 30, 2026: "Our Anthropic shares are entirely in our foundation - no personal benefit." ([Bluesky](https://bsky.app/profile/moskov.goodventures.org/post/3miawblqk7224)) |
| 2 | the foundation | Coefficient Giving | "he and Cari are Coefficient Giving's main funders" ([team page](https://coefficientgiving.org/team/dustin-moskovitz/)) |
| 3 | Coefficient Giving | the Tarbell Center | $22,101,930 committed in four grants ([tables/grants.tsv](tables/grants.tsv)) |
| 4 | the Tarbell Center | newsrooms | 51 fellows since 2023, in 31 newsrooms and publications ([tables/fellows.tsv](tables/fellows.tsv)) |
| 5 | newsrooms | Congress | 7 documents with 8 citations of 5 fellows ([tables/citations.tsv](tables/citations.tsv)) |

- **The tables:** [the five steps](tables/steps.tsv), [the citations](tables/citations.tsv), [what was found and not counted](tables/left_out.tsv), [the numbers and their rules](tables/numbers.tsv), [every quotation](tables/words.tsv).
- **The sources**, with addresses and hashes: [sources.tsv](sources.tsv).
- **What Tarbell says:** "our donors do not have any involvement in selecting which fellows or stories we fund, and do not review or influence the content, conclusions, or framing of any stories we fund" ([Editorial independence policies](https://www.tarbellcenter.org/editorial-independence)).
- **It shows who funds whom, not the path of one dollar.** It does not show that any of this money bought a story or a footnote. See [LIMITS.md](LIMITS.md).

## The seven documents

| Date | Document | Note | The story | In |
| --- | --- | --- | --- | --- |
| April 16, 2025 | [House Select Committee on the Chinese Communist Party, letter to Jensen Huang](https://selectcommitteeontheccp.house.gov/sites/evo-subsites/selectcommitteeontheccp.house.gov/files/evo-media-document/Nvidia%20Letter.pdf) | 3 | How China Is Advancing in AI Despite U.S. Chip Restrictions | TIME |
| May 19, 2025 | [House Committee on Natural Resources, Republican staff memo for a hearing on federal lands and AI](https://naturalresources.house.gov/uploadedfiles/hearing_memo_--_sub_on_oi_ov_hrg_on_ai_and_energy_05.21.25.pdf) | 20 | How China Is Advancing in AI Despite U.S. Chip Restrictions | TIME |
| March 23, 2026 | [U.S.-China Economic and Security Review Commission, Two Loops](https://www.uscc.gov/sites/default/files/2026-03/Two_Loops--How_Chinas_Open_AI_Strategy_Reinforces_Its_Industrial_Dominance.pdf) | 25 | DeepSeek Releases First Open AI Model with Gold-Level Scores at Maths Olympiad | South China Morning Post |
| April 16, 2026 | [House Select Committee on the Chinese Communist Party, Buy What It Can, Steal What It Must](https://www.govinfo.gov/content/pkg/GOVPUB-Y4_2_C44-PURL-gpo255259/pdf/GOVPUB-Y4_2_C44-PURL-gpo255259.pdf) | 38 | AI chip made for Chinese company draws scrutiny over potential U.S. export violations | NBC News |
| October 5, 2026 | [Senator Elizabeth Warren, letter to five officials on AI policy](https://www.warren.senate.gov/wp-content/uploads/2026/10/2026.10.5-Letter-to-Trump-Admin-re-Industry-Influence-Over-AI-Policy.pdf) | 5 | Republicans' Vow to Repeal Biden's AI Executive Order Has Some Experts Worried | TIME |
| November 2026 | [U.S.-China Economic and Security Review Commission, 2026 Annual Report to Congress](https://www.uscc.gov/sites/default/files/2026-11/2026_Annual_Report_to_Congress.pdf) | 249 (ch. 1) | China's Five-Year Plan Emphasises 'Orderly' AI Development amid Global Tech Volatility | South China Morning Post |
| November 2026 | [U.S.-China Economic and Security Review Commission, 2026 Annual Report to Congress](https://www.uscc.gov/sites/default/files/2026-11/2026_Annual_Report_to_Congress.pdf) | 152 (ch. 8) | China's AI Companies Are Going Closed Source | ChinaTalk |
| November 17, 2026 | [Three House Democrats, letter to the chairman of Cantor Fitzgerald](https://democrats-judiciary.house.gov/sites/evo-subsites/democrats-judiciary.house.gov/files/evo-media-document/2026-11-17-raskin-meeks-kamlager-dove-to-lutnick-cantor-fitzgerald-re-nvidia.pdf) | 13 | Trump Bought Nvidia Stock as He Helped Chipmaker with Change to Export Rule | The Guardian |

The letter of April 16, 2025 asks Jensen Huang for documents, the first of them:

> A list of NVIDIA's customers that (a) have purchased more than 499 AI-related chips and accelerators

The letter of November 17, 2026 went to the investment firm of the family of Howard Lutnick, the Secretary of Commerce. Its note 13, a Guardian story that was four days old, stands behind this sentence:

> President Donald Trump reported purchasing as much as $5 million in NVIDIA stock just days before rescinding the Biden Administration's Diffusion Rule

## What was counted

4,713 saved pages and papers of U.S. government sites were searched for the 51 names on Tarbell's page of fellows. A document counts when the House, the Senate or the U.S.-China Economic and Security Review Commission wrote it, and when it cites a story that a fellow wrote for the newsroom where Tarbell placed the writer. Testimony of outside witnesses does not count, and neither do stories for other publications. 10 finds were left out by this rule, each with its reason in [left_out.tsv](tables/left_out.tsv).

## Check it

```sh
python3 -IB build/count.py --check
```

It counts the documents, the citations, the fellows, the newsrooms and the grants again from the tables and looks for every quotation of this page. The last line is `count: PASS`. It needs nothing but Python.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. `page/CUT.png` is a cut from the letter of the House Select Committee on the Chinese Communist Party to Jensen Huang of April 16, 2025, page 2, footnote 3, https://selectcommitteeontheccp.house.gov/sites/evo-subsites/selectcommitteeontheccp.house.gov/files/evo-media-document/Nvidia%20Letter.pdf . It is rendered from the PDF at 432 dots an inch, with blank paper above and below, nothing set anew. The PDF does not carry its Times letter, so another computer may draw the letters a little differently. The colour under the word TIME is ours, the date is the one the letter prints. The hash of the page and the place of the cut are in `page/CUT.json`. Every number on the card and the words under it come from `tables/numbers.tsv`.
