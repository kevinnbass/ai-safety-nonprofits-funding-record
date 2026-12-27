"""Draws CARD.png out of tables/the_days.tsv, tables/quarter_ends.tsv and tables/the_53.tsv, with the fonts in build/fonts.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from collections import Counter
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#cfc9ba'
W, H = 3600, 3800
mx, split, rx = 110, 2400, 2510
ORDER = [('Josh Hawley', 'HAWLEY', 'Missouri'), ('Ron Johnson', 'JOHNSON', 'Wisconsin'), ('Bill Hagerty', 'HAGERTY', 'Tennessee'), ('Marsha Blackburn', 'BLACKBURN', 'Tennessee'), ('Kevin Cramer', 'CRAMER', 'North Dakota'), ('Rick Scott', 'RICK SCOTT', 'Florida')]
DAYS = [('2025-06-24', 'Tue', 'June 24'), ('2025-06-25', 'Wed', '25'), ('2025-06-26', 'Thu', '26'), ('2025-06-27', 'Fri', '27'), ('2025-06-28', 'Sat', '28'), ('2025-06-29', 'Sun', '29'), ('2025-06-30', 'Mon', '30'), ('2025-07-01', 'Tue', 'July 1')]
ENDS = [('2025-03-31', 'March 2025'), ('2025-06-30', 'June 2025'), ('2025-09-30', 'Sept. 2025'), ('2025-12-31', 'Dec. 2025'), ('2026-03-31', 'March 2026'), ('2026-06-30', 'June 2026'), ('2026-09-30', 'Sept. 2026')]
STANDS = [('against', 'Against the ban'), ('on the fence', 'On the fence'), ('for', 'For the ban'), ('no word found', 'All the others')]
SUB = 'Ten of the 14 have worked at an AI safety group or an AI lab, or paid a PAC of the field.'
HEARD = "June 24: Hawley vows on Steve Bannon's podcast to get the ban out of the bill. June 25: Blackburn writes to the majority leader against it."
FOOT = "*AI safety world: people who printed an AI safety employer or Anthropic on a gift, or paid a PAC of the field, in 2021 to 2026. A gift here is one giver at one fund, $1,000 or more in the seven days. Stands: by the press up to June 27, 2025, as far as we found; on June 26 Rick Scott had only \"reservations\". For Hagerty we found no word. PACs aren't counted: that of Americans for Responsible Innovation gave Curtis $5,000 on June 26. In other weeks of 2025 this world paid other Republicans, too: Cruz, who led the fight for the ban, had got more than $65,000 by June 6. The vote and the end of the quarter fell in one week. No paper says who asked for these gifts."
SOURCES = 'Sources: FEC reports 1901606, 1902677, 1909080, 1907972, 1918855, 1919644, and the FEC\'s file of gifts of $500 and more; NOTUS, May 23, 2025; IAPP, June 4; ML Strategies, June 5; Punchbowl News, June 10 and 26; Privacy Daily, June 12 and 27; Broadband Breakfast, June 23; PYMNTS, June 25; Texas Tribune, June 27; PBS, July 1.'


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    """the sums by senator and day, the seven quarter ends, the 53 senators"""
    money = Counter()
    for r in table('the_days.tsv'):
        money[r['senator'], r['day']] += float(r['dollars'])
    ends = {r['last_day']: (int(r['of_them_on_our_list']), int(r['places'])) for r in table('quarter_ends.tsv')}
    people = table('the_53.tsv')
    if {s for s, d in money} != {o[0] for o in ORDER} or not {d for s, d in money} <= {d[0] for d in DAYS[:6]}:
        raise ValueError('a senator or a day that the card has no place for')
    if set(ends) != {e[0] for e in ENDS} or len(people) != 53 or {r['on_the_ban_by_june_27_2025'] for r in people} != {s[0] for s in STANDS}:
        raise ValueError('a quarter or a stand that the card has no place for')
    return money, ends, people


def draw():
    from PIL import Image, ImageDraw, ImageFont
    money, ends, people = numbers()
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
    right = lambda x, y, t, f, fill: D.text((x - D.textlength(t, font=f), y), t, font=f, fill=fill)
    D.text((mx, 85), 'THE WEEK BEFORE THE SENATE STRUCK THE BAN ON STATE AI LAWS', font=sans(58, 600), fill=MUT)
    D.line((mx, 180, W - mx, 180), fill=HAIR, width=4)
    D.text((mx, 207), '14 people. Six Republican senators.', font=serif(176), fill=INK)
    D.text((mx, 395), f'${sum(money.values()):,.0f} in six days.', font=serif(176), fill=ACCT)
    D.text((mx, 634), SUB, font=sans(62, 400), fill=SEC)
    # ---- panel 1, the calendar
    top1 = 770
    D.line((mx, top1, W - mx, top1), fill=INK, width=5)
    D.text((mx, top1 + 28), '1  Who got it, by day', font=sans(66, 700), fill=INK)
    gx, y0, rh = 500, 1075, 331
    cw = (split - gx) / 8
    for i, (d, w, n) in enumerate(DAYS):
        x = gx + i * cw
        mid(x, cw, 920, w, sans(46, 400), MUT)
        mid(x, cw, 975, n, sans(56, 700), INK)
    yb, x7, top = y0 + rh * len(ORDER), gx + 7 * cw, max(money.values())
    for r, (s, short, state) in enumerate(ORDER):
        y = y0 + r * rh
        D.line((mx, y, split, y), fill=HAIR, width=3)
        D.text((mx, y + 58), short, font=sans(62, 700), fill=INK)
        D.text((mx, y + 138), state, font=sans(50, 400), fill=SEC)
        D.text((mx, y + 200), f'${sum(v for k, v in money.items() if k[0] == s):,.0f}', font=sans(50, 600), fill=SEC)
        for i, (d, w, n) in enumerate(DAYS):
            v = money.get((s, d))
            if not v:
                continue
            x, h = gx + i * cw, v / top * (rh - 22)
            D.rectangle((x + 4, y + rh - h, x + cw - 4, y + rh), fill=ACC)
            if h > 90:
                mid(x, cw, y + rh - h / 2 - 33, f'${v:,.0f}', sans(52, 700), '#ffffff')
            else:
                mid(x, cw, y + rh - h - 64, f'${v:,.0f}', sans(52, 700), ACCT)
    D.rectangle((x7 + 4, y0, split, yb), fill='#4a4843')
    mid(x7, cw, y0 + 640, '99-1', serif(96), '#ffffff')
    for k, line in enumerate(['The', 'Senate', 'strikes', 'the ban']):
        mid(x7, cw, y0 + 810 + k * 64, line, sans(54, 600), '#ffffff')
    D.line((mx, yb, split, yb), fill=HAIR, width=4)
    end1 = para(mx, yb + 34, HEARD, sans(56, 600), split - mx, INK, 70)
    # ---- panel 2, the same six funds at seven quarter ends
    rw = W - mx - rx
    D.text((rx, top1 + 28), '2  Just the end of the', font=sans(66, 700), fill=INK)
    D.text((rx + 71, top1 + 104), 'quarter? No.', font=sans(66, 700), fill=INK)
    y = para(rx, top1 + 200, 'Gifts to these six funds, last seven days of the quarter', sans(50, 400), rw, SEC, 60) + 14
    D.rectangle((rx, y + 10, rx + 38, y + 48), fill=ACC)
    D.text((rx + 54, y), 'AI safety world*', font=sans(48, 700), fill=ACCT)
    D.rectangle((rx + 520, y + 10, rx + 558, y + 48), fill=GREY)
    D.text((rx + 574, y), 'everybody else', font=sans(48, 400), fill=SEC)
    y += 84
    bx, most = rx + 305, max(n for k, n in ends.values())
    bw = rw - 305 - 312
    for day, name in ENDS:
        k, n = ends[day]
        hot = k > 0
        D.text((rx, y + 12), name, font=sans(50, 700 if hot else 400), fill=INK if hot else SEC)
        D.rectangle((bx, y + 6, bx + bw * n / most, y + 74), fill=GREY)
        if k:
            D.rectangle((bx, y + 6, bx + bw * k / most, y + 74), fill=ACC)
        right(W - mx, y + 1, f'{k} of {n}', serif(72), ACCT if hot else INK)
        y += 90
    # ---- panel 3, the 53 Republican senators
    y += 26
    D.line((rx, y, W - mx, y), fill=INK, width=5)
    D.text((rx, y + 28), "3  The ban's opponents got it", font=sans(66, 700), fill=INK)
    y = para(rx, y + 122, 'The 53 Republican senators by what they had said of the ban. Red: AI safety world* money, June 24 to 30', sans(50, 400), rw, SEC, 60) + 18
    R, step, n1 = 18, 49.6, 20
    for key, name in STANDS:
        g = [r for r in people if r['on_the_ban_by_june_27_2025'] == key]
        k = sum(int(r['of_them_on_our_list']) > 0 for r in g)
        D.line((rx, y, W - mx, y), fill=HAIR, width=3)
        D.text((rx, y + 14), name, font=sans(54, 700), fill=INK)
        right(W - mx, y + 12, f'{k} of {len(g)}', serif(78), ACCT if k else INK)
        yy = y + 116
        for i, r in enumerate(g):
            a, b = rx + 19 + (i % n1) * step, yy + (i // n1) * step
            if int(r['of_them_on_our_list']):
                D.ellipse((a - R, b - R, a + R, b + R), fill=ACC)
            else:
                D.ellipse((a - R, b - R, a + R, b + R), outline='#8d897e', width=5)
        last = lambda r: r['senator'].split(' ')[-1]
        got, not_ = [last(r) for r in g if int(r['of_them_on_our_list'])], [last(r) for r in g if not int(r['of_them_on_our_list'])]
        tx = rx + 19 + ((len(g) - 1) % n1 + 1) * step + 6
        y = yy + ((len(g) - 1) // n1) * step + 46
        if key == 'no word found':
            D.text((tx, y - 46 - 30), 'red: ' + ', '.join(got), font=sans(46, 400), fill=SEC)
        elif key == 'against':
            D.text((tx, yy - 30), 'all but ' + ' and '.join(sorted(not_)), font=sans(46, 400), fill=SEC)
        else:
            y = para(rx, y - 12, ', '.join(sorted(not_)), sans(45, 400), rw, SEC, 54) + 12
    D.line((rx, y + 6, W - mx, y + 6), fill=HAIR, width=3)
    six = {o[0] for o in ORDER}
    o = [r for r in people if r['senator'] not in six and int(r['places_june_24_to_30'])]
    D.text((rx, y + 24), f'Gifts to {len(o)} other', font=sans(50, 700), fill=INK)
    D.text((rx, y + 84), 'Republican senators', font=sans(50, 700), fill=INK)
    right(W - mx, y + 34, f"{sum(int(r['of_them_on_our_list']) for r in o)} of {sum(int(r['places_june_24_to_30']) for r in o):,}", serif(92), INK)
    end3 = y + 160
    # ---- the foot
    y = max(end1, end3) + 26
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 28, FOOT, sans(46, 400), W - 2 * mx, MUT, 60) + 8
    y = para(mx, y, SOURCES, sans(46, 600), W - 2 * mx, SEC, 60)
    if y >= H - 30:
        raise ValueError(f'the card is too long: {y}')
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
