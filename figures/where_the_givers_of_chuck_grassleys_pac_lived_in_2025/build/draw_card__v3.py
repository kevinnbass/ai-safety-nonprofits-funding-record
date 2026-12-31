"""Draws CARD__v3.png out of the tables and the fonts in build.
python3 -IB build/draw_card__v3.py          draws the card again and compares every pixel with CARD__v3.png, the last line is "card: PASS"
python3 -IB build/draw_card__v3.py --write  writes CARD__v3.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 4700
mx = 110
KICK = "THE HAWKEYE PAC, THE SECOND FUND OF IOWA'S SENATOR CHUCK GRASSLEY"
HEAD = ("Grassley's PAC in 2025:", 'People in Berkeley $25,000, Iowans nothing.')
SUB = 'What people gave to the PAC, by the town that its reports print. 36 people are on its lists for 2025, and nobody from Iowa.'
TOWNS = 6
STATE = {'Berkeley': ', California', 'Arlington': ', Virginia', 'Alexandria': ', Virginia', 'Nashua': ', New Hampshire'}
WHAT = {'METR': 'tests the AI of Anthropic and OpenAI', 'Redwood Research': 'advises Anthropic and Google DeepMind'}
FOOT = ("It's one fund and not Grassley's campaign, where people from Iowa do give. In four of the twelve years before 2025 nobody from Iowa is on its lists either. "
        "It's their own money, and it's legal. No paper says why they gave or who told them about this PAC, and five of the six gave to other members of Congress that year, too. Another PAC with the treasurer of ARI's PAC had given it $1,000 in May. PACs and campaigns gave it $210,000 in 2025, among them the campaign of Joni Ernst, Iowa's other senator in 2025, $5,000. Panel 2 is without the joint fund, which brought more in 2015, 2016, 2020 to 2023 and 2026.")
SOURCES = "Sources: 60 reports of the Hawkeye PAC and two of ARI's PAC to the Federal Election Commission; Senate Judiciary Committee, May 15, 2025; Congressional Record."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def dollars(t):
    return int(t.strip('$').replace(',', ''))


def numbers():
    town, years, week = table('by_town_2025.tsv'), table('by_year.tsv'), table('the_week.tsv')
    y = {r['year']: r for r in years}
    if (town[0]['town'], town[0]['dollars'], sum(int(r['people']) for r in town)) != ('Berkeley', '$25,000', 36) or any(r['state'] == 'IA' for r in town):
        raise ValueError('the towns')
    if (y['2025']['straight_from_people'], y['2025']['best_seven_days'], y['2024']['straight_from_people'], len(years)) != ('$66,000', '$30,000', '$30,500', 14):
        raise ValueError('the years')
    if sum(dollars(r['dollars']) for r in week) != 30000 or sum('$5,000' in r['the_same_person_at_aris_pac'] for r in week) != 5:
        raise ValueError('the week')
    return town, years, week


def draw():
    from PIL import Image, ImageDraw, ImageFont
    town, years, week = numbers()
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

    def right(x, y, t, f, fill):
        D.text((x - D.textlength(t, font=f), y), t, font=f, fill=fill)

    D.text((mx, 80), KICK, font=sans(56, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    s = 226
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    D.text((mx, 212), HEAD[0], font=serif(s), fill=INK)
    y = 212 + round(s * 1.16)
    D.text((mx, y), HEAD[1], font=serif(s), fill=ACCT)
    y = para(mx, y + round(s * 1.4), SUB, sans(56, 400), W - 2 * mx, SEC, 74) + 40

    # panel 1: the towns
    title(y, '1  Where the money of people came from in 2025')
    yy = y + 140
    xb, full = mx + 830, W - 2 * mx - 830 - 760
    show = [(r['town'] if r['town'] != 'Washington' else 'Washington, D.C.', dollars(r['dollars']), int(r['people'])) for r in town[:TOWNS]] + [('Iowa, the whole state', 0, 0)]
    for n, v, p in show:
        hot, iowa = n == 'Berkeley', n.startswith('Iowa')
        D.text((mx, yy), n + STATE.get(n, ''), font=sans(58, 700 if hot or iowa else 500), fill=ACCT if hot else INK)
        b = round(v / 25000 * full)
        if v:
            D.rectangle((xb, yy + 6, xb + b, yy + 66), fill=ACC if hot else GREY)
        else:
            D.line((xb, yy + 6, xb, yy + 66), fill=INK, width=6)
        t = f'${v:,}'
        D.text((xb + b + 26, yy), t, font=sans(58, 700), fill=ACCT if hot else INK)
        x = xb + b + 26 + D.textlength(t, font=sans(58, 700)) + 28
        D.text((x, yy + 4), 'nobody on the list' if not v else 'one person' if p == 1 else f'{p} people', font=sans(50, 400), fill=SEC)
        yy += 92
    y = yy + 40

    # panel 2: the years
    title(y, '2  One week against whole years: what people gave straight to the PAC')
    base, top, high = y + 830, y + 250, 66000
    n = len(years)
    step = (W - 2 * mx) / n
    wide = round(step * 0.74)
    px = lambda v: round(v / high * (base - top))
    D.line((mx, base, W - mx, base), fill=INK, width=4)
    for i, r in enumerate(years):
        v = dollars(r['straight_from_people'])
        x = round(mx + i * step + (step - wide) / 2)
        D.rectangle((x, base - px(v), x + wide, base), fill=GREY)
        lab = f'${v:,}'
        f = sans(44, 600)
        if r['year'] == '2025':
            w = dollars(r['best_seven_days'])
            D.rectangle((x, base - px(w), x + wide, base), fill=ACC)
            t1, t2 = '$30,000', 'in 7 days'
            D.text((x + wide / 2 - D.textlength(t1, font=sans(40, 700)) / 2, base - px(w) / 2 - 50), t1, font=sans(40, 700), fill='#ffffff')
            D.text((x + wide / 2 - D.textlength(t2, font=sans(36, 600)) / 2, base - px(w) / 2 + 2), t2, font=sans(36, 600), fill='#ffffff')
        D.text((x + wide / 2 - D.textlength(lab, font=f) / 2, base - px(v) - 58), lab, font=f, fill=INK)
        g = sans(46, 700 if r['year'] in ('2024', '2025') else 500)
        D.text((x + wide / 2 - D.textlength(r['year'], font=g) / 2, base + 16), r['year'], font=g, fill=INK)
    t = 'to Nov. 23'
    D.text((round(mx + (n - 1) * step + step / 2) - D.textlength(t, font=sans(36, 500)) / 2, base + 72), t, font=sans(36, 500), fill=SEC)
    para(mx, y + 134, 'July 11 to 17, 2025 brought almost as much as all of 2024. From 2013 until then no seven days had brought more than $18,000. The 256 names of 2013 to 2024: 46 from Iowa, none from Berkeley.', sans(50, 400), 2700, SEC, 64)
    y = base + 150

    # panel 3: the week
    title(y, '3  Six gifts of $5,000, the most the law allows, and the bill')
    yy = y + 134
    c = (mx, mx + 330, mx + 740, mx + 2330)
    for x, t in zip(c, ('Day', 'Town', 'Employer in the report', "Also gave to ARI's PAC")):
        D.text((x, yy), t, font=sans(46, 600), fill=MUT)
    yy += 74
    for r in week:
        D.line((mx, yy - 8, W - mx, yy - 8), fill=HAIR, width=3)
        bk = r['town'] == 'Berkeley'
        a = r['the_same_person_at_aris_pac'].split(',')[0]
        month = {'02': 'Feb.', '03': 'March', '05': 'May', '07': 'July'}
        D.text((c[0], yy + 6), 'July ' + r['day'][8:], font=sans(54, 700), fill=INK)
        D.text((c[1], yy + 6), r['town'], font=sans(54, 600), fill=ACCT if bk else INK)
        e = r['employer_in_the_report']
        D.text((c[2], yy + 6), e, font=sans(54, 600), fill=INK)
        if e in WHAT:
            D.text((c[2] + D.textlength(e, font=sans(54, 600)) + 26, yy + 9), WHAT[e], font=sans(50, 400), fill=SEC)
        z = '$5,000, ' + month[a[5:7]] + ' ' + str(int(a[8:])) if a.startswith('2025') else 'nothing in 2025'
        D.text((c[3], yy + 6), z, font=sans(54, 700 if a == '2025-07-16' else 500), fill=ACCT if a == '2025-07-16' else INK)
        yy += 84
    yy += 26
    D.rectangle((mx, yy, W - mx, yy + 340), fill=SOFT)
    b = para(mx + 40, yy + 30, "May 15, 2025: Grassley, two more Republicans and three Democrats bring in a bill to protect whistleblowers at AI companies. One of the people whom the press release quotes is Brad Carson, who runs Americans for Responsible Innovation (ARI), a group that lobbies for AI rules and has a PAC.", sans(54, 500), W - 2 * mx - 80, INK, 70)
    b = para(mx + 40, b, "Grassley's bill isn't law.", sans(54, 700), W - 2 * mx - 80, INK, 70)
    if b > yy + 340:
        raise ValueError(f'the box is too small: {b - yy}')
    y = yy + 340 + 46
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 28, FOOT, sans(46, 400), W - 2 * mx, MUT, 59) + 6
    y = para(mx, y, SOURCES, sans(46, 600), W - 2 * mx, SEC, 59)
    print('the last line ends at', round(y), 'of', H)
    if y + 50 > H:
        raise ValueError(f'the card is too long: {y}')
    return im.crop((0, 0, W, round(y) + 50))


def difference(im):
    """how many pixels of CARD__v3.png are not as drawn"""
    from PIL import Image, ImageChops
    with Image.open(O / 'CARD__v3.png') as f:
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
        card.save(O / 'CARD__v3.png')
        print('card written')
    else:
        n = difference(card)
        print(n, 'pixels differ')
        print('card: FAIL' if n else 'card: PASS')
        sys.exit(1 if n else 0)
