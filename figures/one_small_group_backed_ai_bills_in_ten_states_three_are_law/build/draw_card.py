"""Draws CARD.png out of tables/bills.tsv, tables/money.tsv, the outlines of the states and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT = '#faf9f5', '#141413', '#4a4843', '#77736a'
RED, TAN, GREY = '#9a3e20', '#e2ab8f', '#e4dfd3'
W, mx = 3000, 110
HEAD = ('One small group backed AI bills', 'in ten states. ', 'Three are law.')
AB = {'California': 'CA', 'New York': 'NY', 'Illinois': 'IL', 'New Jersey': 'NJ', 'Massachusetts': 'MA', 'Michigan': 'MI',
      'Utah': 'UT', 'Nebraska': 'NE', 'Tennessee': 'TN', 'Colorado': 'CO'}
# where the middle of a label stands, moved from the middle of the state (pixels)
MOVE = {'CA': (-45, 20), 'MI': (0, 40), 'NY': (25, 0), 'IL': (0, 0), 'TN': (0, 0), 'NJ': (190, 95), 'MA': (150, -150)}
SOURCES = "Sources: the group's own list of bills, Dec. 8, 2026; its tax returns; the texts of the bills."


def table(name):
    lines = [x.split('\t') for x in (O / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def facts():
    """what the card says, out of the tables"""
    b = [r for r in table('tables/bills.tsv') if r['about'] == 'AI']
    m = {r['what']: int(r['value']) for r in table('tables/money.tsv')}
    took = m['Taken in, 2024'] + m['Taken in, 2025']
    unnamed = took - max(m["Recommended for it by Jaan Tallinn's fund, 2025"], m['Advance grant the same fund prints beside it'])
    if unnamed <= 5 * 10**6:
        raise ValueError('more than $5 million')
    return {'bills': len(b), 'states': {AB[r['state']] for r in b}, 'law': {AB[r['state']] for r in b if r['law'] == 'yes'},
            'checkers': sum(r['checkers'] == 'required' for r in b), 'took': f'${took / 10**6:.1f} million', 'unnamed': unnamed}


def lines():
    f = facts()
    return (('The Secure AI Project', f"took in {f['took']}. For more than $5 million, we found no giver's name."),
            ('What the bills ask for', f"At least {['','one','two','three','four','five','six'][f['checkers']]} of its {f['bills']} AI bills would make companies hire or pay outside checkers."))


def draw():
    from PIL import Image, ImageDraw, ImageFont
    f = facts()
    if (len(f['states']), len(f['law'])) != (10, 3):
        raise ValueError('the title')
    im = Image.new('RGB', (W, 4200), PAPER)
    D = ImageDraw.Draw(im)
    cache = {}

    def font(name, size, weight):
        if (name, size, weight) not in cache:
            t = ImageFont.truetype(str(O / 'build' / 'fonts' / name), size)
            v = []
            for q in t.get_variation_axes():
                n = q['name'].decode() if isinstance(q['name'], bytes) else q['name']
                v.append(weight if 'eight' in n else min(max(size, q['minimum']), q['maximum']))
            t.set_variation_by_axes(v)
            cache[name, size, weight] = t
        return cache[name, size, weight]

    serif = lambda s, w=640: font('newsreader.woff2', s, w)
    sans = lambda s, w: font('inter.woff2', s, w)

    def para(x, y, t, fo, width, fill, lh):
        cur = ''
        for z in t.split() + [None]:
            k = (cur + ' ' + z).strip() if z else None
            if k is None or D.textlength(k, font=fo) > width:
                D.text((x, y), cur, font=fo, fill=fill)
                y += lh
                cur = z
            else:
                cur = k
        return y

    y = 60
    s = 260
    while D.textlength(HEAD[0], font=serif(s)) > W - 2 * mx:
        s -= 2
    D.text((mx, y), HEAD[0], font=serif(s), fill=INK)
    y += round(s * 1.05)
    D.text((mx, y), HEAD[1], font=serif(s), fill=INK)
    D.text((mx + D.textlength(HEAD[1], font=serif(s)), y), HEAD[2], font=serif(s), fill=RED)
    y += round(s * 1.05) + 100

    # the map, drawn at twice the size and made smaller
    P = [(r['state'], [tuple(map(float, c.split(','))) for c in r['outline'].split(' ')]) for r in table('build/states_outline.tsv')]
    X = [c[0] for _, q in P for c in q]
    Y = [c[1] for _, q in P for c in q]
    k = (W - 2 * mx) / (max(X) - min(X))
    mh = round((max(Y) - min(Y)) * k)
    big = Image.new('RGB', (2 * W, 2 * (mh + 20)), PAPER)
    B = ImageDraw.Draw(big)
    at = lambda c: (mx + (c[0] - min(X)) * k, 10 + (max(Y) - c[1]) * k)
    box = {}
    for st, q in P:
        q = [at(c) for c in q]
        col = RED if st in f['law'] else TAN if st in f['states'] else GREY
        B.polygon([(2 * a, 2 * b) for a, b in q], fill=col)
        B.line([(2 * a, 2 * b) for a, b in q], fill=PAPER, width=9, joint='curve')
        if st in f['states']:
            area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:]))) / 2
            if area > box.get(st, (0,))[0]:
                xs, ys = [a for a, _ in q], [b for _, b in q]
                box[st] = (area, (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
    im.paste(big.resize((W, mh + 20), Image.LANCZOS), (0, y))
    for st, (_, cx, cy) in sorted(box.items()):
        dx, dy = MOVE.get(st, (0, 0))
        out = st in ('NJ', 'MA')
        if out:
            D.line((cx, y + cy, cx + dx - (62 if st == 'NJ' else 0), y + cy + dy + (0 if st == 'NJ' else 50)), fill=INK, width=6)
        D.text((cx + dx, y + cy + dy), st, font=sans(92, 800), fill=INK if st not in f['law'] else '#ffffff', anchor='mm')
    y += mh + 60

    # what the colours mean
    x = mx
    for col, t in ((RED, 'Law'), (TAN, 'Bill, not law')):
        D.rectangle((x, y, x + 90, y + 90), fill=col)
        D.text((x + 120, y + 45), t, font=sans(84, 700), fill=INK, anchor='lm')
        x += 120 + round(D.textlength(t, font=sans(84, 700))) + 110
    y += 160
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y += 45
    for a, b in lines():
        D.text((mx, y), a, font=sans(80, 800), fill=RED)
        y = para(mx, y + 116, b, serif(118, 560), W - 2 * mx, INK, 134) + 40
    y = para(mx, y + 5, SOURCES, sans(46, 600), W - 2 * mx, MUT, 62)
    im = im.crop((0, 0, W, round(y) + 45))
    if im.size[1] > 1.25 * W:
        raise ValueError(f'the card is too tall: {im.size[1]}')
    return im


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
