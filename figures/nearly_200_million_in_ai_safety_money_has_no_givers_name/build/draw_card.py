"""Draws CARD.png out of tables/results.tsv and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(O / 'build'))
import compute
PAPER, INK, SEC, MUT, HAIR = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0'
GREEN, RED = '#2f6b4a', '#9a3e20'
W, H = 3000, 3200
mx = 110
TITLE = ('Nearly $200 million', 'in AI safety money', 'has no giver\u2019s name.')
LEFT, RIGHT = ('GIVER', 'NAMED'), ('NO GIVER\u2019S', 'NAME')
FOOT = ('{} AI safety and policy groups, {} in contributions, tax returns of 2015 to early 2026. Leaving names out is legal.',
        'Not counted: the Future of Life Institute, which names its biggest giver.')
SOURCES = 'Sources: IRS returns of the groups and their payers; the funders\u2019 own lists; the groups\u2019 own pages.'


def numbers():
    r = next(r for r in compute.table('results.tsv') if r['rule'] == 'careful' and r['returns'].startswith('all'))
    return int(r['groups']), int(r['took_in']), int(r['giver_named']), int(r['no_giver_named'])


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

    groups, whole, named, none = numbers()
    million = lambda n: f'${round(n / 10**6)} million'
    s = 320
    while max(D.textlength(t, font=serif(s)) for t in TITLE) > W - 2 * mx:
        s -= 2
    y = 60
    for t, c in zip(TITLE, (INK, INK, RED)):
        D.text((mx, y), t, font=serif(s), fill=c)
        y += round(s * 1.05)
    y += 90
    # one bar: its whole width is all the money
    top, end, w = y, y + 1080, W - 2 * mx
    cut = mx + round(w * named / whole)
    D.rectangle((mx, top, cut, end), fill=GREEN)
    D.rectangle((cut + 24, top, W - mx, end), fill='#ffffff', outline=RED, width=16)
    n = 280     # both numbers in one size, with air to the frame on the right
    while D.textlength(f'${round(none / 10**6)}', font=serif(n, 700)) > W - mx - 16 - 60 - (cut + 24 + 70):
        n -= 2
    for x, big, words, c in ((mx + 80, named, LEFT, '#ffffff'), (cut + 24 + 70, none, RIGHT, RED)):
        D.text((x, top + 70 + (280 - n)), f'${round(big / 10**6)}', font=serif(n, 700), fill=c)
        D.text((x, top + 390), 'million', font=serif(190, 640), fill=c)
        for i, t in enumerate(words):
            D.text((x, top + 760 + i * 130), t, font=sans(112, 800), fill=c)
    y = end + 70
    y = para(mx, y, FOOT[0].format(groups, million(whole)), sans(76, 600), w, INK, 100) + 14
    y = para(mx, y, FOOT[1], sans(76, 600), w, INK, 100) + 24
    y = para(mx, y, SOURCES, sans(52, 550), w, MUT, 68)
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
        print('card written', card.size)
    else:
        n = difference(card)
        print(n, 'pixels differ')
        print('card: FAIL' if n else 'card: PASS')
        sys.exit(1 if n else 0)
