"""Draws CARD.png out of the_price in ../tables, the three cuts in crops and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import datetime
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#cfc9ba'
YELLOW = '#ffe27a'
W, H = 3600, 4300
mx = 110
KICK = "WHO WAS THE CLIENT FOR THE REPORT ON THE PENTAGON'S AI?"
HEAD = ("$540,000 for Blinken's firm.", 'The report never names its client.')
SUB = "The donor: Open Philanthropy, today Coefficient Giving, the group of Dustin Moskovitz and Cari Tuna. The firm: WestExec Advisors, co-founded by Antony Blinken in 2017."
EVENTS = (('2020-10-06', 'Oct. 6, 2020: the report comes out'), ('2021-01-26', 'Jan. 26, 2021: Antony Blinken is Secretary of State'), ('2021-01-21', 'Jan. 21, 2021: Avril Haines, a co-author, is Director of National Intelligence'))
FOOT = ("The contract was for writing the report and for getting it out. The donor had it on its own website before the report was out. Its page doesn't say why the price went up. Nothing here says that Blinken worked on the report, or that the contract had to do with a job in the government. "
        "Haines told the Senate of working less than a day a month for the firm, for $68,706 in three years. The donor hired the firm of Condoleezza Rice, Stephen Hadley and Robert Gates in 2020, too, for $25,000. "
        "In 2020 there was no Anthropic yet.")
SOURCES = "Sources: the donor's page on Sept. 24 and Nov. 27, 2020 and March 4, 2021 (Internet Archive) and its list today; WestExec, Building Trust through Testing; Senate Intelligence Committee."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    r = table('the_price.tsv')
    d = [(datetime.date.fromisoformat(x['day']), int(x['dollars']), x['the_donors_page_says']) for x in r]
    if [(x[1], x[2]) for x in d] != [(310000, 'up to $310,000'), (390000, '$390,000'), (390000, '$390,000'), (540000, '$540,000')]:
        raise ValueError('the numbers of the card')
    return d


def draw():
    from PIL import Image, ImageDraw, ImageFont
    d = numbers()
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

    def para(x, y, t, f, width, fill, lh):
        cur = ''
        for z in t.split():
            k = (cur + ' ' + z).strip()
            if D.textlength(k, font=f) > width:
                D.text((x, y), cur, font=f, fill=fill)
                y += lh
                cur = z
            else:
                cur = k
        D.text((x, y), cur, font=f, fill=fill)
        return y + lh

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

    def title(y, t, x=mx, x2=W - mx):
        D.line((x, y, x2, y), fill=INK, width=5)
        D.text((x, y + 26), t, font=sans(62, 700), fill=INK)

    D.text((mx, 80), KICK, font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    D.text((mx, 212), HEAD[0], font=serif(172), fill=ACCT)
    D.text((mx, 402), HEAD[1], font=serif(172), fill=INK)
    para(mx, 640, SUB, sans(56, 400), W - 2 * mx, SEC, 74)
    # ---- panel 1: the price on the donor's own page
    top = 850
    title(top, "1  What the donor's own page says the contract is worth")
    base, tall = 1800, 660
    x0, x1 = mx + 60, W - mx - 60
    a, b = datetime.date(2020, 9, 1), datetime.date(2021, 7, 1)
    px = lambda t: x0 + (t - a).days / (b - a).days * (x1 - x0)
    D.line((mx, base, W - mx, base), fill=INK, width=4)
    for q in range(10):
        t = datetime.date(2020 + (8 + q) // 12, (8 + q) % 12 + 1, 1)
        D.line((px(t), base, px(t), base + 14), fill=INK, width=4)
        s = ('Sept. 2020', 'Oct.', 'Nov.', 'Dec.', 'Jan. 2021', 'Feb.', 'March', 'April', 'May', 'June')[q]
        D.text((px(t) + 10, base + 14), s, font=sans(42, 500), fill=MUT) if q not in (1, 4) else D.text((px(t) + (90 if q == 1 else 10), base + 14), s, font=sans(42, 500), fill=MUT)
    bw = 330
    when = ('Sept. 24, 2020', 'Nov. 27, 2020', 'March 4, 2021', 'since May 2021')
    for q, (day, v, says) in enumerate(d):
        cx = px(datetime.date(2021, 5, 28)) if q == 3 else px(day)
        y = base - v / 540000 * tall
        c = ACC if q == 3 else GREY
        D.rectangle((cx - bw / 2, y, cx + bw / 2, base), fill=c)
        f = serif(104 if q == 3 else 78)
        say = says
        D.text((cx - D.textlength(say, font=f) / 2, y - (128 if q == 3 else 100)), say, font=f, fill=ACCT if q == 3 else INK)
        f = sans(42, 700)
        D.text((cx - D.textlength(when[q], font=f) / 2, base - 66), when[q], font=f, fill='white' if q == 3 else INK)
    y = base + 100
    for q, (day, s) in enumerate(EVENTS):
        x = px(datetime.date.fromisoformat(day))
        yy = y + q * 78
        D.line((x, base + 4, x, yy + 34), fill=INK, width=5)
        D.ellipse((x - 11, base - 11, x + 11, base + 11), fill=INK)
        D.line((x, yy + 34, x + 34, yy + 34), fill=INK, width=5)
        D.text((x + 48, yy), s, font=sans(52, 700), fill=INK)
    # ---- panel 2: the cover, panel 3: the answer to the Senate
    top = y + 3 * 78 + 60
    x2 = mx + 1340
    title(top, '2  The report', mx, x2)
    with Image.open(O / 'build/crops/cover.png') as f:
        cov = f.convert('RGB')
    w = x2 - mx
    k = w / cov.size[0]
    h = round(cov.size[1] * k)
    im.paste(cov.resize((w, h), Image.LANCZOS), (mx, top + 130))
    u = 300 / 72 * k
    bx = (mx + (68.2 - 48) * u - 10, top + 130 + (448.5 - 140) * u - 2, mx + (132.8 - 48) * u + 12, top + 130 + (464.9 - 140) * u + 4)
    D.rectangle(bx, outline=YELLOW, width=9)
    yl = para(mx, top + 130 + h + 30, '36 pages, October 2020. The words "Open Philanthropy", "client" and "donor" stand in it 0 times.', sans(54, 700), w, INK, 68)
    x3 = x2 + 110
    title(top, '3  The answer to the Senate, January 2021', x3)
    bw = W - mx - x3
    y = para(x3, top + 126, "Senator John Cornyn's written question to Avril Haines on the years at WestExec:", sans(54, 400), bw, SEC, 70) + 24
    with Image.open(O / 'build/crops/senate.png') as f:
        sen = f.convert('RGB')
    k = bw / sen.size[0]
    h = round(sen.size[1] * k)
    u = 300 / 72 * k
    s2 = sen.resize((bw, h), Image.LANCZOS)
    from PIL import ImageChops
    mark = Image.new('RGB', s2.size, 'white')
    ImageDraw.Draw(mark).rectangle(((250 - 66) * u, (631.5 - 577) * u, (361 - 66) * u, (647 - 577) * u), fill=YELLOW)
    im.paste(ImageChops.multiply(s2, mark), (x3, y))
    D.rectangle((x3, y, x3 + bw, y + h), outline=HAIR, width=4)
    y += h + 44
    for a1, b1 in (('Open Philanthropy', 'the donor that hired the firm for the report'), ('Avril Haines', 'one of its three authors'), ('Luke Muehlhauser', "handled the contract for the donor, by 2023 also on Anthropic's board, unpaid")):
        D.text((x3, y), a1, font=sans(52, 700), fill=ACCT if a1 == 'Open Philanthropy' else INK)
        y = para(x3 + 560, y, b1, sans(52, 400), bw - 560, INK, 66) + 16
    y += 26
    y = para(x3, y, "Where the report says that its advice comes from:", sans(54, 400), bw, SEC, 70) + 16
    with Image.open(O / 'build/crops/advice.png') as f:
        adv = f.convert('RGB')
    k = bw / adv.size[0]
    h = round(adv.size[1] * k)
    u = 300 / 72 * k
    s2 = adv.resize((bw, h), Image.LANCZOS)
    mark = Image.new('RGB', s2.size, 'white')
    M = ImageDraw.Draw(mark)
    for a1, y1, b1, y2 in ((332, 353.5, 431, 368), (59, 369.5, 273, 384), (387.5, 369.5, 435.5, 384), (59, 385.5, 107.5, 400)):
        M.rectangle(((a1 - 54) * u, (y1 - 351) * u, (b1 - 54) * u, (y2 - 351) * u), fill=YELLOW)
    im.paste(ImageChops.multiply(s2, mark), (x3, y))
    D.rectangle((x3, y, x3 + bw, y + h), outline=HAIR, width=4)
    y += h
    y = max(y, yl) + 30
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
