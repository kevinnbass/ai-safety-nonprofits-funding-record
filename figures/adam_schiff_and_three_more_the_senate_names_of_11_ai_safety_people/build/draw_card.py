"""Draws CARD.png out of the tables, the photographed passage and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 4700
mx = 110
KICK = "SEPTEMBER 2026, REPORTS TO THE FEDERAL ELECTION COMMISSION"
HEAD = ('Adam Schiff and three more:', '11 AI safety donors gave $14,000 each.')
SUB = 'ActBlue took 280,191 orders in September 2026 with at least one of these four Senate campaigns in them. Exactly 12 had all four, and 11 of the 12 came from donors of the AI safety world.'
FOUR = ('Adam Schiff', 'Josh Turek', 'Troy Jackson', 'Peggy Flanagan')
WHERE = ('California, next up in 2030', 'Iowa', 'Maine', 'Minnesota')
FOOT = ("It's their own money, and it's legal. Lists of candidates are normal: 679 other people gave to Turek, Sherrod Brown, James Talarico and Mary Peltola in a single day. No paper shows who put these four together or who made the donation page. "
        "Of the eleven, eight work at Anthropic, Coefficient Giving or a group in the field, two had given to a PAC for AI rules, one had listed the Center for Effective Altruism. For Reed's $6,500 there can be a plain reason that we don't know.")
BOX = "The weekend before September 22 Schiff invited Jackson and Flanagan to a roundtable with AI safety researchers in San Francisco. That weekend's fundraisers brought more than $750,000 for Flanagan, Jackson, Turek and the party's Senate committee. Ten of the 11 orders are older."
SOURCES = "Sources: 14 reports to the Federal Election Commission, one of them ActBlue's; LessWrong, March 28 and 29, 2026; San Francisco Standard, September 24, 2026; Politico, as quoted by the Republicans' Senate committee, September 22, 2026."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def dollars(t):
    return int(t.strip('$').replace(',', ''))


def numbers():
    twelve, reed = table('the_twelve.tsv'), table('reed_single_days.tsv')
    k = ('to_schiff', 'to_turek', 'to_jackson', 'to_flanagan')
    if len(twelve) != 12 or sum(all(r[q] == '$3,500' for q in k) for r in twelve) != 11 or sum(r['why_we_count_them'].startswith('not in') for r in twelve) != 1:
        raise ValueError('the twelve')
    if sum(r['employer_in_the_reports'] == 'Anthropic' for r in twelve) != 5 or {r['sum_in_a_single_day']: r['people'] for r in reed}['$6,500'] != '5':
        raise ValueError('the employers or Reed')
    m = {r['month']: r for r in table('orders_by_month.tsv')}['September 2026']
    if (m['orders_with_at_least_one'], m['with_all_four']) != ('280,191', '12') or m['orders_with_at_least_one'] not in SUB:
        raise ValueError('the orders')
    if len({r['in_this_order'] for r in table('the_twelve_orders.tsv')}) != 1:
        raise ValueError('the order of the names')
    return twelve, reed, k


def draw():
    from PIL import Image, ImageDraw, ImageFont
    twelve, reed, keys = numbers()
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
    y = para(mx, y + round(s * 1.4), SUB, sans(56, 400), W - 2 * mx, SEC, 74) + 40

    # panel 1: twelve people, four names
    title(y, '1  The twelve orders with all four names in them')
    c0, c1 = mx + 340, mx + 1330
    cw = (W - mx - c1) / 4
    yy = y + 130
    for i, (a, b) in enumerate(zip(FOUR, WHERE)):
        mid(c1 + cw * (i + 0.5), yy, a, sans(54, 700), INK)
        mid(c1 + cw * (i + 0.5), yy + 62, b, sans(42, 400), SEC)
    para(mx, yy - 4, 'By ActBlue\'s numbers each of the twelve gave to all four at once, with four gifts side by side.', sans(46, 500), c1 - mx - 60, SEC, 60)
    yy += 138
    for r in twelve:
        us = not r['why_we_count_them'].startswith('not in')
        D.line((mx, yy - 6, W - mx, yy - 6), fill=HAIR, width=3)
        D.text((mx, yy + 8), 'Sept. ' + str(int(r['day'][8:])), font=sans(52, 600), fill=INK if us else SEC)
        D.text((c0, yy + 8), r['employer_in_the_reports'], font=sans(52, 700 if us else 500), fill=INK if us else SEC)
        for i, q in enumerate(keys):
            x = c1 + cw * i
            D.rectangle((x + 14, yy + 2, x + cw - 14, yy + 74), fill=ACC if us else '#d9d5c9')
            mid(x + cw / 2, yy + 10, r[q], sans(48, 700), '#ffffff' if us else SEC)
        yy += 86
    lines = wrap(BOX, sans(52, 600), W - 2 * mx - 80)
    D.rectangle((mx, yy + 14, W - mx, yy + 14 + 66 * len(lines) + 48), fill=SOFT)
    para(mx + 40, yy + 38, BOX, sans(52, 600), W - 2 * mx - 80, INK, 66)
    yy += 66 * len(lines) + 72
    y = yy + 34

    # panel 2: Reed
    title(y, '2  Senator Jack Reed: what people gave in a single day, January 2025 to September 2026')
    yy = y + 136
    show = [r for r in reed if r['sum_in_a_single_day'] in ('$7,000', '$6,500', '$5,000')]
    full = 1500
    for r in show:
        hot = r['sum_in_a_single_day'] == '$6,500'
        p = int(r['people'])
        b = round(p / 71 * full)
        D.text((mx, yy), r['sum_in_a_single_day'], font=sans(56, 700), fill=ACCT if hot else INK)
        D.rectangle((c0, yy + 4, c0 + b, yy + 64), fill=ACC if hot else GREY)
        D.text((c0 + b + 26, yy), f'{p} people', font=sans(56, 700), fill=ACCT if hot else INK)
        x = c0 + b + 26 + D.textlength(f'{p} people', font=sans(56, 700)) + 26
        if hot:
            para(x, yy + 3, 'June 15 and 16, 2026, all five had listed Anthropic. Nobody else gave this sum. The same five gave the New Democrats\' PAC $5,000 each that week.', sans(52, 500), W - mx - x, INK, 66)
        elif r['sum_in_a_single_day'] == '$7,000':
            D.text((x, yy + 3), 'the most the law allows for two elections', font=sans(52, 400), fill=SEC)
        yy += 92 + 66 * hot
    y = yy + 36

    # panel 3: in their own words
    title(y, '3  How one team of theirs works, in its own words')
    t0 = y + 134
    with Image.open(O / 'build' / 'crops' / 'target.png') as f:
        c = f.convert('RGB').crop((0, 0, 2772, 804))
    w = 2020
    c = c.resize((w, round(w * c.size[1] / c.size[0])), Image.LANCZOS)
    with Image.open(O / 'build' / 'crops' / 'next_guy.png') as f:
        g = f.convert('RGB')
    g = g.resize((w, round(w * g.size[1] / g.size[0])), Image.LANCZOS)
    hh = c.size[1] + g.size[1] + 90
    D.rectangle((mx, t0, mx + w + 50, t0 + hh), fill='#ffffff', outline=HAIR, width=4)
    im.paste(c, (mx + 25, t0 + 20))
    D.line((mx + 25, t0 + c.size[1] + 42, mx + w + 25, t0 + c.size[1] + 42), fill=HAIR, width=4)
    im.paste(g, (mx + 25, t0 + c.size[1] + 64))
    x = mx + w + 110
    q = para(x, t0 + 2, 'Zach Stein-Perlman, then Eric Neyman, LessWrong, March 2026', sans(52, 700), W - mx - x, INK, 66)
    q = para(x, q + 2, 'The two run a team that recommends politicians to AI safety donors. They didn\'t name these four.', sans(50, 400), W - mx - x, SEC, 64) + 34
    q = para(x, q, '"I\'m pretty confident I\'m supporting you, but I need to check, because we like to move together."', sans(60, 700), W - mx - x, ACCT, 76) + 4
    q = para(x, q, "A \"very common\" answer, says Scott Wiener, the author of California's AI law.", sans(50, 400), W - mx - x, SEC, 64)
    y = max(t0 + hh, q) + 46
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
