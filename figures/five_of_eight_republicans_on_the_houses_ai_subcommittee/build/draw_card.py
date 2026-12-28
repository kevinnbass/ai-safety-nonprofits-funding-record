"""Draws CARD.png out of the tables, the photographed passage and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5400
mx = 110
KICK = 'GIFTS OF PEOPLE WHO LIST ANTHROPIC AS THEIR EMPLOYER, AUGUST 31 TO SEPTEMBER 30, 2026'
HEAD = ("The House's AI subcommittee: Anthropic staff", 'gave to 5 of 8 Republicans.')
FOOT = ("It's legal, and it's their own money. By the members' reports $141,500 of it went to their campaigns and PACs; for the rest we found no entry there. The full name is Courts, Intellectual Property, Artificial Intelligence, and the Internet, a subcommittee of the House Judiciary Committee. On its Democratic side three of seven have two or more such givers over the two years, Ted Lieu, Zoe Lofgren and Deborah Ross, against 63 of the 209 other House Democrats. "
        "Money given to a fund of many members counts where it landed. No paper that we found says who picked the five, or why they gave.")
SOURCES = "Sources: reports of the campaigns, PACs and joint funds at the Federal Election Commission, January 2025 to November 23, 2026, $500 or more from each giver; the Clerk's list of members, Dec. 3, 2026; Legis1, Dec. 18, 2026."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    v = lambda t: float(t.replace('$', '').replace(',', ''))
    G, H = table('the_month.tsv'), table('house_members.tsv')
    five = ('Russell Fry', 'Scott Fitzgerald', 'Ben Cline', 'Laurel Lee', 'Lance Gooden')
    if [(len({r['person'] for r in G if r['member'] == m}), round(sum(v(r['dollars']) for r in G if r['member'] == m), 2)) for m in five] != [(5, 35000), (5, 35280.99), (5, 37500), (2, 35000), (2, 17000)]:
        raise ValueError('the five')
    if len({r['person'] for r in G if r['member'] in five}) != 8 or len({r['person'] for r in G if r['member'] == 'Deborah Ross'}) != 7 or {r['member'] for r in G} != {*five, 'Deborah Ross'}:
        raise ValueError('the eight, or Ross')
    n = lambda p, on, col: sum(r['party'] == p and r['on_the_subcommittee'] == on and int(r[col]) > 1 for r in H)
    if [n('R', 'yes', 'people_at_anthropic'), n('R', 'no', 'people_at_anthropic'), n('D', 'yes', 'people_at_anthropic'), n('D', 'no', 'people_at_anthropic')] != [5, 34, 3, 63]:
        raise ValueError('the comparison')
    return five, G, v


def draw():
    from PIL import Image, ImageDraw, ImageFont
    five, gifts, v = numbers()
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

    # panel 1: the eight Republicans, a dot with a letter for each giver
    title(y, '1  All eight Republicans on it. One dot is one giver, the same letter is the same person')
    left, right = mx + 650, W - mx - 560
    day = lambda d: (int(d[5:7]) - 8) * 31 + int(d[8:]) - 31        # Aug. 31 is 0, Sept. 30 is 30
    X = lambda k: left + 60 + (right - left - 120) * k / 30
    top = y + 190
    for k, t in ((0, 'Aug. 31'), (7, 'Sept. 7'), (14, 'Sept. 14'), (21, 'Sept. 21'), (30, 'Sept. 30')):
        mid(X(k), top - 62, t, sans(44, 500), SEC)
    where = {'Russell Fry': 'S.C.', 'Scott Fitzgerald': 'Wis.', 'Ben Cline': 'Va.', 'Laurel Lee': 'Fla.', 'Lance Gooden': 'Texas', 'Darrell Issa': 'Calif., chair', 'Thomas Massie': 'Ky.', 'Michael Baumgartner': 'Wash.'}
    rows = [(m, 176) for m in five] + [(m, 84) for m in ('Darrell Issa', 'Thomas Massie', 'Michael Baumgartner')]
    yy = top + 6
    for m, h in rows:
        on = m in five
        D.line((mx, yy, W - mx, yy), fill=HAIR, width=4)
        c = yy + h / 2
        D.text((mx, c - 36), m, font=sans(56 if on else 50, 700 if on else 500), fill=INK if on else MUT)
        D.text((mx + D.textlength(m, font=sans(56 if on else 50, 700 if on else 500)) + 22, c - 28), where[m], font=sans(42, 500), fill=MUT)
        G = [r for r in gifts if r['member'] == m]
        used = {}
        for r in G:
            k = day(r['day'])
            used.setdefault(k, []).append(r)
        for k, rs in used.items():
            for j, r in enumerate(rs):
                cx, cy, q = X(k), c + (j - (len(rs) - 1) / 2) * 78, 34
                D.ellipse((cx - q, cy - q, cx + q, cy + q), fill=ACC)
                mid(cx, cy - 25, r['person'], sans(41, 700), '#ffffff')
        if on:
            t = f"{len({r['person'] for r in G})} people, ${sum(v(r['dollars']) for r in G):,.0f}"
            D.text((W - mx - D.textlength(t, font=sans(50, 700)), c - 32), t, font=sans(50, 700), fill=ACCT)
        else:
            t = 'nothing in this month'
            D.text((W - mx - D.textlength(t, font=sans(46, 500)), c - 29), t, font=sans(46, 500), fill=MUT)
        yy += h
    D.line((mx, yy, W - mx, yy), fill=HAIR, width=4)
    y = para(mx, yy + 26, 'Eight people, $159,781. D gave to all five, and to the Democrat Deborah Ross, who sits there, too: seven people at Anthropic gave Ross\'s PAC $5,000 each on Sept. 28 and 29. In the 20 months before, one person had given to one of the five.', sans(54, 500), full, INK, 72) + 40

    # panel 2: the comparison
    title(y, '2  Republicans with two or more givers from Anthropic, January 2025 to November 2026')
    yy = y + 150
    D.text((mx, yy), '5 of 8', font=serif(200), fill=ACCT)
    D.text((mx, yy + 226), 'on this subcommittee', font=sans(54, 600), fill=INK)
    for i in range(8):
        cx, cy = mx + 40 + 92 * i, yy + 356
        D.ellipse((cx - 36, cy - 36, cx + 36, cy + 36), fill=ACC if i < 5 else '#c9c4b6')
    x0 = mx + 1040
    D.text((x0, yy), '34 of 213', font=serif(200), fill=INK)
    D.text((x0, yy + 226), 'other Republicans in the House', font=sans(54, 600), fill=INK)
    st = (W - mx - x0) / 54
    for i in range(213):
        cx, cy = x0 + st * (i // 4 + .5), yy + 326 + 40 * (i % 4)
        D.ellipse((cx - 15, cy - 15, cx + 15, cy + 15), fill=ACC if i < 34 else '#c9c4b6')
    y = yy + 326 + 160 + 30

    # panel 3: the hearing
    title(y, '3  Dec. 10, 2026: the subcommittee holds a hearing on AI policy')
    with Image.open(O / 'build' / 'crops' / 'johnson.png') as f:
        c = f.convert('RGB')
    c = c.resize((full - 50, round((full - 50) * c.size[1] / c.size[0])), Image.LANCZOS)
    y += 132
    D.rectangle((mx, y, W - mx, y + c.size[1] + 40), fill='#ffffff', outline=HAIR, width=4)
    im.paste(c, (mx + 25, y + 20))
    y += c.size[1] + 40 + 42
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
