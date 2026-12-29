"""Draws CARD.png out of the photographed passages and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0'
GREEN, RED = '#2f6b4a', '#9a3e20'
W, H = 3600, 4400
mx, gap = 110, 90
CW = (W - 2 * mx - gap) // 2
HEAD = ('Anthropic said \u201cpublic education\u201d.', 'Amodei says \u201ccounterweight\u201d to a super PAC.')
PANELS = (('JULY 21, 2026', 'Anthropic, on its $40 million for Public First Action', 'crops/july.png', GREEN),
          ('DECEMBER 6, 2026', 'Dario Amodei, its CEO, on X, on 2025 and 2026', 'crops/december.png', RED))
RIVAL = 'Leading the Future is a super PAC. It got {} from Andreessen Horowitz, OpenAI\u2019s president and the president\u2019s wife.'
SAYS = 'What Public First\u2019s co-founder says'
GOAL = '\u201cThe goal when we started was to defeat Leading the Future.\u201d'
WHO = 'Brad Carson, October 9, 2026'
FOOT = ("Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its money can't be used to influence elections. "
        "Amodei's post doesn't name the group and gives no sum.")
SOURCES = 'Sources: Anthropic, July 21, 2026; Dario Amodei on X, Dec. 6, 2026; Inside Political Money, Oct. 9, 2026; FEC reports of Leading the Future.'


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def rival():
    """the sum on the card, out of the table of givers"""
    n = sum(int(r['dollars'].strip('$').replace(',', '')) for r in table('who_gave_to_leading_the_future.tsv') if r['on_the_card'] == 'yes')
    if n % 10**6:
        raise ValueError('the sum on the card')
    return f'${n // 10**6} million'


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

    def para(x, y, t, f, width, fill, lh):
        cur = ''
        for z in t.split() + [None]:
            k = (cur + ' ' + z).strip() if z else None
            if k is None or D.textlength(k, font=f) > width:
                D.text((x, y), cur, font=f, fill=fill)
                y += lh
                cur = z
            else:
                cur = k
        return y

    s = 260
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    D.text((mx, 70), HEAD[0], font=serif(s), fill=GREEN)
    y = 70 + round(s * 1.12)
    D.text((mx, y), HEAD[1], font=serif(s), fill=RED)
    y += round(s * 1.12) + 70

    # the two passages side by side
    ends = []
    for x, (day, who, name, c) in zip((mx, mx + CW + gap), PANELS):
        with Image.open(O / 'build' / name) as f:
            p = f.convert('RGB')
        w = CW - 100
        p = p.resize((w, round(w * p.size[1] / p.size[0])), Image.LANCZOS)
        ends.append((x, day, who, p, c, y + 290 + p.size[1]))
    end = max(e[-1] for e in ends) + 50
    for x, day, who, p, c, _ in ends:
        D.rectangle((x, y, x + CW, end), fill='#ffffff', outline=c, width=6)
        D.rectangle((x, y, x + CW, y + 140), fill=c)
        D.text((x + 50, y + 70), day, font=sans(74, 800), fill='#ffffff', anchor='lm')
        D.text((x + 50, y + 175), who, font=sans(56, 650), fill=SEC)
        im.paste(p, (x + 50, y + 290))
    y = end + 50
    y = para(mx, y, RIVAL.format(rival()), sans(76, 650), W - 2 * mx, INK, 98) + 40
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    D.text((mx, y + 40), SAYS, font=sans(72, 700), fill=SEC)
    y += 150
    s = 150
    while D.textlength(GOAL, font=serif(s)) > W - 2 * mx:
        s -= 2
    D.text((mx, y), GOAL, font=serif(s), fill=RED)
    y += round(s * 1.35)
    D.text((mx, y), WHO, font=sans(66, 600), fill=MUT)
    y += 140
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 34, FOOT, sans(64, 550), W - 2 * mx, SEC, 84) + 10
    y = para(mx, y, SOURCES, sans(44, 600), W - 2 * mx, MUT, 58)
    print('the last line ends at', round(y))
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
