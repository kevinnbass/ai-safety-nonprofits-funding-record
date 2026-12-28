"""Draws CARD.png out of the tables, the photographed passage and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5400
mx = 110
KICK = "DUSTIN MOSKOVITZ, CARI TUNA AND CALIFORNIA'S PIG LAW OF 2018"
HEAD = ('$4 million in, $353 million more', "for California's pork.")
FOOT = ("The $353 million is an estimate by economists of North Dakota State University and the Department of Agriculture, for grocery stores in California, January 2024 to January 2026. The percentages are from a paper of July 2025 by the same team. Voters were told that prices would rise, and about 63 percent voted yes, for the animals. "
        "Nobody has shown that the law would have failed without the $4 million, or that the $250,000 stopped the bill. The group on AI laws says that it's independent of its donors. Almost all of the $12.7 million is marked as general support.")
SOURCES = "Sources: two papers of the Agricultural Risk Policy Center; tax returns of the Open Philanthropy Action Fund, now Coefficient Giving Action Fund, and of Americans for Responsible Innovation; Coefficient Giving's list; Senate vote 363 of 2025; H.R. 11270."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    v = lambda t: float(t.strip('$').replace(',', ''))
    P, F, G, L = table('prices.tsv'), table('the_fund_paid.tsv'), table('the_group.tsv'), table('the_donors_list.tsv')
    t = lambda y, to: sum(v(r['dollars']) for r in F if int(r['year']) in y and r['to'].startswith(to))
    if [(r['cut'], r['percent_dearer_by_the_paper_of_2025']) for r in P] != [('loins', '32'), ('ribs', '22'), ('shoulders', '18.5'), ('bacon', '12.9')]:
        raise ValueError('the prices')
    if (t((2018,), 'Yes on'), t((2023,), 'Comp') + t((2023,), 'Farm'), t((2024, 2025), 'Americans')) != (4e6, 760000, 12729600) or G[-1]['share'] != '83 percent' or (L[-1]['dollars'], L[-1]['title']) != ('$250,000', 'Issue Education on the Save Our Bacon Act'):
        raise ValueError('the payments')
    return P


def draw():
    from PIL import Image, ImageDraw, ImageFont
    prices = numbers()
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

    def mid(x, y, t, f, fill):
        D.text((x - D.textlength(t, font=f) / 2, y), t, font=f, fill=fill)

    D.text((mx, 80), KICK, font=sans(56, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    s = 226
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    D.text((mx, 212), HEAD[0], font=serif(s), fill=INK)
    y = 212 + round(s * 1.14)
    D.text((mx, y), HEAD[1], font=serif(s), fill=ACCT)
    y += round(s * 1.14) + 74

    full = W - 2 * mx

    NAVY, GREY2 = '#1f3b57', '#b9b3a4'

    # panel 1: the prices, and the page that says it
    title(y, '1  How much dearer the law made pork in California, in percent')
    y += 140
    for r in prices:
        q = float(r['percent_dearer_by_the_paper_of_2025'])
        b = r['cut'] == 'bacon'
        D.text((mx, y), {'loins': 'Loins', 'ribs': 'Ribs', 'shoulders': 'Shoulders', 'bacon': 'Bacon'}[r['cut']], font=sans(62, 700 if b else 500), fill=ACCT if b else INK)
        D.rectangle((mx + 420, y + 6, mx + 420 + 76 * q, y + 70), fill=ACC if b else GREY2)
        D.text((mx + 420 + 76 * q + 26, y), ('about ' if r['cut'] == 'loins' else '') + r['percent_dearer_by_the_paper_of_2025'], font=sans(62, 700), fill=ACCT if b else INK)
        y += 96
    y += 24
    with Image.open(O / 'build' / 'crops' / 'study.png') as f:
        c = f.convert('RGB')
    w = full - 50
    c = c.resize((round(w), round(w * c.size[1] / c.size[0])), Image.LANCZOS)
    D.rectangle((mx, y, W - mx, y + c.size[1] + 40), fill='#ffffff', outline=HAIR, width=4)
    im.paste(c, (mx + 25, y + 20))
    y += c.size[1] + 40 + 50

    # panel 2: one fund
    title(y, '2  What one fund paid: the action fund of Open Philanthropy, now Coefficient Giving')
    y += 140
    for t, q, lab, col in (("For California's pig law, 2018", 4.0, '$4 million, nobody gave the campaign more', ACC), ('Against a bill to undo such laws, 2023', .76, '$760,000', ACC), ('To a group on AI laws, 2024 and 2025', 12.7296, '$12.7 million', NAVY)):
        D.text((mx, y), t, font=sans(54, 600), fill=INK)
        x = mx + 1230
        D.rectangle((x, y + 4, x + 118 * q, y + 66), fill=col)
        D.text((x + 118 * q + 26, y), lab, font=sans(54, 700), fill=INK)
        y += 92
    y = para(mx + 1230, y - 4, 'The group is Americans for Responsible Innovation. That is 83 percent of all it was given.', sans(48, 500), W - 2 * mx - 1230, SEC, 60) + 40

    # panel 3: the pigs and AI
    title(y, '3  States write the rules, Congress gets a bill against them')
    y += 132
    half = (full - 90) / 2
    top = y
    ends = []
    for k, (h, col, L) in enumerate((('Pigs', ACCT, ('The Save Our Bacon Act would have undone the state laws.', 'June 2026: Coefficient Giving awards $250,000 for "Issue Education on the Save Our Bacon Act".', 'December 2026: Congress passes the farm bill without it.')), ('AI', NAVY, ('May 2025: The House votes to ban state AI laws for ten years.', 'Americans for Responsible Innovation hosts a press conference of state lawmakers against the ban.', 'July 1, 2025: The Senate throws the ban out, 99 to 1.')))):
        x = mx + k * (half + 90)
        yy = top
        D.text((x, yy), h, font=serif(110), fill=col)
        yy += 146
        for t in L:
            D.ellipse((x, yy + 18, x + 24, yy + 42), fill=col)
            yy = para(x + 48, yy, t, sans(52, 500), half - 48, INK, 66) + 18
        ends.append(yy)
    D.line((mx + half + 45, top + 10, mx + half + 45, max(ends) - 20), fill=HAIR, width=4)
    y = max(ends) + 6
    y += 14
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 28, FOOT, sans(46, 400), W - 2 * mx, MUT, 59) + 6
    y = para(mx, y, SOURCES, sans(46, 600), W - 2 * mx, SEC, 59)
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
