# Grants to the Horizon Institute for Public Service

Fifteen identified grantmakers reported **$30,511,030** in grants to Horizon on IRS returns for periods ending in 2022 through 2024. Seven organizations that sponsored donor-advised funds reported **$17,928,014**, or **58.8%**, of those dollars.

The grant entries identify the organizations reporting the grants. They leave the underlying donors and accounts unidentified. The share that came from donor-advised accounts remains unknown.

The description of the program comes from Horizon’s own website. The [Fellowship section of its home page](records/sources/website.tsv), saved December 20, 2026, says Horizon “trains and places fully-funded fellows at federal agencies, congressional offices, and think tanks.” The grants in the filings went to the institute. They do not show which program or fellowship each grant paid for.

![Horizon places fully funded fellows in congressional offices. Seven sponsors of donor-advised funds reported $17.9 million in grants to Horizon. Those entries do not name the underlying donors. That is 58.8% of the $30,511,030 in grants to Horizon reported by 15 identified grantmakers. A table lists the seven sponsors, from National Philanthropic Trust at $7,527,232 to Morgan Stanley Global Impact Funding Trust at $5,000. The entries don’t say whether the grants came from donor-advised accounts or paid for a particular fellowship. The source is 43 IRS Forms 990 and 990-PF for periods ending in 2022 through 2024.](Horizon.png)

Sources: the grantmakers' IRS returns, from the IRS's public e-file archives (for example https://apps.irs.gov/pub/epostcard/990/xml/2023/2023_TEOS_XML_02A.zip; every return with its archive address is in [the list of sources, records/sources/filings.tsv](records/sources/filings.tsv)), and Horizon's home page, https://horizonpublicservice.org/ ([records/sources/website.tsv](records/sources/website.tsv)).

## What went into the percentage

The [43 effective returns](records/coverage.tsv) contain [17 entries for Horizon](records/grant_lines.tsv) under the period-end rule. Filter both tables to `period_end_set = yes`. A recipient entry can combine several grants.

| Grantmakers | Organizations | Entries | Grants reported for Horizon |
|---|---:|---:|---:|
| Donor-advised fund sponsors | 7 | 7 | $17,928,014 |
| Private foundations | 5 | 7 | $12,261,990 |
| Other Form 990 filers | 3 | 3 | $321,026 |
| **Total** | **15** | **17** | **$30,511,030** |

Each of the [seven sponsors](records/sponsors.tsv) answered the Form 990 donor-advised fund question affirmatively and reported positive fund counts and grants in Schedule D’s donor-advised column. Four also reported grants from other accounts. Fidelity explains on Schedule I that it can combine donations from many accounts and other grants under a single recipient.

The denominator covers [these 15 grantmakers](records/grantmakers.tsv) only. It cannot establish Horizon’s total funding. [Horizon’s own returns](records/horizon.tsv) show $28,428,575 in accrual-basis contributions for the three calendar years. The records do not reconcile the $2,082,455 difference or establish when Horizon received the grants. In its [supporter disclosure saved December 20, 2026](records/sources/website.tsv), Horizon says no single donor or foundation provides a majority of its funding. A combined figure for seven organizations is consistent with that statement. The filings do not show how much went to AI policy work, a particular fellowship or a placement.

## Two choices that affect the result

**Recipient identity.** Waking Up Foundation’s $74,000 entry names “HORIZON INSTITUTE OF PUBLIC SERVICE” and omits the recipient’s tax ID. Horizon uses “FOR” where the entry says “OF.” The address, suite and grant purpose match Horizon’s 2023 return. Including it is an inference. [Excluding it](records/breakdowns.tsv) leaves $30,437,030 across 14 grantmakers, with the seven sponsors at 58.9%.

**Dates.** Selecting IRS tax years 2022 through 2024 instead includes three additional Horizon entries from returns ending June 30, 2025. The same 15 grantmakers then report $35,000,091, including $22,417,075 from the seven sponsors, or 64.0%. The [two selections](records/comparisons.tsv) overlap. Never add them.

## Check the records offline

Run these commands from this folder with Python 3.10 or later. All three need only the standard library. The last command shows the $74,000 entry as filed.

```sh
python3 -IB reproduce.py --data-only
python3 -IB records/reader.py --table grantmakers
python3 -IB records/reader.py --show 202433199349103718 'IRS990PF/SupplementaryInformationGrp/GrantOrContributionPdDurYrGrp[6]'
```

The [reader guide](records/README.md) explains the inclusion rules, exclusions, account limits and [Horizon’s program descriptions](records/sources/website.tsv). It shows how to inspect the exact passages, including Fidelity’s explanation, and how to repeat the search with the [99 complete IRS returns](records/sources/filings.tsv).

In the [filings](records/sources/filings.tsv) and [coverage](records/coverage.tsv) tables, `no lake index row` means the return was missing from the saved consolidated index but available in the IRS XML files.

If you have the complete returns in a folder named `xml`, run `python3 -IB reproduce.py --data-only --originals xml`.

The [passage archive](records/sources/passages.zip) contains selected XML and website excerpts. Offline checks recalculate eight tables and the figure data from those passages and the saved search results. Only a run with all 99 original returns repeats the search of the complete schedules. The [archive size checks](records/sources/archives.tsv) matched, but the first remote byte request redirected to the IRS 404 page. Current remote contents, original download times and whole-archive hashes remain unconfirmed.

## Reproduce the figure

With Pillow installed, run the first command to compare the recalculated data, all figure elements and the PNG byte for byte in memory. The second saves a separate copy and three smaller previews in a new folder called `preview`.

```sh
python3 -IB reproduce.py
python3 -IB draw.py preview
```

The reference rendering used Python 3.14.4, Pillow 12.1.1, FreeType 2.14.2, RAQM 0.10.4 and zlib 1.3.1. Pillow needs RAQM and FreeType with WOFF2 and variable font support. Other library builds can change the rasterization or PNG compression. The [Inter](fonts/inter-license.txt) and [Newsreader](fonts/newsreader-license.txt) fonts and their licenses are included.

[reproduce.py](reproduce.py) derives [data.json](data.json) from the reader’s tables. Each fragment path points inside `records/sources/passages.zip`. [marks.json](marks.json) connects the chart labels, values and bar to those records. To change the layout, edit [draw.py](draw.py) in a working copy and choose a fresh output folder. The [file inventory](MANIFEST.tsv) and [checksums](SHA256SUMS.txt) cover the original files except those two inventories.
