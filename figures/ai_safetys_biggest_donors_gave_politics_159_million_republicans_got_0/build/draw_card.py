"""Draws CARD.png out of the tables and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from decimal import Decimal
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT = '#faf9f5', '#141413', '#4a4843', '#77736a'
GREEN, RED = '#2f6b4a', '#9a3e20'
SOFT, HAIR, GREY = '#7fa38d', '#e1dcd0', '#b9b3a4'
W, H, mx = 3000, 3750, 110
KICK = 'WHO FUNDS AI SAFETY, AND WHERE THEIR POLITICAL MONEY GOES'
HEAD = ('AI safety\u2019s biggest donors gave', 'politics {}.', 'Republicans got $0.')
SUB = 'Every federal gift from Dustin Moskovitz, who co-founded Facebook, and Cari Tuna, the main funders of Coefficient Giving, from 2013 to November 23, 2026: 103 gifts and refunds'
FOOT = ('Personal gifts, all legal. State and city politics and nonprofits that don\u2019t name their donors aren\u2019t in it. Two think tanks on the right got $1.3 million in AI grants from Coefficient Giving, which moves other donors\u2019 money, too. Gray: PACs without ads for or against a party in our table, $5.3 million.')
SOURCES = 'Sources: Federal Election Commission; Coefficient Giving, team page and list of AI grants; Bluesky.'
NAMES = {'C00669259': 'Future Forward', 'C00484642': 'Senate Majority PAC', 'C00486845': 'LCV Victory Fund', 'C00495861': 'Priorities USA', 'C00341396': 'MoveOn', 'C00620971': 'For Our Future',
         'C00632554': 'Real Justice PAC', 'C00825703': 'FFPA', 'C00428557': 'Color of Change PAC', 'C00744946': 'Harris Victory Fund', 'C00658476': 'Democratic Grassroots Victory', 'C00550566': 'Civic Innovation USA',
         'C00625509': 'Republicans for Clinton', 'C00586537': 'Hillary Victory Fund', 'C00042366': 'Senate Democrats (DSCC)', 'C00748798': 'Center for Essential Information', 'C00623082': 'Not Who We Are PAC', 'C00567479': 'People\u2019s Action Movement',
         'C00580068': 'Progressive Turnout Project', 'C00620013': 'Schumer Committee for the Majority', 'C00000935': 'House Democrats (DCCC)', 'C00010603': 'Democratic National Committee', 'C00019331': 'Democratic Party of Wisconsin',
         'C00541227': 'Sean Eldridge for Congress', 'C00105668': 'California Democratic Party', 'C00104471': 'New Jersey Democrats', 'C00141812': 'Maryland Democrats', 'C00161786': 'Colorado Democratic Party', 'C00685628': 'Vote Rev PAC',
         'C00647537': 'Randy Bryce for Congress', 'C00650622': 'Rural Objective PAC', 'C00641381': 'McCready for Congress', 'C00646745': 'Amy McGrath for Congress', 'C00575209': 'Angie Craig for Congress', 'C00653923': 'Veronica Escobar for Congress', 'C00638510': 'Andrew Janz for Congress'}
WORDS = (('Moskovitz on Bluesky, January 21, 2026', '\u201cI\u2019m also one of the top dem donors.\u201d', 'one of the top dem donors'),
         ('Coefficient Giving on Moskovitz and Tuna', '\u201che and Cari are Coefficient Giving\u2019s main funders\u201d', 'main funders'))


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x, strict=True)) for x in lines[1:]]


def numbers():
    """the three numbers on the card, out of the tables"""
    G = [r for r in table('gifts.tsv') if r['counted'] == 'yes']
    C = table('committees.tsv')
    if any(r['side'] == 'Republican' for r in C) or {r['committee_id'] for r in G} != {r['committee_id'] for r in C}:
        raise ValueError('a Republican committee, or a committee without a side')
    million = lambda x: f'${x / 10**6:.0f} million'
    s = lambda R: sum((Decimal(r['dollars']) for r in R), Decimal(0))
    return million(s(G)), '$0', million(s([r for r in G if r['committee_id'] == 'C00669259']))


def years():
    """the dollars by election, out of the gifts"""
    Y = {}
    for r in table('gifts.tsv'):
        if r['counted'] == 'yes':
            Y[r['election']] = Y.get(r['election'], Decimal(0)) + Decimal(r['dollars'])
    return sorted(Y.items())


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

    since, zero, dem = numbers()
    C = [(r['committee_id'], Decimal(r['dollars']), r['side'] == 'Democratic') for r in table('committees.tsv')]
    full = W - 2 * mx
    short = lambda v: f'${v / 10**6:.1f}'.replace('.0', '') + ' million' if v >= 10**6 else f'${v:,.0f}'

    def title(y, t, x=mx, x2=W - mx):
        D.line((x, y, x2, y), fill=INK, width=5)
        D.text((x, y + 22), t, font=sans(52, 700), fill=INK)
        return y + 110

    D.text((mx, 62), KICK, font=sans(46, 600), fill=MUT)
    D.line((mx, 138, W - mx, 138), fill=HAIR, width=4)
    a, b, c = HEAD[0], HEAD[1].format(since), HEAD[2]
    s = 230
    while D.textlength(a, font=serif(s)) > full or D.textlength(b + ' ' + c, font=serif(s)) > full:
        s -= 2
    D.text((mx, 160), a, font=serif(s), fill=INK)
    y = 160 + round(s * 1.12)
    D.text((mx, y), b, font=serif(s), fill=GREEN)
    D.text((mx + D.textlength(b + ' ', font=serif(s)), y), c, font=serif(s), fill=RED)
    y = para(mx, y + round(s * 1.28), SUB, sans(46, 500), full, SEC, 60) + 34

    # panel 1: a map of areas, one square inch is the same money everywhere
    y = title(y, '1  Where it went: all 36 committees, drawn to size')
    tw, th, top = 2140, 1130, y
    total = sum(v for _, v, _ in C)
    px = lambda v: float(v / total) * tw * th
    G6 = C[:6]
    rest = C[6:]
    w1 = px(G6[0][1]) / th

    def area(x0, y0, x1, y1, col):
        D.rectangle((round(x0), round(y0), round(x1) - 5, round(y1) - 5), fill=col)

    area(mx, top, mx + w1, top + th, GREEN)
    D.text((mx + 50, top + 60), '$108', font=serif(400, 700), fill='#ffffff')
    D.text((mx + 56, top + 440), 'million', font=serif(190, 640), fill='#ffffff')
    D.text((mx + 60, top + 700), 'Future Forward', font=sans(92, 750), fill='#ffffff')
    para(mx + 60, top + 820, 'the super PAC with ads for Joe Biden and Kamala Harris and against Donald Trump', sans(58, 500), w1 - 130, '#ffffff', 76)
    x0, x1, yy = mx + w1, mx + tw, top

    def fits(t, size, w):
        while D.textlength(t, font=serif(size, 700)) > w:
            size -= 2
        return size

    def block(x, y0, w, h, i, big):
        n, v, _ = C[i]
        area(x, y0, x + w, y0 + h, GREEN)
        big = fits(short(v), big, w - 56)
        D.text((x + 26, y0 + 18), short(v), font=serif(big, 700), fill='#ffffff')
        para(x + 28, y0 + 24 + round(big * 1.12), NAMES[n], sans(44, 650), w - 44, '#ffffff', 52)

    h = px(G6[1][1]) / (x1 - x0)
    block(x0, yy, x1 - x0, h, 1, 104)
    yy += h
    for i, j in ((2, 3), (4, 5)):
        h = px(C[i][1] + C[j][1]) / (x1 - x0)
        w = px(C[i][1]) / h
        block(x0, yy, w, h, i, 62)
        block(x0 + w, yy, x1 - x0 - w, h, j, 62)
        yy += h
    x = x0
    for g in (True, False):
        v = sum(m for _, m, d in rest if d is g)
        w = px(v) / (top + th - yy)
        area(x, yy, x + w, top + th, SOFT if g else GREY)
        n = sum(d is g for _, _, d in rest)
        D.text((x + 24, yy + 16), short(v), font=serif(fits(short(v), 54, w - 50), 700), fill='#ffffff' if g else INK)
        para(x + 26, yy + 84, f'{n} more', sans(42, 650), w - 40, '#ffffff' if g else INK, 50)
        x += w
    # the other side
    rx, rw = mx + tw + 60, W - mx - (mx + tw + 60)
    D.text((rx + rw // 2, top + 540), zero, font=serif(430, 700), fill=RED, anchor='ms')
    D.line((rx, top + 612, W - mx, top + 612), fill=RED, width=12)
    yy = top + 640
    for t in ('to Republicans who', 'ran for Congress or', 'president', '', 'to the Republican', 'Party'):
        D.text((rx, yy), t, font=sans(58, 700), fill=RED)
        yy += 74 if t else 26
    y = top + th + 34

    # the thirty smaller ones, by name
    D.text((mx, y), 'The 30 smaller ones, by name. “Republicans for Clinton” was a group for Hillary Clinton.', font=sans(46, 700), fill=INK)
    y += 70
    cw = (full - 100) // 3
    for i, (n, v, g) in enumerate(rest):
        c, r = divmod(i, 10)
        x, yy = mx + c * (cw + 50), y + r * 54
        hot = n == 'C00625509'
        if hot:
            D.rectangle((x - 8, yy - 2, x + cw + 8, yy + 50), fill='#ffe694')
        D.rectangle((x, yy + 12, x + 24, yy + 36), fill=SOFT if g else GREY)
        D.text((x + 40, yy), NAMES[n], font=sans(40, 700 if hot else 500), fill=INK)
        t = f'${v:,.0f}'
        D.text((x + cw - D.textlength(t, font=sans(40, 700)), yy), t, font=sans(40, 700), fill=INK)
    y += 10 * 54 + 34

    # panels 2 and 3
    lw = 1500
    rx = mx + lw + 90
    ty = title(y, '2  By election: most of it when a president was elected', mx, mx + lw)
    Y, base = years(), ty + 520
    bw = lw / len(Y)
    top_v = max(v for _, v in Y)
    for i, (e, v) in enumerate(Y):
        x = mx + i * bw + 16
        hh = float(v / top_v) * 420
        D.rectangle((x, base - max(4, hh), x + bw - 32, base), fill=GREEN if e in ('2016', '2020', '2024') else SOFT)
        t = f'${v / 10**6:.1f}M' if v >= 10**6 else f'${v:,.0f}'
        D.text((x + (bw - 32) / 2, base - max(4, hh) - 34), t, font=sans(48, 700), fill=INK, anchor='mm')
        D.text((x + (bw - 32) / 2, base + 36), e, font=sans(46, 600), fill=SEC, anchor='mm')
    D.line((mx, base, mx + lw, base), fill=INK, width=5)
    yy = title(y, '3  In their own words', rx)
    for lab, q, m in WORDS:
        D.text((rx, yy), lab, font=sans(42, 600), fill=SEC)
        yy += 64
        f = serif(74, 560)
        cur, L = '', []
        for z in q.split():
            k = (cur + ' ' + z).strip()
            if D.textlength(k, font=f) > W - mx - rx:
                L.append(cur)
                cur = z
            else:
                cur = k
        L.append(cur)
        i, pos = q.index(m), 0
        for l in L:
            j = q.index(l, pos)
            u, v = max(i, j), min(i + len(m), j + len(l))
            if u < v:
                D.rectangle((rx + D.textlength(l[:u - j], font=f) - 4, yy + 2, rx + D.textlength(l[:v - j], font=f) + 4, yy + 78), fill='#ffe694')
            D.text((rx, yy), l, font=f, fill=INK)
            pos = j + len(l)
            yy += 90
        yy += 34
    y = max(base + 80, yy) + 26
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 24, FOOT, sans(40, 450), full, MUT, 52) + 8
    y = para(mx, y, SOURCES, sans(40, 600), full, SEC, 52)
    print('the last line ends at', round(y), 'of', H)
    if y + 40 > H:
        raise ValueError(f'the card is too long: {y}')
    return im.crop((0, 0, W, round(y) + 40))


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
