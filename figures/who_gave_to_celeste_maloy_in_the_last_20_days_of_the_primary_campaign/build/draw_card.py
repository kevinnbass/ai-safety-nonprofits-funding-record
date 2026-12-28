"""Draws CARD.png out of the tables and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d'
W, H = 3600, 4700
mx = 110
KICK = 'WHO GAVE TO CELESTE MALOY, REPUBLICAN OF UTAH, IN THE LAST 20 DAYS OF THE PRIMARY CAMPAIGN'
HEAD = ('Utah gave $13,680.', 'The AI safety world gave $68,500.')
SUB = "Every person in the campaign's report from June 4 to primary day, June 23, 2026: 14 people from Utah, 20 people from the AI safety world, and 11 others with $25,250."
GROUPS = (('Anthropic', 10, ''), ('METR', 2, 'by a report of 2025'), ('Machine Intelligence Research Inst', 1, 'Eliezer Yudkowsky, $3,500'), ('AI Policy Network', 1, 'its president'), ('Redwood Research', 1, ''), ('Longview Philanthropy', 1, ''), ('AI Futures Project', 1, ''), ('Tarbell Center for AI Journalism', 1, 'a reporter'), ('Horizon Institute', 1, 'by a report of 2025'), ('University of California', 1, 'gave $500,000 to Public First'))
ADS = 'One of these super PACs, Defending Our Values PAC, paid $998,739 for ads and mailers for Maloy.'
FOOT = ("It's their own money, and it's legal. We found no paper that says that anybody arranged the gifts or that they had to do with a bill, and four of the 20 gave before the debate. PACs and other campaigns gave $129,000 in the same 20 days. "
        "Of the $2.1 million only $105,000 went straight to the super PAC that paid for Maloy's ads. In the middle of that network stands Public First Action. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its money can't be used to influence elections. No filing says whose money paid for the ads.")
SOURCES = 'Sources: reports to the Federal Election Commission by the campaign, its joint fund, three super PACs and Keeping America Strong PAC; Deseret News, June 16, 2026.'


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def dollars(t):
    return int(t.strip('$').replace(',', ''))


def numbers():
    people, first, pacs = table('every_person.tsv'), table('by_first_day.tsv'), table('into_the_super_pacs.tsv')
    s = {g: sum(dollars(r['dollars']) for r in people if r['group'] == g) for g in ('Utah', 'AI safety world', 'others')}
    who = {}
    for r in pacs:
        who[r['who']] = who.get(r['who'], 0) + dollars(r['dollars'])
    to = sum(dollars(r['dollars']) for r in pacs if r['super_pac'] == 'Defending Our Values PAC')
    if s != {'Utah': 13680, 'AI safety world': 68500, 'others': 25250} or sum(who.values()) != 2104900 or to != 105000 or sum(n for _, n, _ in GROUPS) != 20:
        raise ValueError('the numbers of the card')
    if (first[0]['people_from_utah'], first[0]['people_from_the_ai_safety_world']) != ('14', '20'):
        raise ValueError('the people')
    return people, first[-1], who


def draw():
    from PIL import Image, ImageDraw, ImageFont
    people, whole, who = numbers()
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

    def middle(x, y, t, f, fill):
        D.text((x - D.textlength(t, font=f) / 2, y), t, font=f, fill=fill)

    D.text((mx, 80), KICK, font=sans(56, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    s = 214
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    D.text((mx, 212), HEAD[0], font=serif(s), fill=INK)
    y = 212 + round(s * 1.1)
    D.text((mx, y), HEAD[1], font=serif(s), fill=ACCT)
    y = para(mx, y + round(s * 1.35), SUB, sans(56, 400), W - 2 * mx, SEC, 74) + 40

    # panel 1: every gift by its day, the AI safety world above the line, Utah below it
    title(y, '1  Every gift from the two sides, by its day in June')
    left, step, unit = mx + 60, (W - 2 * mx - 120) / 20, 860 / 37000
    base = y + 130 + 1010
    for d in range(4, 24):
        x = left + (d - 4) * step
        for g, up, fill in (('AI safety world', True, ACC), ('Utah', False, GREY)):
            at = base - 6 if up else base + 84
            gifts = sorted((dollars(r['dollars']) for r in people if r['group'] == g and int(r['day'][8:]) == d), reverse=True)
            for v in gifts:
                h = max(6, round(v * unit))
                D.rectangle((x + 12, at - h + 6, x + step - 12, at) if up else (x + 12, at, x + step - 12, at + h - 6), fill=fill)
                at += -h if up else h
            if gifts:
                t = f'${sum(gifts):,}'
                middle(x + step / 2, at - 66 if up else at + 8, t, sans(46, 700), ACCT if up else SEC)
        middle(x + step / 2, base + 12, str(d), sans(50, 600), INK)
    D.line((mx, base, W - mx, base), fill=INK, width=5)
    D.text((left + 10, y + 150), 'The AI safety world', font=sans(60, 700), fill=ACCT)
    D.text((left + 10, base + 210), 'Utah', font=sans(60, 700), fill=SEC)
    for d, dy, t in ((15, 500, 'June 15: a PAC puts $300,000 into ads against Maloy, all of it from a company in Lehi, Utah'), (16, 330, 'June 16: a debate, AI is the hot topic')):
        x = left + (d - 4) * step + step / 2
        w = 900
        f = sans(50, 600)
        lines = wrap(t, f, w)
        yy = y + dy
        for k, line in enumerate(lines):
            D.text((x - 40 - D.textlength(line, font=f), yy + k * 62), line, font=f, fill=INK)
        D.line((x, yy + 8, x, base - 12), fill=INK, width=5)
        D.ellipse((x - 13, base - 25, x + 13, base + 1), fill=INK)
    x = left + 19 * step + step / 2
    middle(x, base - 650, 'primary', sans(50, 600), INK)
    middle(x, base - 590, 'day', sans(50, 600), INK)
    y = base + 330

    # panel 2 and 3
    half = (W - 2 * mx - 110) // 2
    xr = mx + half + 110
    title(y, '2  Who the 20 are', mx, mx + half)
    title(y, '3  The second way in has no limit', xr, W - mx)
    y2 = y + 136
    for name, n, more in GROUPS:
        for k in range(n):
            D.ellipse((mx + k * 50, y2 + 10, mx + k * 50 + 40, y2 + 50), fill=ACC)
        xx = mx + n * 50 + 22
        D.text((xx, y2), name, font=sans(50, 700), fill=INK)
        xx += D.textlength(name, font=sans(50, 700)) + 20
        if more:
            f = sans(46, 400)
            if xx + D.textlength(more, font=f) > mx + half:
                y2 += 58
                xx = mx + n * 50 + 22
            D.text((xx, y2 + 3), more, font=f, fill=SEC)
        y2 += 78
    y3 = para(xr, y + 136, '$3,500 is the limit for one person, one candidate and one election. Three of the 20 had also given to the super PACs of one network before primary day:', sans(50, 400), half, SEC, 64) + 20
    top = max(who.values())
    for name, v in sorted(who.items(), key=lambda z: -z[1]):
        D.text((xr, y3), name, font=sans(50, 600), fill=INK)
        b = round(v / top * (half - 420))
        D.rectangle((xr, y3 + 68, xr + b, y3 + 128), fill=ACC)
        D.text((xr + b + 22, y3 + 66), f'${v:,}', font=sans(54, 700), fill=ACCT)
        y3 += 158
    y3 = para(xr, y3 + 6, ADS, sans(52, 700), half, INK, 66)
    y = max(y2, y3) + 34

    # panel 4: the whole campaign
    title(y, "4  Over the whole campaign it's the other way round")
    D.text((mx, y + 122), 'All people named in the reports, January 2025 to primary day', font=sans(50, 400), fill=SEC)
    yy = y + 204
    full = W - 2 * mx - 1500
    for name, t, n, fill, ink in (('Utah', whole['utah'], whole['people_from_utah'], GREY, INK), ('The AI safety world', whole['ai_safety_world'], whole['people_from_the_ai_safety_world'], ACC, ACCT)):
        D.text((mx, yy), name, font=sans(56, 700), fill=INK)
        b = round(dollars(t) / dollars(whole['utah']) * full)
        D.rectangle((mx + 640, yy + 4, mx + 640 + b, yy + 66), fill=fill)
        D.text((mx + 640 + b + 24, yy), t + f' from {n} people', font=sans(56, 700), fill=ink)
        yy += 96
    y = yy + 24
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
