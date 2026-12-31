"""Draws CARD.png out of the tables, the photographed passages and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5200
mx = 110
HEAD = ('Anthropic named five investors.', 'All five have funded media.')
SUB = "Four of them with about $54 million in payments and awards. The fifth one's sum isn't printed."
FOOT = ("Nothing here is illegal by the papers on this page, and nothing here says that a story was changed for a donor. Tarbell says that its donors have no editorial control. The tax returns of Schmidt's foundation don't name AI, and it had paid Grist and National Public Radio (NPR) before 2021. "
        "Moskovitz's sums are awards and Tallinn's recommendations, the two foundations' are payments. Anthropic's release says \u201cand others\u201d behind the five names. Dustin Moskovitz: \u201cOur Anthropic shares are entirely in our foundation - no personal benefit.\u201d")
SOURCES = "Sources: Anthropic, May 28, 2021; Coefficient Giving's list of grants, December 23, 2026, and its team pages; Survival and Flourishing Fund, 2024 to 2026; tax returns of the BEMC Foundation and the Schmidt Family Foundation, 2021 to 2025; ChinaTalk, About; Vox, July 17, 2023; the Swiss commercial gazette; Moskovitz on Bluesky, March 30, 2026."
BLUE, GREEN, SAND = '#2f5d8a', '#4b7f5c', '#b08a3e'


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def flows():
    v = lambda t: int(t.strip('$').replace(',', '')) if t[0] == '$' else 0
    out = {}
    for r in table('the_gifts.tsv'):
        out[r['investor'], r['for']] = out.get((r['investor'], r['for']), 0) + v(r['dollars'])
    return out


def numbers():
    F = flows()
    want = {('Dustin Moskovitz', 'Tarbell Center for AI Journalism'): 22101930, ('Dustin Moskovitz', 'ChinaTalk'): 3000000, ('Jaan Tallinn', 'Tarbell Center for AI Journalism'): 2110000, ('James McClave', 'Vox Media, Future Perfect'): 7935269,
            ('Eric Schmidt', 'Grist'): 11500000, ('Eric Schmidt', 'National Public Radio'): 7248871, ('Center for Emerging Risk Research', 'ChinaTalk'): 0}
    if F != want or sum(F.values()) != 53896070 or len(table('five_journalists.tsv')) != 5:
        raise ValueError('the sums')
    return F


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

    def para(x, y, t, f, width, fill, lh):
        for line in wrap(t, f, width):
            D.text((x, y), line, font=f, fill=fill)
            y += lh
        return y

    def title(y, t, x=mx, x2=W - mx):
        D.line((x, y, x2, y), fill=INK, width=5)
        D.text((x, y + 26), t, font=sans(62, 700), fill=INK)

    F = numbers()
    s = 250
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    D.text((mx, 70), HEAD[0], font=serif(s), fill=INK)
    y = 70 + round(s * 1.1)
    D.text((mx, y), HEAD[1], font=serif(s), fill=ACCT)
    y += round(s * 1.1) + 26
    D.text((mx, y), SUB, font=sans(74, 600), fill=SEC)
    y += 150

    # panel 1: the flow
    k = 19 / 10 ** 6
    lw, rw = 1000, 960
    xl, xr = mx + lw, W - mx - rw
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    D.text((mx, y + 24), 'The five investors', font=sans(58, 700), fill=INK)
    D.text((xr, y + 24), 'What they funded', font=sans(58, 700), fill=INK)
    y += 130
    money = lambda n: f'${n / 10 ** 6:.1f} million'.replace('.0 ', ' ')
    LEFT = (('Jaan Tallinn', "led Anthropic's round, through a fund", GREEN, 200), ('Dustin Moskovitz', 'donor group Coefficient Giving', BLUE, 520), ('Center for Emerging Risk Research', 'called Macroscopic Ventures today', GREY, 250), ('James McClave', 'BEMC Foundation', ACC, 200), ('Eric Schmidt', 'Schmidt Family Foundation', SAND, 390))
    RIGHT = (('Tarbell Center for AI Journalism', 'Tarbell', 'places reporters on AI in newsrooms, six at TIME', 500), ('ChinaTalk', 'ChinaTalk', 'China and chips; Anthropic gave, too', 214), ('Vox Media, Future Perfect', "Vox's Future Perfect", 'AI safety and four other subjects', 214), ('Grist', 'Grist', 'climate news', 250), ('National Public Radio', 'NPR', 'radio news', 200))
    gapy = 34
    L, R = {}, {}
    yy = y
    for n, sub, col, h in LEFT:
        L[n] = (yy, h, col)
        D.rectangle((mx, yy, xl, yy + h), fill='#ffffff', outline=HAIR, width=4)
        D.rectangle((xl - 22, yy, xl, yy + h), fill=col)
        big = 66 if len(n) > 20 else 84
        D.text((mx + 34, yy + 22), n if len(n) < 21 else 'Center for Emerging Risk', font=serif(big), fill=INK)
        off = 0
        if len(n) > 20:
            D.text((mx + 34, yy + 84), 'Research', font=serif(big), fill=INK)
            off = 52
        D.text((mx + 34, yy + 122 + off - (18 if off else 0)), sub, font=sans(44, 600), fill=MUT)
        if h > 380:
            total = sum(v for (a, b), v in F.items() if a == n)
            D.text((mx + 34, yy + h - 130), money(total), font=serif(92), fill=col)
            D.text((mx + 34 + D.textlength(money(total), font=serif(92)) + 24, yy + h - 88), 'in all', font=sans(44, 600), fill=MUT)
        yy += h + gapy
    end = yy
    yy = y
    for n, show, sub, h in RIGHT:
        R[n] = (yy, h)
        D.rectangle((xr, yy, W - mx, yy + h), fill='#ffffff', outline=HAIR, width=4)
        yy += h + gapy + (18 if n != 'NPR' else 0)
    end = max(end, yy)

    def band(x0, a0, x1, a1, th, col, dashed=False):
        layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
        q = ImageDraw.Draw(layer)
        rgb = tuple(int(col[i:i + 2], 16) for i in (1, 3, 5))
        n = 160
        P = []
        for i in range(n + 1):
            t = i / n
            e = t * t * (3 - 2 * t)
            P.append((x0 + (x1 - x0) * t, a0 + (a1 - a0) * e))
        if dashed:
            for i in range(0, n, 8):
                q.line([P[i], P[min(i + 4, n)]], fill=rgb + (255,), width=12)
        else:
            q.polygon([(px, py) for px, py in P] + [(px, py + th) for px, py in reversed(P)], fill=rgb + (120,))
        im.paste(Image.alpha_composite(im.convert('RGBA'), layer).convert('RGB'))

    lo = {n: v[0] + 14 for n, v in L.items()}
    ro = {n: v[0] + 14 for n, v in R.items()}
    lo['Center for Emerging Risk Research'] += 110
    labels = []
    for (a, b), v in sorted(F.items(), key=lambda z: ([q[0] for q in LEFT].index(z[0][0]), [q[0] for q in RIGHT].index(z[0][1]))):
        th = max(v * k, 0)
        col = L[a][2]
        if v:
            band(xl, lo[a], xr, ro[b], th, col)
            labels.append((lo[a], ro[b], th, v, a, b))
            lo[a] += th + 6
            ro[b] += th + 6
        else:
            band(xl, lo[a], xr, ro[b] + 40, 0, col, True)
            labels.append((lo[a], ro[b] + 40, 0, 0, a, b))
    for a0, a1, th, v, a, b in labels:
        t = money(v) if v else 'sum not printed'
        size = 92 if v > 2e7 else 66 if v else 48
        f = serif(size) if v else sans(size, 700)
        w = D.textlength(t, font=f)
        frac = .5 if th > 90 else .25 if v else .68  # a thin band has its sum under it
        cx, cy = xl + (xr - xl) * frac, a0 + (a1 - a0) * frac * frac * (3 - 2 * frac) + th / 2
        if v and th < 90:
            cy += th / 2 + 42
        if not v:
            D.rectangle((cx - w / 2 - 14, cy - 34, cx + w / 2 + 14, cy + 34), fill=PAPER)
        D.text((cx, cy), t, font=f, fill=INK, anchor='mm')
    for n, show, sub, h in RIGHT:
        yy = R[n][0]
        D.text((xr + 40, yy + 26), show, font=serif(88), fill=INK)
        z = yy + 132
        for line in wrap(sub, sans(46, 600), rw - 70):
            D.text((xr + 40, z), line, font=sans(46, 600), fill=MUT)
            z += 58
    y = end + 30

    # panel 2: the two passages
    def photo(x, y, name, w):
        with Image.open(O / 'build' / 'crops' / name) as f:
            p = f.convert('RGB')
        p = p.resize((round(w - 60), round((w - 60) * p.size[1] / p.size[0])), Image.LANCZOS)
        D.rectangle((x, y, x + w, y + p.size[1] + 56), fill='#ffffff', outline=HAIR, width=4)
        im.paste(p, (x + 30, y + 28))
        return y + p.size[1] + 56

    full = W - 2 * mx
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    D.text((mx, y + 24), "Anthropic's own release, May 28, 2021", font=sans(58, 700), fill=INK)
    y = photo(mx, y + 118, 'release.png', full) + 34
    D.text((mx, y), "Vox told its readers in brackets, in its long profile of Anthropic, July 17, 2023", font=sans(58, 700), fill=INK)
    y = photo(mx, y + 94, 'vox.png', full) + 48

    # panel 3: the people
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    D.text((mx, y + 24), "At least five journalists went from TIME and Vox to Moskovitz's donor group", font=sans(58, 700), fill=INK)
    y += 138
    J = table('five_journalists.tsv')
    cw = (full - 4 * 30) // 5
    for i, r in enumerate(J):
        x = mx + i * (cw + 30)
        D.rectangle((x, y, x + cw, y + 270), fill='#ffffff', outline=HAIR, width=4)
        D.rectangle((x, y, x + cw, y + 12), fill=BLUE)
        D.text((x + 26, y + 34), r['month'], font=serif(68), fill=INK)
        z = y + 122
        for line in wrap(f"{r['came_from']}: {r['what_they_were_there']}", sans(42, 600), cw - 44):
            D.text((x + 26, z), line, font=sans(42, 600), fill=SEC)
            z += 48
    y += 270 + 50
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 28, FOOT, sans(46, 400), W - 2 * mx, MUT, 59) + 8
    y = para(mx, y, SOURCES, sans(42, 600), W - 2 * mx, SEC, 54)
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
