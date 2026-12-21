"""Draw the Horizon card from data.json and the two bundled typefaces, entirely offline."""
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT, EDGE = 3000, 3694, 135
RIGHT = WIDTH - EDGE
IMAGES = ("Horizon.png", "Horizon-1200.png", "Horizon-430.png", "Horizon-390.png")
STYLE = {
    "paper": "#faf9f5", "ink": "#141413", "secondary": "#4a4843", "muted": "#77736a",
    "line": "#e1dcd0", "accent": "#c96442", "emphasis": "#9a3e20",
    # Family, size in pixels, weight, optical size, colour, tracking.
    "kicker": ("inter", 80, 630, 16, "muted", 11),
    "headline": ("newsreader", 184, 650, 36, "ink", 0),
    "subhead": ("inter", 109, 550, 22, "secondary", 0),
    "lede": ("inter", 140, 640, 28, "ink", 0),
    "hero": ("newsreader", 390, 650, 48, "ink", 0),
    "fraction": ("inter", 96, 680, 21, "emphasis", 0),
    "description": ("inter", 96, 470, 21, "secondary", 0),
    "column": ("inter", 82, 630, 18, "secondary", 0),
    "name": ("inter", 95, 460, 22, "ink", 0),
    "value": ("inter", 97, 640, 22, "ink", 0),
    "note": ("inter", 86, 580, 18, "secondary", 0),
    "source": ("inter", 82, 450, 18, "muted", 0),
}
SPONSOR = "DAF sponsor"


def check(ok, message):
    if not ok:
        raise ValueError(message)


@lru_cache(maxsize=None)
def font(style):
    family, size, weight, optical, _, _ = STYLE[style]
    f = ImageFont.truetype(str(ROOT / "fonts" / (family + ".woff2")), size)
    axes = f.get_variation_axes()
    values = {b"Weight": weight, b"Optical size": optical, b"Optical Size": optical}
    f.set_variation_by_axes([values[axis["name"]] for axis in axes])
    return f


def summarize(data):
    lines, returns = data["lines"], data["returns"]
    selected = {r["object_id"]: r for r in returns}
    check(len(selected) == len(returns), "repeated return")
    check(len({g["key"] for g in lines}) == len(lines), "repeated line")
    low, high = data["period_end_years"]
    for r in returns:
        check(low <= int(r["end"][:4]) <= high, "outside period")
        items = [g for g in lines if g["object_id"] == r["object_id"]]
        check((len(items), sum(g["amount"] for g in items)) ==
              (int(r["horizon_lines"]), int(r["horizon_dollars"])), "return subtotal")
    for g in lines:
        r = selected[g["object_id"]]
        check((g["name"], g["ein"]) == (r["filer"], r["ein"]), "filer")
        check(g["amount"] > 0 and g["category"] in (SPONSOR, "Other Form 990 filer", "Private foundation"),
              "unexpected grant")
    makers = {r["ein"] for r in returns}
    check(makers == {g["ein"] for g in lines}, "grantmaker set")
    sponsors = sorted((g for g in lines if g["category"] == SPONSOR), key=lambda g: (-g["amount"], g["name"]))
    check(len(sponsors) == len({g["ein"] for g in sponsors}) == 7, "sponsor rows")
    check(all(g["account_link"] == "not identified on this line" for g in sponsors), "account scope")
    total = sum(g["amount"] for g in lines)
    part = sum(g["amount"] for g in sponsors)
    check(total > part > total / 2, "majority")
    return dict(total=total, part=part, count=len(makers), percent=f"{100*Decimal(part)/total:.1f}%",
                sponsors=sponsors, period=f"{low}–{str(high)[-2:]}", filings=len(returns))


def display_name(name):
    return name.title().replace(" Inc", ", Inc.")


def usd(number):
    return f"\u0024{number:,}"


def millions(number):
    return f"\u0024{Decimal(number) / 1000000:.1f} million"


class Canvas:
    def __init__(self):
        self.image = Image.new("RGB", (WIDTH, HEIGHT), STYLE["paper"])
        self.draw = ImageDraw.Draw(self.image)
        self.marks = []

    def add(self, item):
        x0, y0, x1, y1 = item["bounds"]
        check(EDGE-8 <= x0 < x1 <= RIGHT+8 and 35 < y0 < y1 < HEIGHT-35, f"outside canvas {item}")
        for other in self.marks:
            a, b, c, d = other["bounds"]
            check(x1 + 10 <= a or x0 >= c + 10 or y1 + 10 <= b or y0 >= d + 10,
                  f"collision {item} {other}")
        self.marks.append(item)

    def text(self, style, value, y, key="all", x=EDGE, right=False):
        f = font(style)
        _, size, _, _, colour, spacing = STYLE[style]
        opts = dict(font=f, anchor="rs" if right else "ls", features=["tnum"] if style in ("value", "fraction") else [])
        chunks = value if spacing else [value]
        boxes = []
        for chunk in chunks:
            boxes.append(self.draw.textbbox((x, y), chunk, **opts))
            self.draw.text((x, y), chunk, fill=STYLE[colour], **opts)
            if spacing:
                x += round(f.getlength(chunk)) + spacing
        bounds = [fn(b[i] for b in boxes) for i, fn in enumerate((min, min, max, max))]
        self.add(dict(style=style, text=value, size=size, evidence=key, bounds=bounds))

    def runs(self, style, parts, y, key="all", x=EDGE):
        """One left-aligned line drawn in several colours; parts are (text, colour) pairs. One mark."""
        f = font(style)
        _, size, _, _, _, spacing = STYLE[style]
        check(not spacing, "runs take untracked styles only")
        boxes = []
        for chunk, colour in parts:
            boxes.append(self.draw.textbbox((x, y), chunk, font=f, anchor="ls"))
            self.draw.text((x, y), chunk, fill=STYLE[colour], font=f, anchor="ls")
            x += f.getlength(chunk)
        bounds = [fn(b[i] for b in boxes) for i, fn in enumerate((min, min, max, max))]
        self.add(dict(style=style, text="".join(c for c, _ in parts), size=size, evidence=key, bounds=bounds))

    def rule(self, y):
        self.draw.rectangle((EDGE, y, RIGHT-1, y+3), fill=STYLE["line"])
        self.add(dict(style="rule", bounds=[EDGE, y, RIGHT, y+4]))

    def share(self, y, part, whole):
        split = EDGE + round((RIGHT - EDGE) * Decimal(part) / whole)
        self.draw.rectangle((EDGE, y, RIGHT-1, y+63), fill=STYLE["line"])
        self.draw.rectangle((EDGE, y, split-1, y+63), fill=STYLE["accent"])
        self.add(dict(style="share", evidence="ratio", bounds=[EDGE, y, RIGHT, y+64], split=split))


def render(data):
    m = summarize(data)
    c = Canvas()
    c.text("kicker", "HORIZON INSTITUTE FOR PUBLIC SERVICE", 155)
    c.rule(221)
    c.text("headline", "Horizon places fully funded", 422, "website")
    c.text("headline", "fellows in congressional offices.", 622, "website")
    c.text("subhead", "Seven sponsors of donor-advised funds reported", 800, "sponsors")
    c.runs("lede", [(millions(m["part"]), "emphasis"), (" in grants to Horizon.", "ink")], 968, "sponsors")
    c.text("subhead", "Those entries do not name the underlying donors.", 1110, "sponsors")
    down = 280
    c.text("hero", m["percent"], 1257+down, "ratio")
    c.text("fraction", f"{usd(m['part'])} of {usd(m['total'])}", 1028+down, "ratio", x=1420)
    c.text("description", "in grants to Horizon reported", 1149+down, x=1420)
    c.text("description", f"by {m['count']} identified grantmakers.", 1270+down, x=1420)
    c.share(1382+down, m["part"], m["total"])
    c.text("column", "The seven sponsors", 1611+down, "sponsors")
    c.text("column", "Grants to Horizon", 1611+down, "sponsors", x=RIGHT, right=True)
    table_top, step = 1677+down, 172
    c.rule(table_top)
    for i, grant in enumerate(m["sponsors"]):
        top = table_top + i * step
        c.text("name", display_name(grant["name"]), top+115, grant["key"])
        c.text("value", usd(grant["amount"]), top+115, grant["key"], x=RIGHT, right=True)
        c.rule(top+step)
    foot = table_top + 7 * step + 148
    c.text("note", "The entries don’t say whether the grants came from", foot, "sponsors")
    c.text("note", "donor-advised accounts or paid for a particular fellowship.", foot+109, "sponsors")
    c.text("source", f"{m['filings']} IRS Forms 990 and 990-PF for periods ending in {m['period']}.", foot+259, "returns")
    record = dict(width=WIDTH, height=HEIGHT, marks=c.marks,
                  groups=dict(website=["records/sources/website.tsv: Horizon home page, Fellowship",
                                       "records/sources/website.tsv: Horizon fellowship page, Program description and potential hosts"],
                              all=[g["key"] for g in data["lines"]], sponsors=[g["key"] for g in m["sponsors"]],
                              ratio={"numerator": "sponsors", "denominator": "all"},
                              returns=[f["object_id"] for f in data["returns"]]))
    return c.image, record


def generated(data):
    image, record = render(data)
    results = {"marks.json": (json.dumps(record, indent=2, ensure_ascii=False) + "\n").encode()}
    for name, width in zip(IMAGES, (WIDTH, 1200, 430, 390), strict=True):
        view = image if width == WIDTH else image.resize((width, round(HEIGHT * width / WIDTH)), Image.Resampling.LANCZOS)
        stream = BytesIO()
        view.save(stream, format="PNG")
        results[name] = stream.getvalue()
    return results


def write_once(destination, contents):
    destination.mkdir(exist_ok=True)
    for name, data in contents.items():
        existing = destination / name
        if existing.exists():
            check(existing.read_bytes() == data, f"existing file differs, select a fresh folder for {existing}")
        else:
            # Make a finished file visible in one step, even after an interrupted run.
            with TemporaryDirectory(dir=destination) as staging:
                path = Path(staging) / name
                path.write_bytes(data)
                existing.hardlink_to(path)
        check(existing.read_bytes() == data, f"readback failed {name}")


if __name__ == "__main__":
    if len(sys.argv) != 2 or not sys.argv[1].isalnum():
        raise SystemExit("Use draw.py OUTPUT_SUBFOLDER (letters and digits)")
    inputs = json.loads((ROOT / "data.json").read_bytes())
    outputs = generated(inputs)
    write_once(ROOT / sys.argv[1], outputs)
    for name, content in outputs.items():
        print(sha256(content).hexdigest(), name)
