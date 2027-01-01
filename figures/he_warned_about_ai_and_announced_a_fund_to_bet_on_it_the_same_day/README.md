# He warned about AI and announced a fund to bet on it the same day

**On June 4, 2024, Leopold Aschenbrenner published an essay that said AI would get so powerful that the government would have to step in. The same day he announced an investment firm to bet on that kind of AI. Two years later the fund reported $20.2 billion in U.S. stocks and options. In July 2026 it lost 67 percent in one month by its own unaudited estimate, and it was still up 88.5 percent for 2026 through September.**

![The fund's reported U.S. stocks and call options at the end of each quarter: $0.3 billion in December 2024, $20.2 billion in June 2026, $1.6 billion in September 2026](CARD.png)

## In his words
| Day | Words | Where |
|---|---|---|
| June 2024 | "one way or another, the USG will be at the helm" (USG is the U.S. government) | essay, PDF page 142 |
| June 2024 | "In any case, my main claim is not normative, but descriptive." | essay, PDF page 143 |
| June 4, 2024 | "Part of the answer is just that done right, there's a lot of money to be made." | podcast, 4:08:18 |
| June 4, 2024 | "The other reason is just some amount of freedom and independence." | podcast, 4:08:18 |
| June 4, 2024 | "Obviously, not blowing up is task number one and two." | podcast, 4:10:58 |
| July 30, 2026 | "We came closer to permanent capital impairment than is acceptable to us." | letter to investors |

## What the fund reported
| End of | Stocks | Options that gain when a stock rises | On the card | Options that gain when a stock falls | Whole report |
|---|---|---|---|---|---|
| Dec. 2024 | $0.25 billion | 0 | 0.3 | 0 | $0.25 billion |
| March 2025 | $0.55 billion | $0.46 billion | 1.0 | 0 | $1.01 billion |
| June 2025 | $1.10 billion | $0.45 billion | 1.6 | $0.57 billion | $2.12 billion |
| Sept. 2025 | $2.24 billion | $1.01 billion | 3.3 | $0.89 billion | $4.14 billion |
| Dec. 2025 | $3.91 billion | $1.59 billion | 5.5 | $0.01 billion | $5.52 billion |
| March 2026 | $3.86 billion | $1.36 billion | 5.2 | $8.46 billion | $13.68 billion |
| June 2026 | $20.17 billion | $0.07 billion | 20.2 | $0.01 billion | $20.24 billion |
| Sept. 2026 | $0.53 billion | $1.04 billion | 1.6 | 0 | $1.58 billion |

- **Three of the first six companies sell electricity:** Vistra, Talen and Constellation (`tables/2_first_report_december_31_2024.tsv`).
- **66 investors** had put $1,025,510,000 into the main fund by the form of December 29, 2025 (`sources/form_d.tsv`).
- **The drop to September 2026 is mostly positions that were gone.** At June prices, 97 percent of what the fund held on June 30 was no longer there on September 30 (`tables/3_what_was_left_of_june_2026_in_september.tsv`).

## How to check
`python3 build/count.py --check` makes the tables again from `sources/`, adds up the lines of three reports, compares all eight with a second copy, and stops on a changed number. `python3 build/count.py` writes the tables. `python3 build/draw.py` draws the card (needs Pillow). Addresses, days and checksums are in `sources.tsv`.

What speaks against a big reading: `LIMITS.md`.
