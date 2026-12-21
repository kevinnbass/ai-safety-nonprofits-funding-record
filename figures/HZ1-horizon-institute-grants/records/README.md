# How the Horizon grant totals were calculated

The [15 grantmakers](grantmakers.tsv) in this study reported $30,511,030 for Horizon on returns covering periods ending in 2022–24. Seven organizations that sponsored donor-advised funds reported $17,928,014 of that amount, or **58.8%**.

That percentage describes the organizations reporting grants. The recipient lines leave the individual donors and source accounts unidentified. The denominator includes only these grantmakers’ reported Horizon lines. It cannot measure a share of all contributions received by Horizon.

| Giving organizations’ returns | Effective filings | Horizon lines | Reported dollars | Sponsor lines | Sponsor dollars | Share |
|---|---:|---:|---:|---:|---:|---:|
| **Main** · Period ended in 2022–24 | 43 | 17 | $30,511,030 | 7 | $17,928,014 | 58.8% |
| **Sensitivity** · IRS `TaxYr` was 2022–24 | 42 | 20 | $35,000,091 | 10 | $22,417,075 | 64.0% |

The selections overlap. **Never add them.** The same 15 organizations appear in both. Each reported line counts once within each selection. One line can combine multiple grants.

[See the figure and its reproduction instructions](../README.md).

## Read the tables

All tables are tab-separated UTF-8. Import 18-digit IRS object IDs, EINs and ZIP codes as text. Dollars are whole US dollars. Blank fields preserve missing or inapplicable values.

| File | What to look for |
|---|---|
| [Comparison](comparisons.tsv) | Population, return counts and sponsor shares with six decimal places |
| [15 grantmakers](grantmakers.tsv) | Each grantmaker’s dollars under both date rules and the difference |
| [20 grant lines](grant_lines.tsv) | Each distinct line once, with two inclusion flags, identity basis, exact purpose, XML location and IRS link. Filter `period_end_set` to `yes` for the 17 main lines. |
| [Sponsor evidence](sponsors.tsv) | The Form 990 answer, Schedule D totals and Schedule I line locations for the ten relevant filings. The Schedule D figures describe the entire organization. |
| [Return coverage](coverage.tsv) | Every grantmaker return checked for either period, including filings without a match and a superseded original |
| [Breakdowns](breakdowns.tsv) | Dates, methods, forms, grantmaker classes, individual filers and alternative recipient tests. Each percentage uses the dollars in that row alone. The categories overlap across tests. |
| [Horizon’s returns](horizon.tsv) | Contributions, support, disclosure restrictions and separate outgoing figures |
| [Exclusions checked in XML](exclusions.tsv) | Recipient identities and locations, including a repeated entry and disagreements with the search index |

## Run the reader offline

Keep this folder together. Python 3.10 or newer suffices for the included passages. Run from this folder. The first command checks [SHA256SUMS](SHA256SUMS), reads the exact passages and compares all eight recalculated tables byte for byte. It uses previously recorded group counts for the coverage totals. Only a full replay searches for additional matches across complete returns.

```sh
python3 -IB reader.py
python3 -IB reader.py --table grantmakers
python3 -IB reader.py --show 202521349349310887 'IRS990ScheduleI/RecipientTable[11481]'
python3 -IB reader.py --show 202521349349310887 IRS990ScheduleD
python3 -IB reader.py --show 202521349349310887 'IRS990ScheduleI/SupplementalInformationDetail'
```

[The reader](reader.py) prints exact XML to standard output for `--show` and the source address, member and lines to standard error. The three passages above show Fidelity’s $104,000 line, its sponsor activity and its account explanation. Use any object ID and matching `element` from the [citation map](sources/citations.tsv) or [additional headers and fields](sources/context.tsv). Bracketed ordinals and lines count from one. Byte offsets start at zero and exclude the end byte. [The passage archive](sources/passages.zip) preserves original line endings. Its XML members use `object_id/element.xml`. Schedule I notes can include consecutive supplemental records.

### Repeat the complete search

The 99 complete XMLs are external to this compact folder. The [filing map](sources/filings.tsv) gives each IRS ZIP URL, exact member path, XML byte count and SHA-256. See the [IRS Form 990 downloads page](https://www.irs.gov/charities-non-profits/form-990-series-downloads). Keep complete returns in a directory such as `xml`. Use the original internal paths, flat `OBJECTID_public.xml` names, those names followed by `.gz` or `.zip` for single-member packages, or the IRS ZIP filenames. Preserve exact ZIP member paths. ZIPs using Deflate64 require an `unzip` build with Deflate64 support. Plain XML and gzip need only Python.

```sh
python3 -IB reader.py --originals xml
python3 -IB reader.py --originals 2025_TEOS_XML_05B.zip --show 202521349349310887 'IRS990ScheduleI/RecipientTable[11481]'
```

The first command checks the complete set, re-counts schedule groups, checks cited ordinals and byte positions, and repeats the recipient search. The second checks just one filing in a locally held [IRS release ZIP](https://apps.irs.gov/pub/epostcard/990/xml/2025/2025_TEOS_XML_05B.zip). A missing or mismatched member stops the selected check. No command downloads data or modifies files.

## Which returns count

Horizon’s EIN is 87-4657441. Its 2022 return is marked initial. The main comparison uses the calendar year in which each grantmaker’s fiscal period ended. Grantmakers and Horizon can cover different months. Neither date rule establishes the date a payment arrived.

- Of 49 grantmaker XMLs in the date ranges, 48 represent distinct effective filings. The amendment in `202430459349302913` supersedes Fidelity’s `202321309349304807` for the same period. Both copies remain available.
- The two selections share 37 filings. Six periods ending in 2022 carry `TaxYr` 2021. None added a Horizon line in the checked groups.
- Five additional `TaxYr` 2024 filings ran from July 1, 2024 to June 30, 2025. Three contain grants totaling **$4,489,061**. Vanguard Charitable Endowment Program reported $4,219,061, Fidelity Investments Charitable Gift Fund $260,000 and Donor Advised Charitable Giving Inc, doing business as DAFgiving360, $10,000. National Philanthropic Trust and Good Ventures Foundation had no additional match.
- Maurice Amado Foundation has two separate periods ending in 2024. Its period ending November 30 contains $15,000. The December-only period contains no match. Giving What We Can USA and Longview report formation in 2023. Longview’s [2023 electronic notice](sources/notice.tsv) is an index lead only. Its 2024 Form 990 reports zero prior-year grants. The notice is outside the Form 990 and 990-PF counts. Coverage columns ending in “if cited” show the specific fields used to check these boundaries. Blanks in those columns make no claim about other filings.

To reproduce the total, the reader adds Form 990 Schedule I `CashGrantAmt` and Form 990-PF `Amt` in the paid-during-year group. The main selection has ten Schedule I lines totaling $18,249,040 and seven 990-PF lines totaling $12,261,990. Schedule I noncash fields on the selected lines are zero or blank. The private foundation entries lack a separate cash breakdown. Future approvals are checked separately and excluded. None matched. Assistance type and accounting method are different fields. Twelve main lines came from accrual filers, five from cash-basis filers.

### Identity and sponsorship

Across the two overlapping selections, all 13 distinct Schedule I lines carry Horizon’s EIN, including Longview’s plural “Services.” Seven foundation lines lack a recipient EIN. Six use the legal name and a street corroborated by Horizon’s returns or an EIN-bearing grant. The two identity source columns identify the EIN-bearing line or the corroborating address. The mission source ID points to the 2023 ActivityOrMissionDesc element. The Good Ventures address on 1638 R Street also appears on Open Philanthropy Action Fund’s line. The 1333 New Hampshire Avenue entries omit the floor shown in Horizon’s 2022 return.

**The $74,000 Waking Up Foundation grant is an inferred match.** It lists the recipient as “HORIZON INSTITUTE OF PUBLIC SERVICE” with status “EOF” and no recipient EIN. Horizon’s legal name has “FOR” in place of “OF.” The street and suite match Horizon’s own 2023 return, and the grant purpose appears in Horizon’s mission statement. Requiring the exact name or EIN gives $30,437,030 and 58.901982% by period end, or $34,926,091 and 64.184323% by tax year.

Compare the three passages behind that inference with these commands from the `records` folder.

```sh
python3 -IB reader.py --show 202433199349103718 'IRS990PF/SupplementaryInformationGrp/GrantOrContributionPdDurYrGrp[6]'
python3 -IB reader.py --show 202441209349301334 ReturnHeader
python3 -IB reader.py --show 202441209349301334 ActivityOrMissionDesc
```

To count as a sponsor here, an organization must file Form 990, answer the donor-advised fund question affirmatively and report both a positive fund count and positive donor-advised grants on Schedule D. The similarly named field on Form 990-PF alone cannot qualify a foundation. The other two groups in the main selection are private foundations at $12,261,990 and other Form 990 filers at $321,026.

Four sponsors also reported grants from other accounts. Their Horizon lines total $10,095,782 in the main selection. The other three left the other-account grant amount blank. A blank cannot establish the source of a specific payment. Fidelity says a recipient total can combine multiple giving accounts and other grants. Vanguard reserves final authority to its board.

National Philanthropic Trust’s Schedule D reports $5,563,257,811 in donor-advised grants and its main form reports $5,563,257,810 in current-year grants and similar payments. Both figures remain as filed. Its $7,527,232 Horizon entry comes directly from Schedule I and says “HEALTH.” Silicon Valley Community Foundation’s line says “Education.” Only Giving What We Can USA’s $104,741 purpose explicitly names AI. It also names biotechnology. The filings cannot assign all these grants to AI policy, a specific fellowship or a placement.

### Horizon’s own record

Horizon reported **$28,428,575 in calendar-year contributions** for 2022–24 on the accrual basis. The 2024 Schedule A cumulative gifts figure confirms that sum. Investment income and the distinct total and public support measures appear separately. Each public Schedule B restricts contributor names and amounts. The main grantmaker total exceeds Horizon’s reported contributions by $2,082,455. The records do not explain that difference or date the receipt of each grant. The difference alone cannot establish missing funds or duplicate payments.

Horizon’s [supporter disclosure](https://horizonpublicservice.org/about-us/#supporters) says no single donor or foundation provides a majority and that it accepts no government or corporate funds. A combined share across seven grantmakers is compatible with that statement. The [program](https://horizonpublicservice.org/programs/become-a-fellow/) covers multiple technologies and potential hosts. The [saved website sections](sources/website.tsv) give the wording, dates and hashes.

The annual individual fellowship counts of 66 and 38 for 2023 and 2024 cannot establish unique people across years or congressional placements. In 2023, Horizon’s domestic organization expense exceeds its listed organization grants by $4,545. The 2024 expense reconciliation reports a $48,241 refund of prior-year grants. Neither identifies a payer for an incoming grant.

## Coverage and open limits

The [original search conditions](sources/screen.sql) applied to an index of grant entries extracted from IRS filings. The query uses a generic table name here. The [candidate table](sources/screen.tsv) preserves public fields for all 906 results in their saved order, with screening decisions. The search identified 17 Horizon lines. The officer index and the index of complete returns located the five later returns missing from both the saved consolidated index and the grant extract. The three additional grant lines come from those returns’ XML. The [Longview notice](sources/notice.tsv) came from an index of Form 990-N filings. The original notice archive was not separately checked.

Of 889 exclusions, the XML check covered all nine at or above $500,000, 12 additional close cases and 32 drawn without replacement from the remaining 868 using seed `43220261220`. Close cases included recipient ZIP codes beginning 20009 or 20036 and names containing “Government Affairs.” The random sample contained no mistaken exclusions. The exact two-sided 95% confidence interval still allows 0–92 mistaken exclusions among those 868 candidates. The other 836 received name and EIN screening only.

Three Horizon Government Affairs LLC records have different purposes in the locator and the XML. Both texts appear in the exclusions table. One $70 Horizons Greater Washington record matches three indistinguishable XML positions. All three are preserved. No unique ordinal is assigned to that search record.

The 15 organizations define the scope. No conclusion follows about unknown grantmakers, direct gifts, predecessor projects, other intermediaries, nonfilers, later filings or comparisons with other recipients. The reader reproduces this saved set only.

[Member metadata](sources/members.tsv) includes compressed payload offsets, checksums and scan counts. The compressed end byte is inclusive. The [archive list](sources/archives.tsv) records 30 matching size checks. The IRS listing linked 29 of those ZIPs. The remaining 2022 batch 02A supplied exclusions only. See [index exceptions](sources/index_exceptions.tsv) for incorrect batch and form labels and missing index entries. Use exact members over historical index guesses. The [source inventory](sources/inputs.tsv) identifies each accompanying file and its SHA-256 digest.

The archive size checks on December 20, 2026 compared the reported lengths with the saved files. The first request to compare bytes 186355253–186360298 of `2025_TEOS_XML_11D.zip` returned an HTTP 302 redirect to the IRS 404 page before any payload bytes were read. Matching lengths cannot establish that the current remote contents agree. The original archive retrieval dates, independent comparisons of the remote payloads and whole-ZIP hashes remain unavailable. The XML, member and excerpt hashes here refer to the saved records.
