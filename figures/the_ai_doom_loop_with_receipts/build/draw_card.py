"""Draws CARD.png out of the tables and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import math
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC = '#faf9f5', '#141413', '#4a4843'
GREEN, RED = '#2f6b4a', '#9a3e20'
W, H = 3000, 3360
HEAD = ('The AI doom loop,', 'with receipts')
NONE = 'no receipt'
MIDDLE = ('Who still', 'gets paid', 'if nobody\u2019s', 'afraid', 'of AI?')
FOOT = 'Also not shown: that the money changed a story or a test.'
# a stop: the middle of its box
X1, X2, X3 = 480, 1500, 2520
TOP, MID, LOW = 850, 1540, 2770
BOX = {'stock': (X2, TOP), 'fund': (X3, MID), 'reporters': (X3, LOW), 'auditors': (X2, LOW), 'law': (X1, MID), 'anthropic': (X1, LOW)}
BW, BH = 840, 480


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
            'fund': ('Investor\u2019s fund', f'${late / 1e6:.0f} million', 'AI awards, 2025\u201326'),
            'reporters': ('AI reporters', f'${tb / 1e6:.0f} million', 'since 2024'),
            'auditors': ('', f'${averi / 1e6:.0f} million', 'AI audit advocates'),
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

    def fit(t, make, size, width):
        while D.textlength(t, font=make(size)) > width:
            size -= 2
        return make(size)

    f = serif(250, 700)
    for k, t in enumerate(HEAD):
        D.text((W // 2, 70 + k * 262), t, font=f, fill=INK if k == 0 else RED, anchor='ma')

    def arrow(a, b, c, dashed=False):
        """a straight arrow from a to b"""
        t = math.atan2(b[1] - a[1], b[0] - a[0])
        long = math.hypot(b[0] - a[0], b[1] - a[1]) - 84
        on, off = (62, 50) if dashed else (long, 0)
        s = 0
        while s < long:
            e = min(s + on, long)
            D.line([(a[0] + s * math.cos(t), a[1] + s * math.sin(t)), (a[0] + e * math.cos(t), a[1] + e * math.sin(t))], fill=c, width=36)
            s += on + off
        D.polygon([b] + [(b[0] - 120 * math.cos(t + d), b[1] - 120 * math.sin(t + d)) for d in (0.56, -0.56)], fill=c)

    x1, x2, x3, top, mid, low = X1, X2, X3, TOP, MID, LOW
    h, w = BH // 2, BW // 2
    arrow((x2 + w + 6, top + 60), (x3 - 60, mid - h - 14), GREEN)                   # the stock, the fund
    arrow((x3 + 60, mid + h + 6), (x3 + 60, low - h - 14), GREEN)                   # the fund, the reporters
    arrow((x3 - 200, mid + h + 6), (x2 + 200, low - h - 14), GREEN)                 # the fund, the auditors
    arrow((x2 - 200, low - h - 6), (x1 + 200, mid + h + 14), GREEN)                 # the auditors, the law
    arrow((x1 - 60, low - h - 6), (x1 - 60, mid + h + 14), GREEN)                   # Anthropic, the law
    arrow((x1 + 60, mid - h - 6), (x2 - w - 14, top + 60), RED, True)               # no paper
    D.text((x1 + 60, top + 90), NONE, font=sans(96, 700), fill=RED, anchor='mm')

    for n, (x, y) in BOX.items():
        over, big, under = stops()[n]
        D.rounded_rectangle((x - w, y - h, x + w, y + h), 44, fill='#ffffff', outline=GREEN, width=9)
        small = lambda q: sans(q, 640)
        if over:
            D.text((x, y - 152), over, font=fit(over, small, 80, BW - 60), fill=INK, anchor='mm')
        D.text((x, y - (12 if over else 52)), big, font=fit(big, lambda q: serif(q, 720), 190, BW - 70), fill=GREEN, anchor='mm')
        D.text((x, y + (148 if over else 112)), under, font=fit(under, small, 80, BW - 60), fill=INK, anchor='mm')

    y = 1380
    for t in MIDDLE:
        D.text((1500, y), t, font=serif(172, 700), fill=RED, anchor='mm')
        y += 178
    D.text((W // 2, 3200), FOOT, font=fit(FOOT, lambda q: sans(q, 500), 84, W - 200), fill=SEC, anchor='mm')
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
