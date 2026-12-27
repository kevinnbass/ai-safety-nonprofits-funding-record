"""Draws CARD.png out of tables/the_days.tsv and tables/the_places.tsv, with the fonts in build/fonts.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from collections import Counter
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20'
W = H = 3000
mx = 135
ORDER = [('Josh Hawley', 'HAWLEY', 'Missouri'), ('Ron Johnson', 'JOHNSON', 'Wisconsin'), ('Bill Hagerty', 'HAGERTY', 'Tennessee'), ('Marsha Blackburn', 'BLACKBURN', 'Tennessee'), ('Kevin Cramer', 'CRAMER', 'North Dakota'), ('Rick Scott', 'RICK SCOTT', 'Florida')]
DAYS = [('2025-06-24', 'Tue', 'June 24'), ('2025-06-25', 'Wed', '25'), ('2025-06-26', 'Thu', '26'), ('2025-06-27', 'Fri', '27'), ('2025-06-28', 'Sat', '28'), ('2025-06-29', 'Sun', '29'), ('2025-06-30', 'Mon', '30'), ('2025-07-01', 'Tue', 'July 1')]
HEARD = "June 24: Hawley vows on Steve Bannon's podcast to get the ban out of the bill. June 25: Blackburn writes to the majority leader against it."
FOOT = "*Nine of the 14: they printed an AI safety employer or Anthropic, or paid a PAC of the field in 2021 to 2026. A giver counts once a committee and week. Five of the six were in print against the ban before the money: Hawley and Blackburn since May, Johnson and Scott on June 10 (by June 26 the same paper gave Scott only \"reservations\"), Cramer on June 26. We found no word from Hagerty. June 30 closes the quarter, when campaigns ask for money. No paper says who asked for these gifts."
SOURCES = 'Sources: FEC reports 1901606, 1902677, 1909080, 1907972, 1918855, 1919644; NOTUS, May 23, 2025; IAPP, June 4; Punchbowl News, June 10 and 26; Texas Tribune, June 27; PBS, July 1.'


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    """the sums by senator and day, and the two shares: (places on our list, all places)"""
    money = Counter()
    for r in table('the_days.tsv'):
        money[r['senator'], r['day']] += float(r['dollars'])
    places = Counter()
    for r in table('the_places.tsv'):
        for c in ('places', 'of_them_on_our_list'):
            places[r['period'], c] += int(r[c])
    if {s for s, d in money} != {o[0] for o in ORDER} or not {d for s, d in money} <= {d[0] for d in DAYS[:6]}:
        raise ValueError('a senator or a day that the card has no place for')
    return money, [(places[p, 'of_them_on_our_list'], places[p, 'places']) for p in ('the six days', 'week')]


def draw():
    from PIL import Image, ImageDraw, ImageFont
    money, shares = numbers()
    im = Image.new('RGB', (W, H), PAPER)
    D = ImageDraw.Draw(im)

    def font(name, size, weight):
        f = ImageFont.truetype(str(O / 'build' / 'fonts' / name), size)
        v = []
        for q in f.get_variation_axes():
            n = q['name'].decode() if isinstance(q['name'], bytes) else q['name']
            v.append(weight if 'eight' in n else min(max(size, q['minimum']), q['maximum']))
        f.set_variation_by_axes(v)
        return f

    serif = lambda s: font('newsreader.woff2', s, 640)
    sans = lambda s, w: font('inter.woff2', s, w)

    def para(x, y, t, f, width, fill, lh):
        out, cur = [], ''
        for z in t.split():
            k = (cur + ' ' + z).strip()
            if D.textlength(k, font=f) > width:
                out.append(cur)
                cur = z
            else:
                cur = k
        for line in out + [cur]:
            D.text((x, y), line, font=f, fill=fill)
            y += lh
        return y

    mid = lambda x, w, y, t, f, fill: D.text((x + (w - D.textlength(t, font=f)) / 2, y), t, font=f, fill=fill)
    D.text((mx, 95), 'THE WEEK BEFORE THE SENATE STRUCK THE BAN ON STATE AI LAWS', font=sans(50, 600), fill=MUT)
    D.line((mx, 180, W - mx, 180), fill=HAIR, width=4)
    D.text((mx, 205), '14 people. Six Republican senators.', font=serif(120), fill=INK)
    D.text((mx, 337), f'${sum(money.values()):,.0f} in six days.', font=serif(120), fill=ACCT)
    para(mx, 500, 'Nine of the 14 worked at an AI safety group or an AI lab, or had paid a PAC of the field. Gifts by day, June 24 to 29, 2025', sans(48, 400), W - 2 * mx, SEC, 60)
    gx, y0, rh = 690, 790, 210
    cw = (W - mx - gx) / 8
    for i, (d, w, n) in enumerate(DAYS):
        x = gx + i * cw
        mid(x, cw, 650, w, sans(40, 400), MUT)
        mid(x, cw, 700, n, sans(52, 700), INK)
    yb, x7, top = y0 + rh * len(ORDER), gx + 7 * cw, max(money.values())
    for r, (s, short, state) in enumerate(ORDER):
        y = y0 + r * rh
        D.line((mx, y, W - mx, y), fill=HAIR, width=3)
        D.text((mx, y + 34), short, font=sans(58, 700), fill=INK)
        D.text((mx, y + 106), f'{state}, ${sum(v for k, v in money.items() if k[0] == s):,.0f}', font=sans(42, 400), fill=SEC)
        for i, (d, w, n) in enumerate(DAYS):
            v = money.get((s, d))
            if not v:
                continue
            x, h = gx + i * cw, v / top * (rh - 22)
            D.rectangle((x + 8, y + rh - h, x + cw - 8, y + rh), fill=ACC)
            if h > 90:
                mid(x, cw, y + rh - h / 2 - 34, f'${v:,.0f}', sans(54, 700), '#ffffff')
            else:
                mid(x, cw, y + rh - h - 66, f'${v:,.0f}', sans(54, 700), ACCT)
    D.rectangle((x7 + 8, y0, W - mx, yb), fill='#4a4843')
    mid(x7, cw, y0 + 330, '99-1', serif(98), '#ffffff')
    for k, line in enumerate(['The Senate', 'strikes', 'the ban']):
        mid(x7, cw, y0 + 490 + k * 58, line, sans(46, 600), '#ffffff')
    D.line((mx, yb, W - mx, yb), fill=HAIR, width=4)
    y = para(mx, yb + 30, HEARD, sans(48, 600), W - 2 * mx, INK, 62) + 26
    D.line((mx, y, W - mx, y), fill=HAIR, width=3)
    y += 24
    D.text((mx, y), 'How unusual: givers of $1,000 or more to these six committees who are on our list*', font=sans(48, 600), fill=INK)
    y += 86
    bx, bw = 1050, 1180
    for name, (k, n), c in zip(('These six days', 'All other weeks of 2025'), shares, (ACC, '#8d897e')):
        D.text((mx, y + 20), name, font=sans(54, 700), fill=INK)
        D.rectangle((bx, y + 8, bx + bw, y + 100), fill='#e6e1d4')
        D.rectangle((bx, y + 8, bx + max(8, bw * k / n), y + 100), fill=c)
        D.text((bx + bw + 45, y - 4), f'{k} of {n:,}', font=serif(88), fill=ACCT if c == ACC else INK)
        y += 126
    y = para(mx, y + 14, FOOT, sans(41, 400), W - 2 * mx, MUT, 54) + 8
    y = para(mx, y, SOURCES, sans(41, 600), W - 2 * mx, SEC, 54)
    if y >= 2960:
        raise ValueError('the card is too long')
    return im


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
