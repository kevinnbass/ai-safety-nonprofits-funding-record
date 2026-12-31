#!/usr/bin/env python3
"""Draw the second or the third card of this page again. The words are in build/cards.json, the sums in tables/grants.tsv.

    python3 -IB build/draw.py OUT.png                 CARD__v2.png, the chart of the 13 grants
    python3 -IB build/draw.py OUT.png CARD__v3.png    the passage from the charity's own page"""
import csv
from functools import lru_cache
from io import BytesIO
import json
from pathlib import Path
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFont

BUILD = Path(__file__).resolve().parent
PAPER, INK, INK2, MUTED, LINE, ACCENT, ACCENT_TEXT, YELLOW = "#faf9f5", "#141413", "#4a4843", "#77736a", "#e1dcd0", "#c96442", "#9a3e20", (255, 226, 122)
WIDE, MARGIN, INNER, TALL = 2000, 90, 1820, 1.25


@lru_cache(None)
def font(name, size, *axes):
    f = ImageFont.truetype(str(BUILD / "fonts" / name), size)
    f.set_variation_by_axes(list(axes))
    return f


def inter(size, weight=400):
    return font("inter.woff2", size, min(32, max(14, size)), weight)


def serif(size):
    return font("newsreader.woff2", size, 650, 72)


def wrap(text, f, width):
    """Lines no wider than width, or None when one word alone is wider."""
    out, line = [], ""
    for word in text.split():
        longer = (line + " " + word).strip()
        if f.getlength(longer) <= width:
            line = longer
        else:
            out.append(line)
            line = word
    out.append(line)
    return out if max(map(f.getlength, out)) <= width else None


def lines(text, f):
    """As few lines as fit, and those as even as they get."""
    best, low, high = wrap(text, f, INNER), INNER * .5, INNER
    if len(best) > 1:
        for _ in range(10):
            middle = (low + high) / 2
            tried = wrap(text, f, middle)
            if tried and len(tried) <= len(best):
                high, best = middle, tried
            else:
                low = middle
    return best


class Card:
    def __init__(self):
        self.image = Image.new("RGB", (WIDE, 9000), PAPER)
        self.pen = ImageDraw.Draw(self.image)
        self.y = 78

    def text(self, text, f, fill, height):
        for line in lines(text, f):
            self.pen.text((MARGIN, self.y), line, font=f, fill=fill)
            self.y += round(f.size * height)

    def rule(self):
        self.pen.rectangle([MARGIN, self.y, WIDE - MARGIN, self.y + 3], fill=LINE)
        self.y += 4

    def done(self):
        return self.image.crop((0, 0, WIDE, self.y + 66))


def chart(c):
    with open(BUILD.parent / "tables/grants.tsv", encoding="utf-8", newline="") as f:
        usd = {r["record_id"]: int(r["usd"]) for r in csv.DictReader(f, delimiter="\t") if r["counted"] == "yes"}
    if sorted(usd) != sorted(r["record_id"] for r in c["rows"]):
        raise SystemExit("the rows of the chart are not the counted rows of tables/grants.tsv")
    for bar, step, size in ((74, 34, 54), (56, 24, 50), (44, 16, 48)):                # smaller bars until the card is not too tall
        card = Card()
        card.text(c["top"], serif(104), INK, 1.08)
        card.y += 16
        card.text(c["below"].replace("{sum}", f"${sum(usd.values()):,}").replace("{n}", str(len(usd))), inter(50), INK2, 1.3)
        card.y += 24
        card.rule()
        card.y += 28
        bold = inter(size + 4, 700)
        room = max(bold.getlength(f"${v:,}") for v in usd.values()) + 30
        for r in c["rows"]:
            v, red = usd[r["record_id"]], r.get("red", False)
            card.text(r["label"], inter(size, 600 if red else 500), ACCENT_TEXT if red else INK, 1.25)
            card.y += 4
            w = max(4, (INNER - room) * v / max(usd.values()))
            card.pen.rectangle([MARGIN, card.y, MARGIN + w, card.y + bar], fill=ACCENT if red else INK2)
            card.pen.text((MARGIN + w + 22, card.y + bar / 2), f"${v:,}", font=bold, fill=INK, anchor="lm")
            card.y += bar + step
        card.rule()
        card.y += 22
        card.text(c["foot"], inter(48), MUTED, 1.32)
        if card.y + 66 <= TALL * WIDE:
            return card.done()
    raise SystemExit("the card is too tall")


def passage(c):
    cut = Image.open(BUILD / "passage.png").convert("RGB")
    tint = Image.new("RGB", cut.size, "white")
    for box in c["marks"]:
        ImageDraw.Draw(tint).rectangle(box, fill=YELLOW)
    cut = ImageChops.multiply(cut, tint)
    card = Card()
    card.text(c["top"], inter(60, 600), INK2, 1.2)
    card.y += 14
    card.rule()
    card.y += 40
    w = INNER - 60
    cut = cut.resize((w, round(cut.height * w / cut.width)), Image.LANCZOS)
    card.pen.rectangle([MARGIN, card.y, WIDE - MARGIN, card.y + cut.height + 60], fill=cut.getpixel((2, 2)), outline=LINE, width=4)
    card.image.paste(cut, (MARGIN + 30, card.y + 30))
    card.y += cut.height + 60 + 26 + 22
    card.text(c["below"], serif(84), INK, 1.1)
    card.y += 14
    card.text(c["foot"], inter(48), MUTED, 1.35)
    return card.done()


def cards():
    """Both cards as the bytes of their files."""
    said, out = json.loads((BUILD / "cards.json").read_text(encoding="utf-8")), {}
    for name, draw in (("CARD__v2.png", chart), ("CARD__v3.png", passage)):
        data = BytesIO()
        draw(said[name]).save(data, format="PNG")
        out[name] = data.getvalue()
    return out


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or sys.argv[1].startswith("-") or sys.argv[2:] not in ([], ["CARD__v2.png"], ["CARD__v3.png"]):
        raise SystemExit(__doc__)
    Path(sys.argv[1]).write_bytes(cards()[(sys.argv[2:] or ["CARD__v2.png"])[0]])
