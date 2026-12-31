# Coefficient Giving committed $70 million to a charity set up by the Gates Foundation, and the foundation $10 million to Coefficient Giving

![Two large numbers side by side, $70 million from Coefficient Giving and $10 million from the Gates Foundation](CARD.png)

**A second card, one point only:**

![Coefficient Giving and the Gates charities committed millions to each other](CARD__v2.png)

[That card in words](ALT__v2.txt). Draw it again: `python build/bigcard.py build/card_v2.json CARD__v2.png`.

On February 7, 2023 Coefficient Giving, then called Open Philanthropy, committed $70,050,000 in three grants to Gates Philanthropy Partners: $40,050,000 for a tuberculosis vaccine candidate, $25,000,000 for the production of cholera vaccine and $5,000,000 for education.

In July 2024 the Gates Foundation committed $10,000,000 to Coefficient Giving Advisors, Inc. "To support the Lead Exposure Action Fund (LEAF) and its key objectives of accelerating progress towards a world free of lead exposure for women and children".

Gates Philanthropy Partners says on its own page that it "was established by the Gates Foundation to harness the enthusiasm of individual donors who wanted to give alongside the foundation".

| From | To | Committed | Sum | For |
| --- | --- | --- | ---: | --- |
| Coefficient Giving | Gates Philanthropy Partners | 2023-02-07 | $40,050,000 | Tuberculosis Vaccine Candidate |
| Coefficient Giving | Gates Philanthropy Partners | 2023-02-07 | $25,000,000 | Oral Cholera Vaccine Production |
| Coefficient Giving | Gates Philanthropy Partners | 2023-02-07 | $5,000,000 | Global Education Regranting |
| Gates Foundation | Coefficient Giving Advisors, Inc. | 2024-07 | $10,000,000 | To support the Lead Exposure Action Fund (LEAF) and its key objectives of accelerating progress towards a world free of lead exposure for women and children |

- **The tables behind the card:**
  - [grants.tsv](tables/grants.tsv): the four grants
  - [words.tsv](tables/words.tsv): the words quoted here and where they stand
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Coefficient Giving, the public list of grants, all years, read December 21, 2026: https://coefficientgiving.org/grants/
  - Gates Foundation, committed grants, the download of the whole list, "Updated 1 December, 2026": https://www.gatesfoundation.org/about/committed-grants/download
  - Gates Philanthropy Partners, About, read December 22, 2026, Central time: https://www.gatesphilanthropypartners.org/about/
- **What it does not show:** that one grant was made because of the other. See [LIMITS.md](LIMITS.md).

## Check it

```sh
python3 -IB build/count.py --check
```

It counts every number of this page again from the tables, apart from the program that drew the card. The last line is `count: PASS`. It needs nothing but Python.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, makes the numbers, the card and this page again and compares them. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The rules behind every number are in [REPRODUCE.md](REPRODUCE.md).
