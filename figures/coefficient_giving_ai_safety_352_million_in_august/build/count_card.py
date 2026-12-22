"""What the card says, from tables/announcement.tsv (the charity's own words, line by line) and tables/grants_index.tsv (its public list of grants).
The sums for 2024, 2025, August 2026 and the forecast are the charity's own and are read out of its sentences."""
import re

from words import million, need, rows, rule, text

TABLES = ("announcement", "grants_index", "summary")
AI = "Navigating Transformative AI"


def sums(tables):
    say = {r["row"]: r for r in rows(tables["announcement"])}
    want = {"A1": ("In 2024", "2024"), "A2": ("In 2025", "2025"), "A3": ("In August alone", "August 2026")}
    out = {}
    for row, (start, what) in want.items():
        words = say[row]["words_on_the_page"]
        found = re.search(re.escape(start) + r"\b[^$]*\$(\d+) million", words)
        need(found and say[row]["what"] == what and int(found[1]) * 10**6 == int(say[row]["usd"]), "a sum is not the one in the charity's sentence: " + row)
        out[what] = int(say[row]["usd"])
    need("on track to commit over $1 billion" in say["A4"]["words_on_the_page"], "no forecast")
    of_ai = [r for r in rows(tables["grants_index"]) if AI in [x.strip() for x in r["focus_area"].split(";")]]
    need(len(of_ai) == int(next(r["value"] for r in rows(tables["summary"]) if r["what"] == "AI grants")), "the count differs from tables/summary.tsv")
    august = [r for r in of_ai if r["award_date_utc"].startswith("2026-08-")]
    return out, sum(int(float(r["amount_usd"])) for r in august), len(august)


def quotation(tables):
    """Two sentences that follow each other on the page, word for word."""
    say = {r["row"]: r["words_on_the_page"] for r in rows(tables["announcement"])}
    return tuple(say[k].replace("'", "’") for k in ("A2", "A3"))


def card(tables, pictures=None):
    s, listed, number = sums(tables)
    need(s["August 2026"] >= s["2025"] and listed < s["August 2026"] // 4, "a sentence of the card does not hold")
    side = lambda label, value, color: dict(label=label, value=million(value), color=color, note="", parts=[])
    row = lambda label, value, usd, tone, strong=False: dict(label=label, value=value, usd=usd, tone=tone, strong=strong)
    blocks = [text("Coefficient Giving", 40, (190, 150), face="serif"),
              text("Launched by Dustin Moskovitz and Cari Tuna. Money committed to AI safety.", 70, (84, 74), color="body"),
              dict(kind="pair", bars=False, after=60, sides=[side("All of 2025", s["2025"], "ink"), side("August 2026 alone", s["August 2026"], "emphasis")]),
              text("Committed, can run over several years.", 50, (92, 84), "medium"),
              rule(40), dict(kind="bars", full=10**9, after=34, rows=[row("2024", million(s["2024"]), s["2024"], "grey"), row("2025", million(s["2025"]), s["2025"], "ink"),
                                                                    row("August 2026 alone", million(s["August 2026"]), s["August 2026"], "accent", True), row("2026: its own forecast", "over $1 billion", 10**9, "open")]),
              rule(44)]
    if pictures:
        import json
        cut = json.loads(pictures["CUT.json"])
        blocks += [dict(kind="picture", file="CUT.png", marks=cut["marks"], words=cut["marked_words"], where="In its own words, Sept. 9, 2026", after=50)]
    else:                                                                   # no picture of the page: its two sentences as a plain quotation, set in the card's own type
        first, second = quotation(tables)
        blocks += [text("In its own words, Sept. 9, 2026", 40, (80, 76), color="body"), text("“" + first, 30, (112, 96), color="body", lines=4, face="serif"), text(second + "”", 56, (124, 100), color="emphasis", lines=3, face="serif"), rule(44)]
    return blocks + [text("Dustin Moskovitz took part in Anthropic’s Series A, May 28, 2021.", 34, (84, 76), "bold"),
                     text(f"Its public list runs behind. It shows {million(listed)} of that August.", 32, (80, 74), color="body"),
                     text("Committed means grants formally recommended, not paid. Technical AI safety, security and fieldbuilding. Coefficient Giving, Sept. 9, 2026.", 0, (76, 70), color="body", lines=2)]


ALT = "Two numbers side by side. Below them four bars on one scale: 2024, 2025, August 2026 alone, and an open, striped bar for the forecast."


def rules(tables, pictures):
    import json
    s, listed, number = sums(tables)
    if pictures:
        cut = json.loads(pictures["CUT.json"])
        shown = f"""`page/CUT.png` is the page's own passage. {cut['how']} The tint marks: "{cut['marked_words']}"."""
    else:
        shown = "The quotation is two sentences that follow each other on the page, rows A2 and A3, word for word, set in the card's own type. It is no picture of the page."
    return f"""# The rules behind the card

- The sums for 2024 (${s['2024']:,}), 2025 (${s['2025']:,}) and August 2026 (${s['August 2026']:,}) are the charity's own, from its announcement of September 9, 2026, rows A1 to A3 of `tables/announcement.tsv`. They cannot be recounted from its public list.
- The striped bar is its own forecast for 2026, "on track to commit over $1 billion". It is drawn to $1,000,000,000 and left open on the right, because the charity says "over".
- "Committed" is the charity's word, row A5: "{next(r['words_on_the_page'] for r in rows(tables['announcement']) if r['row'] == 'A5')}"
- "Its public list" is `tables/grants_index.tsv`, as read on December 21, 2026. It has {number} grants under "{AI}" with a date in August 2026, ${listed:,} together.
- "Launched by" is from the letter of Cari Tuna and Dustin Moskovitz at Good Ventures, "Series A" from Anthropic's own page of May 28, 2021. Addresses and hashes are in `sources.tsv`.
- {shown}

`build/count.py --check` recounts the tables of the public list. `build/redraw.py` reads the sums again with the rules in `build/count_card.py`, draws the card and compares.
"""
