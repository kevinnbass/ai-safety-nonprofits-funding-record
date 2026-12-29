"""Draws CARD.png out of tables/counts.tsv and the fonts in build/fonts.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0'
ACC, ACCT, GREY, BAND, PALE = '#c96442', '#9a3e20', '#b9b4a7', '#e6b9a4', '#e9e6dd'
W, mx = 3000, 130
HEAD = (('One nonprofit\u2019s people now sit at', INK), ('METR, Anthropic, OpenAI', ACCT), ('and in government.', ACCT))
ORIGIN = ('ARC', 'The {} people on the Alignment Research Center\u2019s team pages, 2022 to 2024')
# key in counts.tsv, words of the line, whether it is the point
ROWS = (('METR', 'METR, which tests AI', True), ('Anthropic', 'Anthropic', True), ('Government', 'Government', True),
        ('AI bills', 'Group that backs AI bills', True), ('Donors', 'Adviser to AI donors', True),
        ('ARC', 'Still at ARC', False), ('Elsewhere', 'Other jobs', False), ('Not found', 'Not found', False))
FOUNDER = 'The founder, Paul Christiano, one of the four at ARC:'
STEPS = (('2023', 'Anthropic trustee'), ('2024', 'U.S. AI Safety Institute'), ('2026', 'OpenAI Foundation board'))
FOOT = 'METR was ARC\u2019s test team until 2024. It says it takes no money from AI companies.'
SOURCES = 'Sources: 16 team pages and later papers.'


def counts():
    lines = (O / 'tables' / 'counts.tsv').read_text(encoding='utf-8').rstrip('\n').split('\n')[1:]
    return {a: int(b) for a, b in (x.split('\t') for x in lines)}


def words():
    c = counts()
    return ' '.join([t for t, _ in HEAD] + [ORIGIN[0], ORIGIN[1].format(sum(c.values()))] + [f'{c[k]} {t}' for k, t, _ in ROWS]
                    + [FOUNDER] + [f'{a} {b}' for a, b in STEPS] + [FOOT])


def draw():
    from PIL import Image, ImageDraw, ImageFont
    c = counts()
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

    serif = lambda s, w=620: font('newsreader.woff2', s, w)
    sans = lambda s, w: font('inter.woff2', s, w)
    im = Image.new('RGB', (W, 3400), PAPER)
    D = ImageDraw.Draw(im)
    size = 230
    while D.textlength(HEAD[0][0], font=serif(size)) > W - 2 * mx:
        size -= 2
    y = 70
    for t, col in HEAD:
        D.text((mx, y), t, font=serif(size), fill=col)
        y += round(size * 1.08)

    # where the lines come from
    y += 90
    D.text((mx, y), ORIGIN[1].format(sum(c.values())), font=sans(72, 450), fill=SEC, anchor='ls')
    top = y + 90

    # one flow: every band is as broad as its number of people
    unit, gap, x0, x1, bar = 28, 116, mx, 1560, 26
    high = unit * sum(c.values()) + gap * (len(ROWS) - 1)
    k = 3     # the bands are drawn three times as large and made smaller, so that their edges are smooth
    big = Image.new('RGB', (W * k // 1, (high + 40) * k), PAPER)
    B = ImageDraw.Draw(big)
    left0 = (high - unit * sum(c.values())) / 2
    left, right, places = left0, 0.0, []
    for key, t, point in ROWS:
        h = unit * c[key]
        n, up, down = 160, [], []
        for i in range(n + 1):
            s = i / n
            e = s * s * s * (s * (6 * s - 15) + 10)
            x = x0 + bar + (x1 - x0 - bar) * s
            up.append((x * k, (left + (right - left) * e) * k))
            down.append((x * k, (left + h + (right - left) * e) * k))
        B.polygon(up + down[::-1], fill=BAND if point else PALE)
        B.rectangle((x1 * k, right * k, (x1 + bar) * k - 1, (right + h) * k - 1), fill=ACC if point else GREY)
        places.append((right + h / 2, key, t, point))
        left += h
        right += h + gap
    B.rectangle((x0 * k, left0 * k, (x0 + bar) * k - 1, left * k - 1), fill=INK)
    im.paste(big.resize((W, high + 40), Image.LANCZOS), (0, top))
    D = ImageDraw.Draw(im)
    y = top + round(left0) - 34
    D.text((mx, y), str(sum(c.values())), font=serif(170), fill=INK, anchor='ls')
    D.text((mx, y - 146), ORIGIN[0], font=sans(84, 750), fill=INK, anchor='ls')
    for m, key, t, point in places:
        y = top + m + 32
        D.text((x1 + bar + 190, y), str(c[key]), font=serif(136 if point else 108), fill=ACCT if point else MUT, anchor='rs')
        D.text((x1 + bar + 235, y), t, font=sans(84 if point else 72, 650 if point else 450), fill=INK if point else MUT, anchor='ls')
    y = top + high + 80

    # the founder, one quiet line, and the foot
    D.line((mx, y, W - mx, y), fill=HAIR, width=4)
    y += 56
    D.text((mx, y), FOUNDER, font=sans(76, 700), fill=INK)
    y += 108
    x = mx
    for i, (day, t) in enumerate(STEPS):
        D.text((x, y), day, font=sans(66, 700), fill=ACCT)
        x += D.textlength(day + ' ', font=sans(66, 700))
        D.text((x, y), t, font=sans(66, 450), fill=INK)
        x += D.textlength(t, font=sans(66, 450)) + 70
    if x - 70 > W - mx:
        raise ValueError('the line of the founder is too long')
    y += 130
    D.text((mx, y), FOOT, font=sans(62, 450), fill=SEC)
    D.text((mx, y + 90), SOURCES, font=sans(54, 450), fill=MUT)
    y += 190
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
