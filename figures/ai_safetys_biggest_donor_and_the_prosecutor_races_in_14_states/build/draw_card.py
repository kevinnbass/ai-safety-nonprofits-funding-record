"""Draws CARD.png out of the tables the_14_states, the_33_gifts, what_the_fund_booked, from_the_donors_action_fund, the_texas_pac, the_first_year_and_after and the_ai_lobby_2025 and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#cfc9ba'
W, H = 3600, 5200
mx = 110
KICK = "DUSTIN MOSKOVITZ'S DONOR GROUP: OPEN PHILANTHROPY, TODAY COEFFICIENT GIVING"
HEAD = ("AI safety's biggest donor backed", 'prosecutor races in 14 states.')
SUB = "It helped to start a fund and gave it most of its money. The fund paid local groups and PACs, and one of them was \"Women's Health and Safety PAC\"."
WORDS = (("The fund's tax return to August 2020", '"SUPPORT WORK TO ELECT REFORM-ORIENTED PROSECUTORS"'),
         ("Alexander Berger, now the donor group's CEO, in July 2018, on the fund", '"we are a minority of the overall funding"'),
         ('Dustin Moskovitz, Bluesky, May 1, 2026', '"we worked on criminal justice reform (less prosecutorial judges, lower minimum sentences, etc) across state lines and got a lot of hate for it."'))
FOOT = ("33 gifts, $9,061,017, 26 percent of what the fund gave away, name prosecutor elections in its tax returns; six of them, $5,620,000, mix them with other work, the one to the Texas PAC too. The returns name places, never a candidate; the two names in Texas stand in the PAC's own report. California: four gifts of Cari Tuna that the donor recommended. "
        "In 2018 Berger said that none of the donor's money was in a race in Oregon; Chan Zuckerberg Advocacy had given $10 million by then, the donor $6.3 million. Others gave to such races, too, and George Soros is the best known. The PAC's donation page said that it fights to elect district attorneys who defend women's rights after Roe. No paper that we have joins this money to AI. It's legal. Moskovitz: \"Our Anthropic shares are entirely in our foundation - no personal benefit.\"")
SOURCES = "Sources: tax returns of Accountable Justice Action Fund, Sept. 2017 to Aug. 2025, and of the donor's action fund, 2017 to 2025; of Chan Zuckerberg Advocacy, 2017; the PAC's 13 reports to the FEC and one to Texas; Oregon Public Broadcasting, July 18, 2018; Coefficient Giving's archive file; Bluesky."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    states, gifts, booked, donor, pac, lobby, years = (table(n + '.tsv') for n in ('the_14_states', 'the_33_gifts', 'what_the_fund_booked', 'from_the_donors_action_fund', 'the_texas_pac', 'the_ai_lobby_2025', 'the_first_year_and_after'))
    num = lambda t: float(t.strip('$').replace(',', ''))
    b, d = sum(num(r['dollars_booked']) for r in booked), sum(num(r['dollars']) for r in donor if r['calendar_year'] < '2025')
    share = num(lobby[1]['dollars']) / num(lobby[0]['dollars'])
    if (len(states), len(gifts), sum(num(r['dollars']) for r in gifts), b, d, num(pac[0]['dollars']), num(pac[2]['dollars']), int(share * 100)) != (14, 33, 9061017, 76658845, 57450000, 380000, 200000, 96):
        raise ValueError('the numbers of the card')
    y = [num(r['dollars']) for r in years]
    if y != [17050000, 6300000, 10000000, 59608845, 51150000] or y[0] + y[3] != b or y[1] + y[4] != d:
        raise ValueError('the first year and after')
    return states, y[1] / y[0], y[4] / y[3], share


def draw():
    from PIL import Image, ImageDraw, ImageFont
    states, *shares = numbers()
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

    def title(y, t, x=mx, x2=W - mx):
        D.line((x, y, x2, y), fill=INK, width=5)
        D.text((x, y + 26), t, font=sans(62, 700), fill=INK)

    def arrow(xa, ya, xb, yb, fill):
        D.line((xa, ya, xb, yb), fill=fill, width=12)
        s = 28
        if xa == xb:
            q = 1 if yb > ya else -1
            D.polygon((xb - s, yb - q * 6, xb + s, yb - q * 6, xb, yb + q * 40), fill=fill)
        else:
            q = 1 if xb > xa else -1
            D.polygon((xb - q * 6, yb - s, xb - q * 6, yb + s, xb + q * 40, yb), fill=fill)

    D.text((mx, 80), KICK, font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    z = 200
    while max(D.textlength(t, font=serif(z)) for t in HEAD) > W - 2 * mx:
        z -= 2
    D.text((mx, 212), HEAD[0], font=serif(z), fill=INK)
    D.text((mx, 212 + round(z * 1.1)), HEAD[1], font=serif(z), fill=ACCT)
    y = para(mx, 212 + round(z * 2.32), SUB, sans(54, 400), W - 2 * mx, SEC, 72)
    # 1 the chain in Texas
    top = y + 34
    title(top, '1  Texas, October 2022: from the donor to the ads')
    y = top + 140
    gap, bh = 130, 420
    bw = (W - 2 * mx - 3 * gap) // 4
    cells = (("The donor's action fund", '$57 million to the next one from 2017 to 2024', ACC, '#ffffff'), ('Accountable Justice Action Fund', '$380,000 to the next one on August 24, 2022', '#efebdf', INK),
             ("Women's Health and Safety PAC", '$9 from everybody else, by all 13 of its reports', '#efebdf', INK), ('Online ads', "$200,000, 15 days before the vote, for Joe Gonzales in San Antonio and John Creuzot in Dallas", INK, '#ffffff'))
    for i, (a, b, c, ink) in enumerate(cells):
        x = mx + i * (bw + gap)
        D.rectangle((x, y, x + bw, y + bh), fill=c)
        q = para(x + 32, y + 28, a, sans(56, 700), bw - 56, ink, 68) + 8
        para(x + 32, q, b, sans(47, 400), bw - 56, ink, 60)
        if i:
            arrow(x - gap + 12, y + bh // 2, x - 48, y + bh // 2, ACC)
    y = para(mx, y + bh + 24, 'Both won on November 8, 2022.', sans(48, 600), W - 2 * mx, ACCT, 60)
    # 2 the states
    top = y + 30
    title(top, '2  The 14 states, and the money that names prosecutor elections there')
    y = top + 134
    tw, th, tg = (W - 2 * mx - 6 * 24) // 7, 190, 24
    for i, r in enumerate(states):
        x, yy = mx + (i % 7) * (tw + tg), y + (i // 7) * (th + tg)
        hot = i < 4
        D.rectangle((x, yy, x + tw, yy + th), fill=ACC if hot else '#efebdf')
        D.text((x + 26, yy + 28), r['state'], font=sans(48, 700), fill='#ffffff' if hot else INK)
        D.text((x + 26, yy + 104), r['dollars'], font=sans(50, 400), fill='#ffffff' if hot else SEC)
    y = para(mx, y + 2 * th + tg + 22, "By the fund's tax returns, and for California by the donor's own list. Gifts that name no state aren't in these sums, and the $380,000 for the Texas PAC is one of them.", sans(46, 400), W - 2 * mx, SEC, 60)
    # 3 who paid
    top = y + 30
    title(top, "3  The donor's share of the money")
    y = top + 134
    full = W - 2 * mx
    for lab, v, t in (("The fund in its first year, to August 2018", shares[0], '37 cents of every dollar'), ("The fund after that, to August 2025", shares[1], 'about 86 cents of every dollar'), ("Brad Carson's AI lobby, Americans for Responsible Innovation, gifts of 2025", shares[2], 'at least 96 cents of every dollar')):
        D.text((mx, y), lab, font=sans(48, 600), fill=INK)
        D.rectangle((mx, y + 70, mx + full, y + 150), fill=GREY)
        D.rectangle((mx, y + 70, mx + round(full * v), y + 150), fill=ACC)
        D.text((mx + 26, y + 80), t, font=sans(50, 700), fill='#ffffff')
        y += 186
    top = y + 24
    title(top, '4  In their own words')
    y = top + 122
    col = (W - 2 * mx - 160) // 3
    ends = []
    for i, (a, b) in enumerate(WORDS):
        x = mx + i * (col + 80)
        q = para(x, y, a, sans(44, 600), col, MUT, 56) + 8
        ends.append(para(x, q, b, serif(60, 560), col, ACCT if i == 2 else INK, 74))
    y = max(ends) + 36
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
