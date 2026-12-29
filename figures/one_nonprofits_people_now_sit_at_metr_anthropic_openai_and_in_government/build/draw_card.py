"""Draws CARD.png out of tables/counts.tsv and the fonts in build/fonts.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import math
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT = '#faf9f5', '#141413', '#4a4843', '#77736a'
GREEN, RED, GREY = '#2f6b4a', '#9a3e20', '#8d887c'
W, H = 3000, 3800
mx = 100
HEAD = (('One nonprofit\u2019s people now sit at', INK), ('METR, Anthropic, OpenAI', RED), ('and in government.', RED))
HOUSE = ('ARC', 'people', '2022\u20132024', 'METR\u2019s parent', 'until 2024')
# key in counts.tsv, words in the box, colour, left edge, top edge, width
BOXES = (('METR', 'METR, which tests AI', GREEN, 100, 800, 830), ('Anthropic', 'Anthropic', RED, 2070, 800, 830),
         ('Government', 'Government', GREEN, 100, 1255, 830), ('OpenAI', 'OpenAI Foundation board', RED, 2070, 1255, 830),
         ('AI bills', 'Group backing AI bills', GREEN, 100, 1710, 830), ('Donors', 'Adviser to donors', RED, 2070, 1710, 830),
         ('ARC', 'At ARC', GREY, 100, 2165, 830), ('Elsewhere', 'Other jobs', GREY, 2070, 2165, 830))
BH = 376
FOUNDS = 'Its founder'
FOUNDER = 'ARC\u2019s founder, Paul Christiano'
STEPS = (('2023', 'Anthropic trustee', RED), ('2024', 'U.S. AI Safety Institute', GREEN), ('2026', 'OpenAI Foundation board', RED))
FOOT = '{} not found. METR says it takes no money from AI companies.'
SOURCES = 'Sources: 16 team pages and later papers.'


def counts():
    lines = (O / 'tables' / 'counts.tsv').read_text(encoding='utf-8').rstrip('\n').split('\n')[1:]
    return {a: int(b) for a, b in (x.split('\t') for x in lines)}


def words():
    c = counts()
    return ' '.join([t for t, _ in HEAD] + [HOUSE[0], str(sum(c.values())), *HOUSE[1:]] + [f'{b[1]} {c.get(b[0], FOUNDS)}' for b in BOXES]
                    + [FOUNDER] + [f'{a} {b}' for a, b, _ in STEPS] + [FOOT.format(c['Not found'])])


def draw():
    from PIL import Image, ImageDraw, ImageFont
    c = counts()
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

    def fit(make, t, s, width):
        while D.textlength(t, font=make(s)) > width:
            s -= 2
        return make(s)

    y = 50
    f = fit(serif, HEAD[0][0], 230, W - 2 * mx)
    for t, col in HEAD:
        D.text((mx, y), t, font=f, fill=col)
        y += round(f.size * 1.1)

    # the house
    hx, hw, top, base, eave = W // 2, 660, 900, 2440, 1290
    # the arrows, as broad as the number of people
    for key, _, col, x, by, w in BOXES:
        left = x < hx
        sx = hx - hw // 2 if left else hx + hw // 2
        ex = x + w + 14 if left else x - 14
        ey = by + BH // 2
        sy = {800: 1400, 1255: 1590, 1710: 1880, 2165: 2150}[by]
        th = 14 + 9 * c.get(key, 1)
        a = math.atan2(ey - sy, ex - sx)
        hl, hh = 90, th / 2 + 38
        bx, by2 = ex - hl * math.cos(a), ey - hl * math.sin(a)
        nx, ny = -math.sin(a), math.cos(a)
        D.polygon([(sx + nx * th / 2, sy + ny * th / 2), (bx + nx * th / 2, by2 + ny * th / 2), (bx + nx * hh, by2 + ny * hh), (ex, ey),
                   (bx - nx * hh, by2 - ny * hh), (bx - nx * th / 2, by2 - ny * th / 2), (sx - nx * th / 2, sy - ny * th / 2)], fill=col)
    D.polygon([(hx - hw // 2 - 80, eave), (hx, top), (hx + hw // 2 + 80, eave)], fill=INK)
    D.rectangle((hx - hw // 2, eave - 2, hx + hw // 2, base), fill=INK)
    D.text((hx, 1190), HOUSE[0], font=sans(150, 800), fill=PAPER, anchor='mm')
    D.text((hx, 1700), str(sum(c.values())), font=serif(460), fill=PAPER, anchor='mm')
    D.text((hx, 1960), HOUSE[1], font=sans(110, 700), fill=PAPER, anchor='mm')
    D.text((hx, 2085), HOUSE[2], font=sans(84, 600), fill='#d9d5c9', anchor='mm')
    for i, t in enumerate(HOUSE[3:]):
        D.text((hx, 2230 + 100 * i), t, font=sans(80, 700), fill=PAPER, anchor='mm')
    for key, t, col, x, by, w in BOXES:
        D.rectangle((x, by, x + w, by + BH), fill='#ffffff', outline=col, width=10)
        D.text((x + w // 2, by + 146), str(c[key]) if key in c else FOUNDS, font=serif(240 if key in c else 132), fill=col, anchor='mm')
        D.text((x + w // 2, by + 286), t, font=fit(lambda s: sans(s, 750), t, 96, w - 60), fill=INK, anchor='mm')

    # the founder
    y = 2640
    D.line((mx, y, W - mx, y), fill=INK, width=6)
    D.text((mx, y + 40), FOUNDER, font=sans(108, 750), fill=INK)
    y += 210
    gap, cw = 60, (W - 2 * mx - 120) // 3
    for i, (day, t, col) in enumerate(STEPS):
        x = mx + i * (cw + gap)
        D.rectangle((x, y, x + cw, y + 340), fill=col)
        D.text((x + 45, y + 110), day, font=sans(120, 800), fill='#ffffff', anchor='lm')
        D.text((x + 45, y + 240), t, font=sans(68, 700), fill='#ffffff', anchor='lm')
    y += 400
    D.text((mx, y), FOOT.format(c['Not found']), font=fit(lambda s: sans(s, 600), FOOT.format(c['Not found']), 90, W - 2 * mx), fill=SEC)
    D.text((mx, y + 130), SOURCES, font=fit(lambda s: sans(s, 550), SOURCES, 54, W - 2 * mx), fill=MUT)
    y += 230
    if y > H:
        raise ValueError(f'the card is too short: {y}')
    return im.crop((0, 0, W, y))


def main(a):
    from PIL import Image, ImageChops
    im = draw()
    print(im.size, len(words().split()), 'words')
    if a == ['--write']:
        im.save(O / 'CARD.png', optimize=True)
        return 0
    if a:
        raise SystemExit(__doc__)
    with Image.open(O / 'CARD.png') as f:
        old = f.convert('RGB')
    same = old.size == im.size and ImageChops.difference(old, im).getbbox() is None
    print('card:', 'PASS' if same else 'FAIL')
    return 0 if same else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
