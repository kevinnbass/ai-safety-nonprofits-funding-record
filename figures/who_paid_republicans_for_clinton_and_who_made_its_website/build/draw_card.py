"""Draws CARD.png out of the tables, the photographed passage and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5400
mx = 110
KICK = "2016: REPORTS TO THE FEDERAL ELECTION COMMISSION, AND THE GROUP'S HOME PAGE"
HEAD = ('Republicans for Clinton: 89% Moskovitz money,', 'website by a Democratic firm.')
FOOT = ("It's legal, and the money was no secret: the Center for Public Integrity wrote about the first $250,000 before the vote. No paper says why the promise went from the page, or that Moskovitz asked for it. "
        "The two founders had worked in George W. Bush's administration. The $900,000 stands in the reports as an ad buy. The reports don't say whose firm Romulus, LLC is.")
SOURCES = "Sources: five reports of R4C16 to the Federal Election Commission; r4c16.org in the Internet Archive; talbotdigital.com; Center for Public Integrity, October 28, 2016."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    money, race, rom, home = table('money_in.tsv'), table('money_for_the_race.tsv'), table('romulus.tsv'), table('the_home_page.tsv')
    v = lambda t: float(t.strip('$').replace(',', ''))
    mosk = sum(v(r['dollars']) for r in money if r['from'] == 'Dustin Moskovitz')
    total = v(money[-1]['dollars'])
    talbot = sum(v(r['dollars']) for r in race if r['paid_to'] == 'Talbot Digital')
    spent = sum(v(r['dollars']) for r in race)
    left = sum(v(r['dollars']) for r in rom)
    if (mosk, total, talbot, round(spent, 2), round(left, 2)) != (1000000, 1120555.25, 900000, 913619.29, 122830.68) or round(100 * mosk / total) != 89:
        raise ValueError('the money')
    if [r['asks_for_Republicans_in_Congress'] for r in home if r['copy_of'] in ('2016-10-17', '2016-11-04')] != ['yes', 'no']:
        raise ValueError('the home page')
    return mosk, total, talbot, spent, left


def draw():
    from PIL import Image, ImageDraw, ImageFont
    mosk, total, talbot, spent, left = numbers()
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
    s = 200
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    D.text((mx, 212), HEAD[0], font=serif(s), fill=INK)
    y = 212 + round(s * 1.14)
    D.text((mx, y), HEAD[1], font=serif(s), fill=ACCT)
    y += round(s * 1.14) + 70

    # panel 1: the money
    title(y, '1  Who paid, and who was paid')
    yy = y + 136
    full = W - 2 * mx
    for label, whole, part, name, note, col in (
            ('Money that came in, 2016: $1,120,555', total, mosk, 'Dustin Moskovitz, Democratic megadonor: $1,000,000', 'others', ACC),
            ('Paid for the race, all of it for Hillary Clinton: $913,619', spent, talbot, 'Talbot Digital, an ad firm for Democrats: $900,000', '', ACC)):
        D.text((mx, yy), label, font=sans(54, 600), fill=INK)
        yy += 78
        w, p = round(whole / total * full), round(part / total * full)
        D.rectangle((mx, yy, mx + w, yy + 112), fill='#d9d5c9')
        D.rectangle((mx, yy, mx + p, yy + 112), fill=col)
        D.text((mx + 34, yy + 24), name, font=sans(56, 700), fill='#ffffff')
        if note:
            mid(mx + (p + w) / 2, yy + 28, note, sans(50, 500), SEC)
        yy += 146
    D.text((mx, yy), 'Paid after the vote to one consulting firm: $122,831', font=sans(54, 600), fill=INK)
    yy += 78
    p = round(left / total * full)
    D.rectangle((mx, yy, mx + p, yy + 112), fill=GREY)
    para(mx + p + 34, yy - 6, 'to Romulus, LLC. John Stubbs, the co-founder and treasurer, had founded a consulting firm called Romulus Global Issues Management.', sans(50, 500), full - p - 34, INK, 62)
    y = yy + 152

    # panel 2: the promise
    title(y, '2  What the home page asked Republicans to do')
    yy = y + 140
    c0 = mx + 560

    def crop(name, x, y, w):
        with Image.open(O / 'build' / 'crops' / name) as f:
            c = f.convert('RGB')
        c = c.resize((w, round(w * c.size[1] / c.size[0])), Image.LANCZOS)
        D.rectangle((x - 22, y - 16, x + w + 22, y + c.size[1] + 16), fill='#ffffff', outline=HAIR, width=4)
        im.paste(c, (x, y))
        return y + c.size[1]

    cw = W - mx - c0 - 22
    q = crop('oct17_vote.png', c0, yy, cw)
    D.text((mx, yy + 4), 'October 17', font=sans(62, 700), fill=INK)
    para(mx, yy + 84, 'at the top of the page: "save the Senate". By then the group had $250,000 from Moskovitz.', sans(46, 400), 500, SEC, 58)
    yy = q + 48
    D.text((mx, yy), 'October 24', font=sans(62, 700), fill=ACCT)
    D.text((c0, yy), '$750,000 from Dustin Moskovitz', font=sans(62, 700), fill=ACCT)
    yy += 116
    q = crop('nov4_vote.png', c0, yy, cw)
    D.text((mx, yy + 4), 'November 4', font=sans(62, 700), fill=INK)
    para(mx, yy + 84, 'at the top: "Country Before Party". The word Senate is nowhere on the page.', sans(46, 400), 500, SEC, 58)
    y = q + 62

    # panel 3: the firm
    title(y, '3  What Talbot Digital, the ad firm, wrote about its best work of 2016')
    yy = y + 146
    q = crop('talbot_elect.png', mx + 22, yy, W - 2 * mx - 44)
    q = crop('talbot_website.png', mx + 22, q + 56, W - 2 * mx - 44)
    y = q + 62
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
