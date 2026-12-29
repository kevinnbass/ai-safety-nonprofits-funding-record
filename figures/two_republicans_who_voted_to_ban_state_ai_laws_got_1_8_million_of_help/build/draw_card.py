"""Draws CARD.png out of the tables, the photographed passages, the picture of the ad and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0'
GREEN, RED = '#2f6b4a', '#9a3e20'
W, H = 3600, 5200
mx, gap = 110, 80
CW = (W - 2 * mx - gap) // 2
HEAD = ('$1.8 million for two Republicans', 'who voted to ban state AI laws.')
SUB = "An AI safety group's super PAC spent it. The ban was a part of Trump's tax bill."
FOOT = ("Almost every Republican in the House voted yes on that bill. The Senate then took the ban out, 99 to 1. In June 2026 Maloy said: \u201cI\u2019ve worked to make sure that the states can keep regulating\u201d. "
        'The group is Public First Action, and 94 percent of the money in the super PAC for Maloy and Hern came from it. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. '
        "It says that its money can't be used to influence elections. No filing says whose money paid for the ads.")
SOURCES = 'Sources: H.R. 1 as the House passed it; House roll call 145 of 2025; Energy and Commerce Committee, vote 14, May 13, 2025; Senate vote 363; the super PACs\' FEC reports to Nov. 23, 2026; Public First Action; Politico, Sept. 17, 2026; Deseret News, June 16, 2026.'


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    """what the card says must stand in the tables"""
    V, M = table('the_votes.tsv'), {r['member']: r for r in table('the_money.tsv')}
    if [(r['member'], r['vote'], r['result']) for r in V] != [('Celeste Maloy', 'Yea', '215 to 214'), ('Kevin Hern', 'Yea', '215 to 214'), ('Gabe Evans', 'Yea', '215 to 214'), ('Gabe Evans', 'Nay', '24 to 29')]:
        raise ValueError('the votes')
    d = {n: (r['for_or_against'], r['dollars']) for n, r in M.items()}
    if d != {'Celeste Maloy': ('for', '$998,739'), 'Kevin Hern': ('for', '$808,341'), 'Gabe Evans': ('against', '$599,445')} or round((998739 + 808341) / 1e5) != 18:
        raise ValueError('the money')
    return d


def draw():
    from PIL import Image, ImageDraw, ImageFont
    M = numbers()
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

    def photo(x, y, name, w, cut=None):
        with Image.open(O / 'build' / name) as f:
            p = f.convert('RGB')
        if cut:
            p = p.crop(cut)
        p = p.resize((round(w), round(w * p.size[1] / p.size[0])), Image.LANCZOS)
        im.paste(p, (x, y))
        return y + p.size[1]

    def box(x, y, w, names):
        """photographed passages on white, one below the other"""
        hs = []
        for n in names:
            with Image.open(O / 'build' / n) as f:
                hs.append(round((w - 48) * f.size[1] / f.size[0]))
        end = y + sum(hs) + 34 * (len(hs) - 1) + 48
        D.rectangle((x, y, x + w, end), fill='#ffffff', outline=HAIR, width=4)
        yy = y + 24
        for n in names:
            yy = photo(x + 24, yy, n, w - 48) + 34
        return end

    s = 250
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    D.text((mx, 70), HEAD[0], font=serif(s), fill=INK)
    y = 70 + round(s * 1.1)
    D.text((mx, y), HEAD[1], font=serif(s), fill=RED)
    y += round(s * 1.1) + 24
    D.text((mx, y), SUB, font=sans(74, 600), fill=SEC)
    y += 140

    # panel 1: the two backed, the one attacked
    top, rx, ph = y, mx + CW + gap, 1500
    for x, c, t in ((mx, GREEN, 'BACKED'), (rx, RED, 'ATTACKED')):
        D.rectangle((x, top, x + CW, top + ph), fill='#ffffff', outline=HAIR, width=4)
        D.rectangle((x, top, x + CW, top + 110), fill=c)
        D.text((x + 40, top + 55), t, font=sans(62, 800), fill='#ffffff', anchor='lm')
    yy = top + 150
    for n, st in (('Celeste Maloy', 'Utah'), ('Kevin Hern', 'Oklahoma')):
        D.text((mx + 40, yy), n, font=serif(120), fill=INK)
        D.text((mx + 40, yy + 146), st + ', voted yes on May 22, 2025', font=sans(50, 600), fill=MUT)
        D.text((mx + 40, yy + 232), M[n][1], font=serif(190), fill=GREEN)
        D.text((mx + 40 + D.textlength(M[n][1], font=serif(190)) + 34, yy + 352), 'of help', font=sans(56, 700), fill=GREEN)
        yy += 540
    D.line((mx + 40, yy - 8, mx + CW - 40, yy - 8), fill=HAIR, width=4)
    para(mx + 40, yy + 26, 'The bill said that for ten years no state may enforce its own rules on AI models, with a few exceptions.', sans(56, 600), CW - 80, INK, 72)
    yy = photo(rx + 4, top + 110, 'stills/evans_deciding.jpg', CW - 8, (0, 24, 1280, 672))
    D.text((rx + 40, yy + 20), 'Gabe Evans', font=serif(120), fill=INK)
    w = D.textlength(M['Gabe Evans'][1], font=serif(120))
    D.text((rx + CW - 40, yy + 20), M['Gabe Evans'][1], font=serif(120), fill=RED, anchor='ra')
    D.text((rx + 40, yy + 166), 'Colorado, voted yes, too', font=sans(50, 600), fill=MUT)
    D.text((rx + CW - 40, yy + 166), 'of ads against', font=sans(50, 700), fill=RED, anchor='ra')
    yy = para(rx + 40, yy + 256, 'In committee Evans also voted against striking the ban.', sans(56, 600), CW - 80, INK, 72) + 12
    para(rx + 40, yy, "The ad names the vote of the ban and says Medicaid and tax breaks. It doesn't say AI.", sans(56, 700), CW - 80, RED, 72)
    y = top + ph + 56

    # panel 2: the bill beside the group's own words
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    lw = 1960
    D.text((mx, y + 24), 'The bill they voted for', font=sans(58, 700), fill=INK)
    x2 = mx + lw + gap
    D.text((x2, y + 24), "The group's website", font=sans(58, 700), fill=INK)
    a = y + 116
    b = box(mx, a, lw, ('crops/bill.png',))
    c = box(x2, a, W - mx - x2, ('crops/issues.png',))
    D.text((x2, c + 40), "Its co-founder's \u201clitmus test\u201d", font=sans(58, 700), fill=INK)
    para(x2, c + 124, '\u201cstrong opposition to the preemption of state laws regarding AI, absent a federal framework\u201d', serif(66, 560), W - mx - x2, INK, 78)
    y = b + 50

    # panel 3: one release
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    D.text((mx, y + 24), "The group's release after the election praises the senator who fought the ban, and lists both as winners", font=sans(58, 700), fill=INK)
    a = y + 116
    b = box(mx, a, W - 2 * mx, ('crops/markey.png', 'crops/winners.png'))
    y = b + 46
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 28, FOOT, sans(47, 500), W - 2 * mx, SEC, 60) + 8
    y = para(mx, y, SOURCES, sans(42, 600), W - 2 * mx, MUT, 54)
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
