"""Draws CARD.png out of the tables, the fonts and the cut in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#cfc9ba'
W, H = 3600, 5200
mx = 110
KICK = "DUSTIN MOSKOVITZ, MOVEON AND ELON MUSK"
HEAD = ('Moskovitz gave $4.35 million to a', 'group behind the anti-Musk protests.')
SUB = "Four personal checks to MoveOn's PAC, 2016 to 2020. In February 2025 a fund that lives on Moskovitz's donor group gave $1 million to a second group's PAC."
CHECKS = (('August 26, 2016', '$1,250,000'), ('May 10, 2018', '$2,500,000'), ('Oct. 22, 2018', '$500,000'), ('July 27, 2020', '$100,000'))
MOST = "Nobody gave that PAC more from 2016 to 2024. Number two gave $1,500,000."
LINE = ('SA17', 'C00341396', 'Moskovitz', 'Dustin', '20180510', '2500000.00', 'Contribution - IE Only Account', 'Asana', 'Co-Founder')
LINECAP = "The second check as filed: line of FEC report 1265520, the address left out"
BOX = (("Moskovitz's donor group", 'Open Philanthropy, today Coefficient Giving'), ('Accountable Justice Action Fund', 'a nonprofit, not a PAC'), ("The party's PAC", 'Working Families Party PAC'))
THREE = (('MoveOn', '$4,350,000 from Moskovitz,', '2016 to 2020'), ('Working Families Party', '$4,605,000 from the fund,', '2022 to 2026'), ('Indivisible', 'not counted here', ''))
WROTE = ('Moskovitz on Tesla, April 2024:', '"This is Enron now, folks."', '"It may keep going, but people are going to jail at the end."')
FOOT = ("The checks are from years before the protests. No paper joins any of this money to them. The party PAC's reports have no line for the protests, and most of that spring's spending was for elections. On its tax return the fund wrote \"CRIMINAL JUSTICE REFORM\" behind its gifts. No paper shows that Moskovitz or the donor group knew of the fund's gift. "
        "86 cents: what the donor group's action fund gave from 2019 to 2024 against what the fund booked from September 2018 to August 2025; others gave to it, too. Moskovitz: \"Our Anthropic shares are entirely in our foundation - no personal benefit.\"")
SOURCES = "Sources: 46 reports of MoveOn's PAC and 61 of the party's PAC to the Federal Election Commission; tax returns of the fund and of the donor group's action fund; Associated Press, February 18, 2025; Fortune, April 29, 2024."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def money(t):
    return float(t.strip('$').replace(',', ''))


def numbers():
    four, most, both, reports, fund = (table(n + '.tsv') for n in ('the_four_checks', 'moveons_biggest_givers', 'the_fund_and_soros', 'the_partys_61_reports', 'the_fund_and_the_donor'))
    feb = next(money(r['came_in']) for r in reports if r['from'] == '2025-02-01')
    share = next(money(r['dollars']) for r in both if r['day'] == '2025-02-27') / feb
    if len(reports) != 61 or f'{share:.0%}' != '85%' or f'{feb:,.0f}' != '1,173,298' or f"{money(fund[1]['dollars']) / money(fund[0]['dollars']):.0%}" != '86%':
        raise ValueError('the numbers of the card')
    if [money(r['dollars']) for r in four] != [money(c) for _, c in CHECKS] or sum(money(r['dollars']) for r in four) != 4350000 or money(most[0]['dollars']) != 4350000 or money(most[1]['dollars']) != 1500000:
        raise ValueError('the checks')
    if sum(money(r['dollars']) for r in both if r['giver'].startswith('Accountable')) != 4605000:
        raise ValueError('the gifts of the fund')
    return [money(r['dollars']) for r in four], share


def draw():
    from PIL import Image, ImageDraw, ImageFont
    four, share = numbers()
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

    serif = lambda z, w=640: font('newsreader.woff2', z, w)
    sans = lambda z, w: font('inter.woff2', z, w)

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

    def title(y, t):
        D.line((mx, y, W - mx, y), fill=INK, width=5)
        D.text((mx, y + 26), t, font=sans(62, 700), fill=INK)

    D.text((mx, 80), KICK, font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    z = 236
    while max(D.textlength(t, font=serif(z)) for t in HEAD) > W - 2 * mx:
        z -= 2
    D.text((mx, 200), HEAD[0], font=serif(z), fill=INK)
    D.text((mx, 200 + round(z * 1.08)), HEAD[1], font=serif(z), fill=ACCT)
    y = para(mx, 200 + round(z * 2.28), SUB, sans(54, 400), W - 2 * mx, SEC, 72)
    full = W - 2 * mx
    # 1 the four checks
    top = y + 34
    title(top, "1  Moskovitz to MoveOn's PAC: $4,350,000")
    y = top + 136
    x, gap = mx, 10
    for i, ((day, sum_), v) in enumerate(zip(CHECKS, four)):
        w = round((full - 3 * gap) * v / sum(four))
        D.rectangle((x, y, x + w, y + 250), fill=(ACC, ACCT, ACC, INK)[i])
        if i < 3:
            D.text((x + 28, y + 40), sum_, font=sans((76, 96, 60)[i], 700), fill='#ffffff')
            D.text((x + 28, y + 160), day, font=sans((50, 50, 44)[i], 500), fill='#f8e9e1')
        else:
            z = f'{day}: {sum_}'
            D.text((x + w - D.textlength(z, font=sans(46, 600)), y + 268), z, font=sans(46, 600), fill=INK)
        x += w + gap
    y += 262
    D.text((mx, y + 4), MOST, font=sans(56, 700), fill=INK)
    y += 98
    D.rectangle((mx, y, W - mx, y + 112), fill='#ffffff', outline=GREY, width=4)
    x = mx + 30
    for i, z in enumerate(LINE):
        f = sans(48, 600 if i in (2, 3, 4, 5) else 400)
        w = D.textlength(z, font=f)
        if i in (2, 3, 5):
            D.rectangle((x - 8, y + 18, x + w + 8, y + 94), fill='#f4dcd3')
            D.line((x - 8, y + 94, x + w + 8, y + 94), fill=ACC, width=6)
        D.text((x, y + 26), z, font=f, fill=INK)
        x += w + 52
        if i < len(LINE) - 1:
            D.line((x - 26, y + 24, x - 26, y + 88), fill=HAIR, width=4)
    if x > W - mx:
        raise ValueError(f'the line of the report is too long: {x}')
    D.text((mx, y + 124), LINECAP, font=sans(42, 500), fill=MUT)
    y += 180
    # 2 the flow and the month
    top = y + 44
    title(top, "2  And $1 million to the Working Families Party's PAC, in the month of the protests")
    y = top + 136
    gap = 430
    bw = (full - 2 * gap) // 3
    for i, (a, b) in enumerate(BOX):
        x = mx + i * (bw + gap)
        D.rectangle((x, y, x + bw, y + 250), fill=(INK, ACC, ACCT)[i])
        q = para(x + 30, y + 28, a, sans(54, 700), bw - 50, '#ffffff', 64)
        para(x + 30, q + 6, b, sans(42, 500), bw - 50, '#f1e4dc', 52)
        if i < 2:
            ax, bx, ay = x + bw + 24, x + bw + gap - 24, y + 120
            D.line((ax, ay, bx - 20, ay), fill=INK, width=9)
            D.polygon(((bx, ay), (bx - 44, ay - 28), (bx - 44, ay + 28)), fill=INK)
            for j, (t, f, c) in enumerate(((('$51.2 million', '$1,000,000')[i], sans(56, 700), ACCT), (('86 cents of', 'February 27, 2025')[i], sans(42, 500), SEC), (('every dollar', '')[i], sans(42, 500), SEC))):
                D.text((x + bw + gap / 2 - D.textlength(t, font=f) / 2, (ay - 92, ay + 34, ay + 84)[j]), t, font=f, fill=c)
    y += 284
    D.text((mx, y), 'All the money that came into the PAC in February 2025: $1,173,298', font=sans(50, 600), fill=INK)
    y += 72
    cut = mx + round(full * share)
    D.rectangle((mx, y, cut, y + 116), fill=ACC)
    D.rectangle((cut + 8, y, W - mx, y + 116), fill=GREY)
    D.text((mx + 34, y + 23), '85 cents of every dollar: the fund', font=sans(60, 700), fill='#ffffff')
    D.text((cut + 34, y + 31), 'all others', font=sans(48, 600), fill=INK)
    y += 116
    # 3 the three groups
    top = y + 50
    title(top, "3  Both stand in the Associated Press's list of three groups")
    y = y0 = top + 140
    lw = 1500
    for a, b, c in THREE:
        on = a != 'Indivisible'
        D.rectangle((mx, y + 8, mx + 16, y + (186 if on else 122)), fill=ACC if on else GREY)
        D.text((mx + 48, y), a, font=sans(58, 700), fill=INK if on else SEC)
        D.text((mx + 48, y + 72), b, font=sans(54, 700) if on else sans(48, 500), fill=ACCT if on else SEC)
        if c:
            D.text((mx + 48, y + 136), c, font=sans(48, 500), fill=SEC)
        y += 226 if on else 160
    D.text((mx, y + 6), WROTE[0], font=sans(50, 500), fill=SEC)
    D.text((mx, y + 72), WROTE[1], font=serif(104), fill=ACCT)
    y = para(mx, y + 190, WROTE[2], sans(54, 600), lw - 60, ACCT, 68) + 10
    yr = y0
    cw = full - lw - 20
    for n in ('associated_press', 'associated_press_moveon'):
        with Image.open(O / 'build' / 'crops' / (n + '.png')) as f:
            c = f.convert('RGB')
        k = (cw - 60) / 1222
        c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)
        cx = W - mx - cw
        D.rectangle((cx, yr, cx + cw, yr + c.height + 40), fill='#ffffff', outline=GREY, width=4)
        im.paste(c, (cx + 24, yr + 20))
        yr += c.height + 62
    D.text((W - mx - cw, yr - 6), 'Associated Press, February 18, 2025', font=sans(42, 500), fill=MUT)
    y = max(y, yr + 54)
    y += 8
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
