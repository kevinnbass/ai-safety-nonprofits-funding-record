"""Draws CARD.png out of tables/revenue_2025.tsv and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, REST = '#faf9f5', '#141413', '#4a4843', '#77736a', '#d9d3c5'
GREEN, RED = '#2f6b4a', '#9a3e20'
W, H, mx = 3000, 3700, 110
HEAD = ('An AI tester got 32% of its', 'money from Anthropic employees')
SUB = 'Transluce tests Claude and ChatGPT. Its revenue in 2025:'
LABELS = (('Anthropic employees', RED, RED), ('OpenAI employees', GREEN, GREEN), ('everything else', REST, SEC))
SAYS = 'Transluce prints this itself. On the pages of 15 other testers we found no such number.'
METR = 'METR says it refuses such gifts.'
SOURCE = 'Source: Transluce, Independence and Transparency Policy, Nov. 3, 2026.'


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def shares():
    """the three shares on the card, out of the table"""
    n = [int(r['percent']) for r in table('revenue_2025.tsv')]
    if len(n) != 3 or sum(n) != 100:
        raise ValueError('the shares on the card')
    return n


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
    y = 60
    for t in HEAD:
        D.text((mx, y), t, font=serif(s), fill=RED)
        y += round(s * 1.08)
    y += 50
    s = 100
    while D.textlength(SUB, font=sans(s, 650)) > W - 2 * mx:
        s -= 2
    D.text((mx, y), SUB, font=sans(s, 650), fill=INK)
    y += 190

    # a hundred squares, ten in a row, one for each percent
    n = shares()
    side, gap = 150, 18
    colours = [c for k, (_, c, _) in zip(n, LABELS) for _ in range(k)]
    for i, c in enumerate(colours):
        a, b = mx + i % 10 * (side + gap), y + i // 10 * (side + gap)
        D.rectangle((a, b, a + side, b + side), fill=c)
    x = mx + 10 * (side + gap) + 90
    # each label stands beside its own rows
    for (name, _, ink), k, top, big in zip(LABELS, n, (0, 3.05, 6.0), (430, 250, 250)):
        a = y + round(top * (side + gap))
        D.text((x - big // 25, a), f'{k}%', font=sans(big, 800), fill=ink, anchor='lt')
        b = a + round(big * .73) + 40
        f = 100
        while D.textlength(name, font=sans(f, 700)) > W - mx - x:
            f -= 2
        D.text((x, b), name, font=sans(f, 700), fill=ink, anchor='lt')
    y += 10 * (side + gap) + 60

    D.line((mx, y, W - mx, y), fill=INK, width=6)
    y = para(mx, y + 45, SAYS, sans(100, 700), W - 2 * mx, INK, 130)
    y = para(mx, y, METR, sans(100, 700), W - 2 * mx, INK, 130) + 25
    D.text((mx, y), SOURCE, font=sans(58, 600), fill=MUT)
    y += 120
    if y > H:
        raise ValueError(f'the card is too long: {y}')
    return im.crop((0, 0, W, y))


def difference(im):
    """how many pixels of CARD.png are not as drawn"""
    from PIL import Image, ImageChops
    with Image.open(O / 'CARD.png') as f:
        old = f.convert('RGB')
    if old.size != im.size:
        return im.size[0] * im.size[1]
    r, g, b = ImageChops.difference(old, im).split()
    return im.size[0] * im.size[1] - ImageChops.lighter(ImageChops.lighter(r, g), b).histogram()[0]


if __name__ == '__main__':
    card = draw()
    if '--write' in sys.argv:
        card.save(O / 'CARD.png')
        print('card written', card.size)
    else:
        n = difference(card)
        print(n, 'pixels differ')
        print('card: FAIL' if n else 'card: PASS')
        sys.exit(1 if n else 0)
