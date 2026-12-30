# $50.8 million to predict the future, $23 million for a manor house

Coefficient Giving, a charity that pays for AI safety, lists 36 grants under "Forecasting": $50,777,035. On Dec. 23, 2021 it committed $23,212,677 to buy, renovate and run a manor house near Oxford, twice what all forecasting had got until then. The charity that got the money sold the house in November 2025 for £5.95 million, about $8 million.

![$50.8 million to predict the future, $23 million for a manor house](CARD.png)

## The rows behind it

- [EVIDENCE.tsv](EVIDENCE.tsv): every word and number on the card, the exact words of its source, the address and the place in it.
- [tables/forecasting_grants.tsv](tables/forecasting_grants.tsv): all 36 forecasting grants with day, amount and address
- [tables/house.tsv](tables/house.tsv): the grant for the house and the sale, with the exchange rate

## What stands against it

The same list stands alone in [LIMITS.md](LIMITS.md).

- The $23.2 million is not the price of the house. It was for buying, renovating and running it, so the gap to $8 million is not a loss of that size.
- The funder named a sale as possible: "if it turns out to be less cost-effective than alternatives, proceeds from a sale will be used to support EVF's ongoing operations".
- The list says only "Event Venue". That this is the house rests on Civil Society News, Feb. 22, 2023, which quotes the funder's page.
- The accounts give the month of the sale and £6 million. The £5.95 million is the figure of Civil Society News.
- Forecasting is also paid for with pandemics and wars in mind, not only AI.

## Sources

- Coefficient Giving, list of grants, saved Sept. 11, 2026: https://coefficientgiving.org/grants/
- Civil Society News, Feb. 22, 2023, on the purchase: https://www.civilsociety.co.uk/news/15m-oxford-property-purchase-not-funded-by-failed-crypto-platform-says-charity.html
- Civil Society News, Feb. 17, 2026, on the sale: https://www.civilsociety.co.uk/news/historic-manor-house-sold-by-crypto-backed-charity-for-under-6m-amid-closure-plans.html
- Effective Ventures Foundation, accounts to June 30, 2025, page 7 of the file: https://register-of-charities.charitycommission.gov.uk/en/charity-search/-/charity-details/5026843/accounts-and-annual-returns
- Federal Reserve, pound to dollar, the 18 daily rates of November 2025: https://www.federalreserve.gov/releases/h10/hist/dat00_uk.htm

We link the pages and don't copy them here. `SOURCES_SHA256.txt` has the sum of each copy we read.

## Make it again

Python 3 with Pillow. The programs in `code/` read the saved sources from a folder `papers/`: save the pages above there under the names in `SOURCES_SHA256.txt`. The type is Source Serif and Inter Tight or any close pair, in `fonts/`. Then `python3 -I code/make_tables.py`, `code/draw_card.py`, `code/check.py`.
