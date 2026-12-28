"""Draws CARD.png out of the tables, the photographed passage and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5400
mx = 110
KICK = 'THE PAC OF REP. NATHANIEL MORAN, REPUBLICAN OF TEXAS, JANUARY 2025 TO NOVEMBER 2026'
HEAD = ('First in Texas: 31 people gave,', '11 are AI safety donors.')
FOOT = ("It's legal, and it's the donors' own money. AI safety donors had given to Moran's campaign and joint fund before, from June 2025 on, and these eleven gave to dozens of other politicians of both parties in the same five weeks. Other PACs gave First in Texas $57,000. The trader later gave to an AI safety PAC, too. No paper that we found says why the eleven gave, or that anybody asked them to. "
        "Six of the eleven work at Anthropic and one at Redwood Research; the other four had listed METR or given to PACs of the AI safety world.")
SOURCES = "Sources: reports of First in Texas PAC and eight other committees to the Federal Election Commission; H.R. 9917; bill status files of Congress; Transformer, Dec. 1, 2026."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    v = lambda t: float(t.strip('$').replace(',', ''))
    T, E, B, C = table('the_people.tsv'), table('the_eleven.tsv'), table('the_seven_bills.tsv'), table('the_pacs.tsv')
    n = {k: [r for r in T if r['kind'] == k] for k in ('AI safety donor', 'Texan', 'other')}
    if [(len(x), round(sum(v(r['dollars']) for r in x), 2)) for x in n.values()] != [(11, 50500), (19, 78717.68), (1, 5000)] or len(T) != 31:
        raise ValueError('the 31')
    ai = sorted(r['first_gift'] for r in n['AI safety donor'])
    if (ai[0], ai[-1]) != ('2026-08-20', '2026-09-24') or any(r['lives_in'] == 'TX' for r in n['AI safety donor']) or any(r['lives_in'] != 'TX' for r in n['Texan']) or n['other'][0]['lives_in'] != 'NY':
        raise ValueError('the days or the States')
    if len(E) != 11 or sum(r['why_we_count_them'] == 'works at Anthropic' for r in E) != 6 or sum(v(r['dollars']) for r in C) != 57000:
        raise ValueError('the eleven or the PACs')
    if [r['moran_signed'] for r in B] != ['2025-11-07', '2025-11-12', '2025-12-12', '2026-01-20', '2026-04-20', '2026-06-25', '2026-07-23']:
        raise ValueError('the bills')
    s = [r for r in T if r['way_in'] == 'straight']
    if len(s) != 8 or sum(v(r['dollars']) for r in s) != 40000 or any(r['lives_in'] == 'TX' for r in s) or sum(r['kind'] == 'AI safety donor' for r in s) != 7:
        raise ValueError('the eight')
    return T, B


def draw():
    from PIL import Image, ImageDraw, ImageFont
    people, bills = numbers()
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

    # panel 1: a dot for every donor, in the month of the first gift
    title(y, '1  One dot for each donor, in the month of the first gift')
    slots = ['2024-09'] + [f'{q}-{i:02d}' for q in (2025, 2026) for i in range(1, 13)][:23]
    names = ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'June', 'July', 'Aug', 'Sept', 'Oct', 'Nov', 'Dec')
    bw = full / len(slots)
    step, rad = 92, 40
    base = y + 1010
    order = {'Texan': 0, 'other': 1, 'AI safety donor': 2}
    for i, m in enumerate(slots):
        x = mx + bw * (i + .5)
        for j, r in enumerate(sorted((r for r in people if r['first_gift'][:7] == m), key=lambda r: order[r['kind']])):
            cy = base - 58 - step * j
            box = (x - rad, cy - rad, x + rad, cy + rad)
            if r['kind'] == 'other':
                D.ellipse(box, outline=INK, width=8)
            else:
                D.ellipse(box, fill=ACC if r['kind'] == 'AI safety donor' else '#b9b4a5')
        mid(x, base + 14, names[int(m[5:]) - 1], sans(42, 500), SEC)
        if m in ('2024-09', '2025-01', '2026-01'):
            mid(x, base + 66, m[:4], sans(46, 700), INK)
    D.line((mx, base, W - mx, base), fill=INK, width=4)
    gap = mx + bw
    D.rectangle((gap - 14, base - 12, gap + 14, base + 12), fill=PAPER)
    for z in (-14, 14):
        D.line((gap + z - 10, base + 26, gap + z + 10, base - 26), fill=INK, width=5)
    ly = y + 150
    for i, (k, t) in enumerate((('Texan', '19 Texans'), ('other', '1 trader in New York'), ('AI safety donor', '11 AI safety donors'))):
        cy = ly + 34 + 84 * i
        box = (mx, cy - 28, mx + 56, cy + 28)
        if k == 'other':
            D.ellipse(box, outline=INK, width=7)
        else:
            D.ellipse(box, fill=ACC if k == 'AI safety donor' else '#b9b4a5')
        D.text((mx + 80, cy - 34), t, font=sans(56, 600), fill=ACCT if k == 'AI safety donor' else INK)

    # what Moran signed, as marks over the months
    def at(d):
        import calendar
        q, m, z = int(d[:4]), int(d[5:7]), int(d[8:])
        return mx + bw * (slots.index(d[:7]) + (z - 1) / calendar.monthrange(q, m)[1])
    chips = [at(r['moran_signed']) for r in bills[:5]]
    by = y + 330
    for x in chips:
        D.line((x, by, x, by + 70), fill=INK, width=9)
    D.line((chips[0], by + 70, chips[-1], by + 70), fill=INK, width=4)
    D.text((chips[0] - 6, by - 160), "Moran signs five", font=sans(50, 600), fill=INK)
    D.text((chips[0] - 6, by - 92), "chip control bills", font=sans(50, 600), fill=INK)
    x = at(bills[6]['moran_signed'])
    D.line((x, y + 150, x, base), fill=ACCT, width=7)
    for i, t in enumerate(('July 23, 2026:', 'AI Kill Switch Act')):
        D.text((x - 26 - D.textlength(t, font=sans(50, 700)), y + 560 + 66 * i), t, font=sans(50, 700), fill=ACCT)
    y = base + 150

    # panel 2: the three kinds, counted
    title(y, '2  Who they are, and how they came')
    third = (full - 120) / 3
    for i, (n, t) in enumerate((('19', 'live in Texas: $78,718. All of them came through a joint fund.'), ('11', 'are AI safety donors: $50,500, all from Aug. 20 to Sept. 24, 2026. Six work at Anthropic. None lives in Texas.'), ('8', "gave straight to the PAC, seven of the 11 and the trader. Not one lives in Texas."))):
        x = mx + i * (third + 60)
        D.text((x, y + 132), n, font=serif(210), fill=INK if n == '19' else ACCT)
        para(x, y + 356, t, sans(54, 500), third, INK, 70)
    y += 356 + 3 * 70 + 50

    # panel 3: the two passages
    title(y, "3  The bill, and Brad Carson on Republicans and AI safety donors in 2028")
    y += 132
    for name, w in (('bill.png', 2300), ('carson.png', full - 50)):
        with Image.open(O / 'build' / 'crops' / name) as f:
            c = f.convert('RGB')
        c = c.resize((round(w), round(w * c.size[1] / c.size[0])), Image.LANCZOS)
        D.rectangle((mx, y, W - mx, y + c.size[1] + 40), fill='#ffffff', outline=HAIR, width=4)
        im.paste(c, (mx + 25, y + 20))
        if name == 'bill.png':
            para(mx + 2300 + 110, y + 50, 'H.R. 9917: Washington could order a big AI company to shut its model down after an incident.', sans(54, 600), full - 2300 - 170, INK, 72)
        y += c.size[1] + 40 + 28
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
