"""What the card says, added up from tables/ai_grants.tsv, one row a grant of the charity's own public list, and held against tables/ten_groups.tsv and tables/all_names.tsv.
Names are counted as the list prints them."""
from words import fixed, million, need, rows, rule, text

TABLES = ("ai_grants", "ten_groups", "all_names", "their_own_words", "other_ways")
TEN = 10


def sums(tables):
    grants, ten, names, words, ways = (rows(tables[n]) for n in TABLES)
    need(len({g["record_id"] for g in grants}) == len(grants), "a grant twice")
    by = {}
    for g in grants:
        need(int(g["amount_usd"]) >= 0, "a grant below zero")
        by[g["grantee"]] = by.get(g["grantee"], 0) + int(g["amount_usd"])
    order = sorted(by.items(), key=lambda x: (-x[1], x[0]))
    need([(n["grantee"], int(n["usd"])) for n in names] == order, "the count differs from tables/all_names.tsv")
    need([(n["grantee"], int(n["usd"])) for n in ten] == order[:TEN], "the count differs from tables/ten_groups.tsv")
    own = {w["grantee"] for w in words if w["on_governments"]}
    need(own <= {n for n, _ in order[:TEN]}, "words of a group that is not among the ten")
    whole, first = sum(by.values()), sum(v for _, v in order[:TEN])
    need(fixed(100 * first / whole, "1") in (50, 51) and first * 2 >= whole, "not half")
    need(any(int(w["ten_usd"]) == first and int(w["all_usd"]) == whole for w in ways), "the sums differ from tables/other_ways.tsv")
    return order, first, whole, own, len(grants)


def card(tables, pictures=None):
    order, first, whole, own, _ = sums(tables)
    tenth = lambda v: f"${fixed(v / 1e6, '.1')} million"
    return [text("Half of Coefficient Giving's AI money went to ten groups", 66, (164, 140), "bold", lines=2),
            text(million(first), 44, (340, 280), color="emphasis", face="serif"),
            text(f"of the ${fixed(whole / 1e6, '1'):,} million it has committed to AI", 76, (104, 92), color="body"),
            dict(kind="whole", height=1700, after=56, rows=[dict(label=n, value=tenth(v), usd=v, mark=n in own) for n, v in order[:TEN]], rest=dict(label=f"{len(order) - TEN} other names", usd=whole - first),
                 key="Writes on its own website that it advises, informs or works with governments"),
            text("Grants committed, on the charity's own public list, read Dec. 21, 2026.", 0, (76, 68), color="body")]


ALT = "A large sum, then one shape for all the money. Its left half is a stack of ten blocks, one for each group and as high as its sum. Its right half is a single pale block."


def rules(tables, pictures=None):
    order, first, whole, own, count = sums(tables)
    return f"""# The rules behind the card

- The numbers come from the charity's own public list of grants, read on December 21, 2026: every grant with the AI label, {count} grants to {len(order)} names, ${whole:,} in all (`tables/ai_grants.tsv`). A grant counts in full in the sum that the list prints.
- "Committed" is the charity's word. It is not proof that the money was paid, and a grant can run over several years.
- "Ten groups" are the ten names with the largest sums, ${first:,} together, {100 * first / whole:.1f}% of the whole. Names are counted as the list prints them. `tables/other_ways.tsv` counts the share in other ways.
- The shape is the whole sum. The ten blocks and the pale block have areas true to their sums: the stack is {100 * first / whole:.1f}% of the width, and each block is as high as its part of the ten. Under it stands no other scale.
- "{len(order) - TEN} other names" is every other recipient on the list, ${whole - first:,} together (`tables/all_names.tsv`).
- A dot stands at the {len(own)} groups for which a sentence of their own website is in `tables/their_own_words.tsv`, with page, day and hash. For the other {TEN - len(own)} no page was read, so a missing dot says nothing about them.

`build/count.py --check` counts every table again from the list. `build/redraw.py` counts them with the rules in `build/count_card.py`, draws the card and compares.
"""
