"""Draws CARD.png out of tables/the_ties.tsv, the portrait and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import math
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT = '#faf9f5', '#141413', '#4a4843', '#77736a'
COL = {'money': '#2f6b4a', 'other': '#9a3e20'}
W, H = 3600, 3860
HEAD = ('Eight ties between Bill Foster', 'and the AI safety world')
WHO = ('Rep. Bill Foster', 'Democrat, Illinois')
FOOT = 'Gifts are from people and one PAC, not from Anthropic. The campaign took $1.6 million from individuals in 2025 and 2026. Nothing here ties a gift to a vote.'
SOURCES = 'Sources: FEC and lobbying reports, House travel form, CHAI, FAR.AI, Anthropic, GovInfo.'


def ties():
    L = [x.split('\t') for x in (O / 'tables/the_ties.tsv').read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(L[0], x)) for x in L[1:]]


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

    y = 70
    s = 230
    for t in HEAD:
        D.text((W / 2, y), t, font=serif(s), fill=INK, anchor='ma')
        y += round(s * 1.1)
    top = y + 70
    bw, bh = 1060, 560
    mx = 90
    mid = (W - bw) // 2
    rows = [top, top + 760, top + 1520 + 200]
    cx, cy, R = W // 2, rows[1] + bh // 2 + 60, 440
    spots = [(mx, rows[0]), (mid, rows[0]), (W - mx - bw, rows[0]), (mx, rows[1] + 80), (W - mx - bw, rows[1] + 80), (mx, rows[2]), (mid, rows[2]), (W - mx - bw, rows[2])]
    order = [2, 1, 3, 4, 5, 6, 7, 8]
    T = {int(r['place']): r for r in ties()}
    # the lines first, then the boxes over them
    for (x, yy), k in zip(spots, order):
        r = T[k]
        w = 10 if not r['dollars'] else max(10, round(14 * math.sqrt(int(r['dollars']) / 4000)))
        D.line((cx, cy, x + bw // 2, yy + bh // 2), fill=COL[r['kind']], width=w)
    for (x, yy), k in zip(spots, order):
        r = T[k]
        c = COL[r['kind']]
        D.rounded_rectangle((x, yy, x + bw, yy + bh), 36, fill='#ffffff', outline=c, width=9)
        s = 176
        while D.textlength(r['number'], font=serif(s)) > bw - 80:
            s -= 2
        D.text((x + bw / 2, yy + 200), r['number'], font=serif(s), fill=c, anchor='ms')
        s = 88
        while D.textlength(r['name'], font=sans(s, 800)) > bw - 70:
            s -= 1
        D.text((x + bw / 2, yy + 244), r['name'], font=sans(s, 800), fill=INK, anchor='ma')
        yt = yy + 360
        for line in wrap(r['words'], sans(68, 550), bw - 70):
            D.text((x + bw / 2, yt), line, font=sans(68, 550), fill=SEC, anchor='ma')
            yt += 84
    with Image.open(O / 'build/portrait.jpg') as f:
        p = f.convert('RGB')
    a = p.size[0]
    p = p.crop((0, 30, a, 30 + a)).resize((2 * R, 2 * R), Image.LANCZOS)
    m = Image.new('L', (8 * R, 8 * R), 0)
    ImageDraw.Draw(m).ellipse((0, 0, 8 * R - 1, 8 * R - 1), fill=255)
    D.ellipse((cx - R - 16, cy - R - 16, cx + R + 16, cy + R + 16), fill=INK)
    im.paste(p, (cx - R, cy - R), m.resize((2 * R, 2 * R), Image.LANCZOS))
    D.rounded_rectangle((cx - 470, cy + R - 90, cx + 470, cy + R + 150), 30, fill=INK)
    D.text((cx, cy + R + 34), WHO[0], font=serif(118), fill='#ffffff', anchor='ms')
    D.text((cx, cy + R + 60), WHO[1], font=sans(54, 600), fill='#e1dcd0', anchor='ma')
    y = rows[2] + bh + 70
    for line in wrap(FOOT, sans(66, 550), W - 2 * mx):
        D.text((mx, y), line, font=sans(66, 550), fill=SEC)
        y += 86
    D.text((mx, y + 8), SOURCES, font=sans(48, 600), fill=MUT)
    y += 70
    print('the last line ends at', y)
    if y + 50 > H:
        raise ValueError(f'the card is too long: {y}')
    return im.crop((0, 0, W, y + 50))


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
