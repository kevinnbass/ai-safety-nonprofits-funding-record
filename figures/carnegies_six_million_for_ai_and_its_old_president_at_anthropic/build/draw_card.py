"""Draws CARD.png out of the tables the_days and the_awards, the cut notes.png in crops and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#cfc9ba'
YELLOW = '#ffe27a'
W, H = 3600, 4400
mx = 110
KICK = 'ONE THINK TANK, ONE DONOR, ONE AI COMPANY'
HEAD = ('$5,975,000 for Carnegie.', 'Its old president works for Anthropic now.')
SUB = "The donor is Coefficient Giving, once Open Philanthropy, funded mainly by Dustin Moskovitz and Cari Tuna. Moskovitz was in Anthropic's first big round in 2021."
MONTH = {'01': 'Jan.', '08': 'Aug.', '09': 'Sept.', '11': 'Nov.'}
FOOT = ("The donor awarded the money, and its list doesn't show the payment, and nothing here ties it to the study or to any of these jobs. The donor has awarded money to Carnegie since 2015. Carnegie had said on Jan. 15 that its president would leave, for Stanford. "
        "The trust's members choose new ones, \"in consultation with Anthropic\". Haines worked for that firm, WestExec, on average less than a day a month. Moskovitz: \"Our Anthropic shares are entirely in our foundation - no personal benefit.\"")
SOURCES = "Sources: Coefficient Giving's list of grants, Dec. 23, 2026; Carnegie Endowment, releases, pages on its people and Trust but Verify, Nov. 10, 2026, annual report for 2025; California Government Operations Agency, Nov. 16, 2026; Haines's answers to the Senate, Jan. 2021; Anthropic; Bluesky, March 30, 2026."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    days, awards, people = table('the_days.tsv'), table('the_awards.tsv'), table('who_was_where.tsv')
    v = [int(r['dollars'].strip('$').replace(',', '')) for r in awards]
    before = sum(x for x, r in zip(v, awards) if r['day'] < '2026-01-14')
    if (len(days), len(v), sum(v), before, max(v), len(people), len(table('the_14_footnotes.tsv'))) != (7, 8, 8366504, 2236829, 5975000, 3, 14):
        raise ValueError('the numbers of the card')
    return days, awards, people


def draw():
    from PIL import Image, ImageDraw, ImageFont
    days, awards, people = numbers()
    im = Image.new('RGB', (W, H), PAPER)
    D = ImageDraw.Draw(im)
    cache = {}

    def font(name, size, weight):
        if (name, size, weight) not in cache:
            f = ImageFont.truetype(str(O / 'build' / 'fonts' / name), size)
            v = []
            for q in f.get_variation_axes():
                n = q['name'].decode() if isinstance(q['name'], bytes) else q['name']
                v.append(weight if 'eight' in n else min(max(size, q['minimum']), q['maximum']))
            f.set_variation_by_axes(v)
            cache[name, size, weight] = f
        return cache[name, size, weight]

    serif = lambda s, w=640: font('newsreader.woff2', s, w)
    sans = lambda s, w: font('inter.woff2', s, w)

    def wrap(t, f, width):
        out, cur = [], ''
        for z in t.split():
            k = (cur + ' ' + z).strip()
            if D.textlength(k, font=f) > width:
                out.append(cur)
                cur = z
            else:
                cur = k
        return out + [cur]

    def para(x, y, t, f, width, fill, lh):
        for line in wrap(t, f, width):
            D.text((x, y), line, font=f, fill=fill)
            y += lh
        return y

    def title(y, t, x=mx, x2=W - mx):
        D.line((x, y, x2, y), fill=INK, width=5)
        D.text((x, y + 26), t, font=sans(62, 700), fill=INK)

    def marked(x, y, t, f, width, lh, h):
        for line in wrap(t, f, width):
            D.rectangle((x - 6, y + 4, x + D.textlength(line, font=f) + 6, y + h), fill=YELLOW)
            D.text((x, y), line, font=f, fill=INK)
            y += lh
        return y

    def box(x, y, x2, y2, a, b, fill, ink, size=60):
        D.rectangle((x, y, x2, y2), fill=fill)
        yy = para(x + 34, y + 24, a, sans(size, 700), x2 - x - 60, ink, size + 14) + 6
        para(x + 34, yy, b, sans(50, 400), x2 - x - 60, ink, 62)

    def arrow(pts, fill):
        D.line(pts, fill=fill, width=10, joint='curve')
        (xa, ya), (xb, yb) = pts[-2], pts[-1]
        s = 26
        if xa == xb:
            q = 1 if yb > ya else -1
            D.polygon((xb - s, yb - q * 6, xb + s, yb - q * 6, xb, yb + q * 38), fill=fill)
        else:
            q = 1 if xb > xa else -1
            D.polygon((xb - q * 6, yb - s, xb - q * 6, yb + s, xb + q * 38, yb), fill=fill)

    D.text((mx, 80), KICK, font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    s = 172
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    D.text((mx, 212), HEAD[0], font=serif(s), fill=ACCT)
    D.text((mx, 212 + round(s * 1.1)), HEAD[1], font=serif(s), fill=INK)
    para(mx, 640, SUB, sans(56, 400), W - 2 * mx, SEC, 74)
    # ---- panel 1: the days
    top = 850
    x2, x3 = mx + 1960, mx + 2080
    title(top, '1  2026, day by day', mx, x2)
    y = top + 140
    color = {'the donor': ACC, 'Carnegie': GREY, 'Anthropic': INK, 'California': PAPER}
    first = y + 30
    dots = []
    for r in days:
        dots.append((y + 14, color[r['who']]))
        _, mo, da = r['day'].split('-')
        D.text((mx + 90, y), MONTH[mo] + ' ' + str(int(da)), font=sans(54, 700), fill=INK)
        last = y + 34
        y = para(mx + 380, y, r['what'], sans(54, 700 if r['who'] == 'Anthropic' or r['day'] == '2026-01-14' else 400), x2 - mx - 380, ACCT if r['day'] == '2026-01-14' else INK, 68) + 30
    D.line((mx + 26, first, mx + 26, last), fill=HAIR, width=6)
    for q, c in dots:
        D.ellipse((mx + 6, q, mx + 46, q + 40), fill=c, outline=INK if c == PAPER else c, width=6)
    lx = mx
    for a, c in (('the donor', ACC), ('Carnegie', GREY), ('Anthropic', INK), ('California', PAPER)):
        D.ellipse((lx + 6, y + 12, lx + 40, y + 46), fill=c, outline=INK if c == PAPER else c, width=6)
        D.text((lx + 60, y), a, font=sans(46, 600), fill=SEC)
        lx += 130 + round(D.textlength(a, font=sans(46, 600)))
    yl = y + 70
    # ---- panel 2: all awards to Carnegie
    title(top, "2  The donor's awards to Carnegie", x3, W - mx)
    y = top + 140
    full = W - mx - x3
    for r in sorted(awards, key=lambda r: r['day']):
        v = int(r['dollars'].strip('$').replace(',', ''))
        hot = v == 5975000
        w = max(10, round(v / 5975000 * full))
        _, mo, _ = r['day'].split('-')
        D.text((x3, y), r['day'][:4], font=sans(48, 700), fill=INK)
        t = r['dollars']
        z = 44
        while D.textlength(r['for'], font=sans(z, 400)) > full - 170 - D.textlength(t, font=sans(48, 700)):
            z -= 1
        D.text((x3 + 140, y + 44 - z), r['for'], font=sans(z, 400), fill=SEC)
        D.text((W - mx - D.textlength(t, font=sans(48, 700)), y), t, font=sans(48, 700), fill=ACCT if hot else INK)
        D.rectangle((x3, y + 62, x3 + w, y + (122 if hot else 86)), fill=ACC if hot else GREY)
        y += 162 if hot else 122
    y = para(x3, y + 6, 'More than twice all the years before together: $2,236,829.', sans(54, 700), full, ACCT, 68) + 14
    y = para(x3, y, "As much as a fifth of all the gifts in Carnegie's books for the year to June 2025: $29,133,778.", sans(50, 400), full, SEC, 64)
    # ---- panel 3: the people
    top = max(yl, y) + 44
    title(top, '3  Who was where')
    y = top + 130
    for r in people:
        a, b, c = r['name'], r['at_carnegie'], r['the_tie']
        D.text((mx, y), a, font=sans(54, 700), fill=INK)
        y1 = para(mx + 860, y, b, sans(54, 400), 1060, SEC, 68)
        y2 = para(mx + 1970, y, c, sans(54, 700), W - mx - mx - 1970, ACCT, 68)
        y = max(y1, y2) + 18
        D.line((mx, y - 6, W - mx, y - 6), fill=HAIR, width=3)
        y += 8
    # ---- panel 4: the footnotes
    top = y + 30
    title(top, "4  The footnotes under the authors of Carnegie's study on California's AI law, Nov. 10, 2026")
    with Image.open(O / 'build/crops/notes.png') as f:
        cut = f.convert('RGB')
    w = W - 2 * mx
    h = round(cut.size[1] * w / cut.size[0])
    im.paste(cut.resize((w, h), Image.LANCZOS), (mx, top + 124))
    D.rectangle((mx, top + 124, mx + w, top + 124 + h), outline=HAIR, width=4)
    y = top + 124 + h + 36
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 28, FOOT, sans(46, 400), W - 2 * mx, MUT, 59) + 6
    y = para(mx, y, SOURCES, sans(46, 600), W - 2 * mx, SEC, 59)
    print('the last line ends at', round(y), 'of', H)
    if y + 50 > H:
        raise ValueError(f'the card is too long: {y}')
    return im.crop((0, 0, W, round(y) + 50))


def difference(im):
    """how many pixels of CARD.png are not as drawn"""
    from PIL import Image, ImageChops
    with Image.open(O / 'CARD.png') as f:
        old = f.convert('RGB')
    if old.size != im.size:
        return im.size[0] * im.size[1]
    d = ImageChops.difference(old, im)
    if not d.getbbox():
        return 0
    r, g, b = d.split()
    return im.size[0] * im.size[1] - ImageChops.lighter(ImageChops.lighter(r, g), b).histogram()[0]


if __name__ == '__main__':
    card = draw()
    if '--write' in sys.argv:
        card.save(O / 'CARD.png')
        print('card written')
    else:
        n = difference(card)
        print(n, 'pixels differ')
        print('card: FAIL' if n else 'card: PASS')
        sys.exit(1 if n else 0)
