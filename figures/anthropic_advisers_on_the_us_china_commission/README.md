# Two of the twelve members of the U.S.-China Commission also advise Anthropic, and a third works at Coefficient Giving

![Twelve figures in a row for the twelve members of the U.S.-China Commission: Mike Kuiken and Joshua Hodges in color, on Anthropic's council, and Lorand Laskai in black, who works at Coefficient Giving, over two marked passages from the commission's own pages](CARD.png)

The U.S.-China Economic and Security Review Commission has twelve members. It advises Congress on China and recommends laws. This page has all twelve, with what their official bios say about Anthropic, the maker of Claude, and about Coefficient Giving, the charity that was called Open Philanthropy.

| Member | Appointed by | What the commission's own bio says |
| --- | --- | --- |
| [Mike Kuiken](https://www.uscc.gov/commission-members/mike-kuiken), vice chair in 2026, elected chair for 2027 | Senate Democratic Leader Chuck Schumer | "a member of Anthropic's National Security and Public Sector Advisory Council" |
| [Joshua Hodges](https://www.uscc.gov/commission-members/joshua-hodges) | Speaker Mike Johnson | "serves on Anthropic's National Security and Public Sector Advisory Council" |
| [Lorand Laskai](https://www.uscc.gov/commission-members/lorand-laskai), since December 21, 2026 | Senate Democratic Leader Chuck Schumer | "is currently a Program Officer at Coefficient Giving, a philanthropic funder and advisor" |

On December 16, 2026 the commission elected [Kuiken as its chair for 2027](https://www.uscc.gov/press-releases/press-release-commission-selects-leadership-2027-annual-report-cycle). The other nine bios name neither. Anthropic announced its council on August 27, 2025, with [Kuiken and Hodges among the first members](https://www.anthropic.com/news/introducing-the-anthropic-national-security-and-public-sector-advisory-council).

- **The tables:** [all twelve](tables/the_twelve.tsv), [the words quoted here](tables/words.tsv).
- **The sources:** the commission's site, its report of 2026 and Anthropic's own release, with addresses and hashes, in [sources.tsv](sources.tsv).
- **What it does not show:** that Anthropic or the charity had a hand in an appointment or a vote. See [LIMITS.md](LIMITS.md).

## The report of November 18, 2026

The commission had ten members then, and it sent the report to Congress "with all 10 members (two appointments remain vacant) voting unanimously". Kuiken and Hodges are on [the list of those who approved it](https://www.uscc.gov/sites/default/files/2026-11/2026_Annual_Report_to_Congress.pdf).

The report has a chapter on AI, and it speaks about China's open models, which anybody can download and which compete with American ones, Claude among them:

- By an independent benchmark, "K3 demonstrated capabilities comparable to Claude's Opus-4.8 at approximately half the cost per task" (page 514). K3 is a model of China's Moonshot AI.
- Recommendation 18 asks Congress to have the Commerce Department "Restrict deployment in sensitive applications unless safeguards are demonstrated", and to "restrict or prohibit the commercial provision or deployment of designated models where identified risks cannot be adequately mitigated" (pages 653 and 654).
- Another asks Congress to "Require businesses that use such models in any part of a product or service offered in the United States" to disclose it (page 520).

Both seats at Anthropic stand in the report itself, in the bios at its end, on pages 670 and 672.

## The newest member

The commission's release of December 21, 2026 says of Laskai: Director for China at the National Security Council and Senior Advisor to the Under Secretary for Industry and Security at the Commerce Department in the Biden administration, and Senior Counsel at the Senate Banking Committee, where Laskai "advised Ranking Member Elizabeth Warren (D-MA)". Coefficient Giving has committed $1.17 billion to AI safety and policy, see [ten groups](../half_of_the_ai_money_went_to_ten_groups/), and it was started by Dustin Moskovitz and Cari Tuna. Moskovitz invested in Anthropic's first large round, see [this page](../from_anthropic_shares_to_a_footnote_in_congress/).

## Check it

```sh
python3 -IB build/count.py --check
```

It counts the members, the two seats and the ten votes again from the tables and holds every quotation on this page against them. The last line is `count: PASS`. It needs nothing but Python.

## Who read it

The twelve bios, the release and the pages of the report were read by Claude, an AI model. The rest of the report was only searched for the names.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The two cuts are from the commission's own pages, as an ordinary browser showed them on December 22, 2026, whole lines with blank paper above and below, nothing set anew. `page/CUT_KUIKEN.png` is from https://www.uscc.gov/commission-members/mike-kuiken , `page/CUT_LASKAI.png` from https://www.uscc.gov/press-releases/press-release-lorand-laskai-appointed-us-china-commission . The color under the words is ours. The hash of each page and the place of each cut are in the two files `page/CUT_KUIKEN.json` and `page/CUT_LASKAI.json`. The site prints a new form number into its pages at every visit, so a page saved today has another hash and the same words. The figures, the names and the votes come from `tables/the_twelve.tsv`. The order of the figures means nothing.
