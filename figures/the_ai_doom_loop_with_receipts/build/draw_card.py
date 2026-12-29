"""Draws CARD.png out of the tables and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import math
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT = '#faf9f5', '#141413', '#4a4843', '#77736a'
ACC, ACCT, GREY = '#c96442', '#9a3e20', '#b9b4a7'
W, H = 3000, 3060
mx = 130
HEAD = ('The AI doom loop,', 'with receipts')
NONE = 'no receipt'
MIDDLE = ('Who still', 'gets paid', 'if nobody\u2019s', 'afraid of AI?')
FOOT = 'Also not shown: that the money changed a story, a test or a law.'
CX, CY, R = 1500, 1750, 640     # the ring: its middle and how wide it is


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def stops():
    """the numbers on the card, made out of the tables"""
    ipo = [r for r in table('anthropic_stock.tsv') if r['day'] == '2026-11-18'][0]
    grants = table('coefficient_ai_grants.tsv')
    late = sum(int(r['dollars']) for r in grants if r['day'] >= '2025')
    averi = sum(int(r['dollars']) for r in grants if '(AVERI)' in r['grantee'])
    tb = sum(int(r['dollars']) for r in table('coefficient_to_tarbell.tsv'))
    return {'stock': ('', f"${int(ipo['shares']) * int(ipo['dollars_a_share']) / 1e12:.1f} trillion", 'Anthropic\u2019s stock'),
            'fund': ('', f'${late / 1e6:.0f} million', 'investor\u2019s fund, AI awards, 2025\u201326'),
            'reporters': ('', f'${tb / 1e6:.0f} million', 'for AI reporters since 2024, most of it on top'),
            'auditors': ('', f'${averi / 1e6:.0f} million', 'for AI audit advocates'),
            'law': ('', 'Illinois', 'requires yearly audits'),
            'anthropic': ('Anthropic\u2019s CEO:', '\u201cinstrumental\u201d', 'in passing that law')}


def words():
    t = ' '.join(HEAD) + ' ' + ' '.join(' '.join(v) for v in stops().values()) + ' ' + ' '.join(MIDDLE) + ' ' + NONE + ' ' + FOOT
    return len(t.split())


def draw():
    from PIL import Image, ImageDraw, ImageFont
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

    y = 80
    for t, c in zip(HEAD, (INK, ACCT)):
        D.text((mx, y), t, font=serif(250, 620), fill=c)
        y += 262

    # the ring, drawn three times as large and made smaller, so that its edge is smooth
    k, wide = 3, 20
    side = 2 * R + 400
    big = Image.new('RGB', (side * k, side * k), PAPER)
    B = ImageDraw.Draw(big)
    m = side * k // 2

    def at(deg, r):
        a = math.radians(deg)
        return m + r * k * math.cos(a), m + r * k * math.sin(a)

    def piece(a, b, c):
        n = max(2, int(abs(b - a) * 4))
        out = [at(a + (b - a) * i / n, R + wide / 2) for i in range(n + 1)]
        inn = [at(b - (b - a) * i / n, R - wide / 2) for i in range(n + 1)]
        B.polygon(out + inn, fill=c)

    def head(deg, c):
        """a small tip that ends at deg, clockwise"""
        B.polygon([at(deg, R), at(deg - 5.6, R + 32), at(deg - 5.6, R - 32)], fill=c)

    off = 11
    for q in (-90, 0, 90):
        piece(q + off, q + 90 - off - 5, ACC)
        head(q + 90 - off, ACC)
    a = 180 + off
    while a < 270 - off - 6:
        piece(a, min(a + 4.2, 270 - off - 5), GREY)
        a += 7.4
    head(270 - off, GREY)
    for q, c in ((-90, ACCT), (0, ACCT), (90, ACCT), (180, ACCT)):
        x, y = at(q, R)
        B.ellipse((x - 30 * k, y - 30 * k, x + 30 * k, y + 30 * k), fill=c)
    im.paste(big.resize((side, side), Image.LANCZOS), (CX - side // 2, CY - side // 2))
    D = ImageDraw.Draw(im)

    def fit(t, make, size, width):
        while D.textlength(t, font=make(size)) > width:
            size -= 2
        return make(size)

    S = stops()
    num = lambda q=160: serif(q, 660)
    lab = lambda q=76: sans(q, 600)
    # above, right, below, left of the ring
    D.text((CX, CY - R - 178), S['stock'][1], font=num(), fill=INK, anchor='ms')
    D.text((CX, CY - R - 86), S['stock'][2], font=lab(), fill=SEC, anchor='ms')
    x = CX + R + 90
    room = W - mx - x
    D.text((x, CY - 20), S['fund'][1], font=fit(S['fund'][1], num, 150, room), fill=INK, anchor='ls')
    for i, t in enumerate(('investor\u2019s fund,', 'AI awards, 2025\u201326')):
        D.text((x, CY + 74 + 88 * i), t, font=lab(66), fill=SEC, anchor='ls')
    D.text((x, CY + 330), S['reporters'][1], font=fit(S['fund'][1], num, 150, room), fill=INK, anchor='ls')
    for i, t in enumerate(('for AI reporters since', '2024, most of it on top')):
        D.text((x, CY + 420 + 88 * i), t, font=fit('2024, most of it on top', lab, 66, room), fill=SEC, anchor='ls')
    D.text((CX, CY + R + 208), S['auditors'][1], font=num(), fill=INK, anchor='ms')
    D.text((CX, CY + R + 306), S['auditors'][2], font=lab(), fill=SEC, anchor='ms')
    x = CX - R - 90
    D.text((x, CY - 20), S['law'][1], font=num(140), fill=INK, anchor='rs')
    for i, t in enumerate(('requires', 'yearly audits')):
        D.text((x, CY + 74 + 88 * i), t, font=lab(66), fill=SEC, anchor='rs')
    D.text((x, CY + 330), S['anthropic'][0], font=lab(62), fill=SEC, anchor='rs')
    D.text((x, CY + 420), S['anthropic'][1], font=fit(S['anthropic'][1], num, 150, room), fill=INK, anchor='rs')
    D.text((x, CY + 505), S['anthropic'][2], font=lab(62), fill=SEC, anchor='rs')
    D.text((CX - 0.7072 * R - 70, CY - 0.7072 * R - 40), NONE, font=sans(80, 700), fill=MUT, anchor='rs')
    y = CY - 224
    for t in MIDDLE:
        D.text((CX, y), t, font=serif(152, 620), fill=ACCT, anchor='mm')
        y += 158
    D.text((mx, H - 100), FOOT, font=sans(66, 450), fill=SEC, anchor='ls')
    return im


def difference(im):
    from PIL import Image, ImageChops
    with Image.open(O / 'CARD.png') as f:
        old = f.convert('RGB')
    if old.size != im.size:
        return -1
    d = ImageChops.difference(old, im).convert('L')
    return sum(d.histogram()[1:])


if __name__ == '__main__':
    im = draw()
    print(words(), 'words on the card')
    if '--write' in sys.argv:
        im.save(O / 'CARD.png', optimize=True)
        print('written', im.size)
    else:
        n = difference(im)
        print(n, 'pixels differ')
        print('card: PASS' if n == 0 else 'card: FAIL')
        sys.exit(n != 0)
