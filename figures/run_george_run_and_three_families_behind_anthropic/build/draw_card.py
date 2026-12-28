"""Draws CARD.png out of the tables the_gifts, the_first_five, booked_before_gascon_filed and the_order_of_things, the cut of the form in build/form.png and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#cfc9ba'
W, H = 3600, 5200
mx = 110
KICK = 'HOW LOS ANGELES GOT A NEW DISTRICT ATTORNEY, 2019 AND 2020'
HEAD = ('Three families behind Anthropic gave', '$2.5 million to "Run, George, Run."')
SUB = 'The committee wanted George Gascón as district attorney of Los Angeles. Reed Hastings and Cari Tuna were two of its first five givers.'
LABEL = "From the committee's report for 2019, page 4. Five givers gave all of the $125,000 of that year; these are two of them. The yellow is ours."
WORDS = (('What Tuna\'s check was for, in the words of the donor group that recommended it', '"to support local efforts to recruit a reform-minded candidate to run for Los Angeles district attorney"'),
         ('On the same page', '"George Gascón\'s team also reviewed this page prior to publication."'))
ORDER = (('Sept. 17 to 19, 2019', 'five checks of $25,000', 1), ('Sept. 19', 'the first billboards and online ads', 1), ('Oct. 3', 'Gascón resigns in San Francisco', 0),
         ('Oct. 28', 'Gascón files in Los Angeles', 0), ('Nov. 2020', 'Gascón wins with 53.5 percent', 0), ('Nov. 2024', 'Gascón loses with 40.1 percent', 0))
WHERE = (('Reed Hastings', "Anthropic's lead independent director, married to Patty Quillin. A charity fund set up by Hastings was interested in up to $300 million of the shares."),
         ('Cari Tuna', 'Chairs the foundation of Dustin Moskovitz and Tuna. Moskovitz: "Our Anthropic shares are entirely in our foundation - no personal benefit."'),
         ('Kaitlyn Krieger', "In 2015 Kaitlyn and Mike Krieger promised $750,000 for the donor group's work. Later Mike Krieger became Anthropic's chief product officer."))
FOOT = ("An outside committee; Gascón said that the campaign had no connection to the outside givers. On the committee's forms two of the checks stand under Hastings, in the State's file all six under Quillin. George Soros gave $2.25 million, and police unions paid for the other side. Gascón had thought of running for months. "
        "It's all legal, and Anthropic was only founded in 2021. The interest in the shares wasn't binding.")
SOURCES = "Sources: Los Angeles County, forms 5170, 7060, 7061, 7286 and 7077; California's file of big givers; Coefficient Giving's archive file; Anthropic's prospectus of Nov. 2026 and its page of Jan. 13, 2026; Open Philanthropy, April 21, 2015; KQED; LAist; the American Prospect; Bluesky."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def dollars(t):
    return float(t.strip('$').replace(',', ''))


def numbers():
    gifts, five, before, order = (table(n + '.tsv') for n in ('the_gifts', 'the_first_five', 'booked_before_gascon_filed', 'the_order_of_things'))
    of = {}
    for r in gifts:
        of.setdefault(r['family'], []).append((r['day'], int(dollars(r['dollars']))))
    s = {k: sum(v for _, v in x) for k, x in of.items()}
    a = round(sum(dollars(r['dollars']) for r in before), 2)
    b = round(sum(dollars(r['dollars']) for r in before if r['for_or_against'] == 'for George Gascón'), 2)
    if (s, len(five), sum(dollars(r['dollars']) for r in five), a, b, len(order)) != ({'Hastings and Quillin': 2175000, 'Tuna': 170000, 'Krieger': 173500}, 5, 125000, 46738.71, 30043.22, 6):
        raise ValueError('the numbers of the card')
    return of, s


def draw():
    from PIL import Image, ImageDraw, ImageFont
    of, s = numbers()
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

    D.text((mx, 80), KICK, font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    z = 196
    while max(D.textlength(t, font=serif(z)) for t in HEAD) > W - 2 * mx:
        z -= 2
    D.text((mx, 212), HEAD[0], font=serif(z), fill=INK)
    D.text((mx, 212 + round(z * 1.1)), HEAD[1], font=serif(z), fill=ACCT)
    y = para(mx, 212 + round(z * 2.32), SUB, sans(56, 400), W - 2 * mx, SEC, 74)
    # 1 the form
    top = y + 34
    title(top, '1  The first money')
    y = top + 128
    with Image.open(O / 'build' / 'form.png') as f:
        f = f.convert('RGB')
        w = W - 2 * mx
        cut = f.resize((w, round(f.size[1] * w / f.size[0])), Image.LANCZOS)
    im.paste(cut, (mx, y))
    D.rectangle((mx, y, mx + cut.size[0] - 1, y + cut.size[1] - 1), outline=GREY, width=4)
    y = para(mx, y + cut.size[1] + 22, LABEL, sans(46, 400), W - 2 * mx, SEC, 60) + 26
    col = (W - 2 * mx - 120)
    widths = (round(col * .6), col - round(col * .6))
    x, ends = mx, []
    for (a, b), w in zip(WORDS, widths):
        q = para(x, y, a, sans(46, 600), w, MUT, 58) + 8
        ends.append(para(x, q, b, serif(74, 560), w, ACCT, 88))
        x += w + 120
    # 2 the order, 3 the gifts
    top = max(ends) + 36
    half = (W - 2 * mx - 120) // 2
    xr = mx + half + 120
    title(top, '2  First the money, then the candidate', mx, mx + half)
    y = top + 140
    for i, (a, b, hot) in enumerate(ORDER):
        D.ellipse((mx, y + 8, mx + 40, y + 48), fill=ACC if hot else GREY)
        if i < len(ORDER) - 1:
            D.line((mx + 20, y + 52, mx + 20, y + 92), fill=GREY, width=6)
        D.text((mx + 70, y), a, font=sans(46, 700), fill=ACCT if hot else INK)
        D.text((mx + 590, y), b, font=sans(46, 400), fill=ACCT if hot else SEC)
        y += 88
    yl = para(mx, y + 8, 'By October 28 the committee had booked $46,739 in billboards and ads, for Gascón and against the sitting district attorney.', sans(46, 400), half, SEC, 60)
    title(top, '3  What the three families gave', xr, W - mx)
    y = top + 140
    full = W - mx - xr
    for name, shown in (('Hastings and Quillin', 'Reed Hastings and Patty Quillin'), ('Krieger', 'Kaitlyn Krieger'), ('Tuna', 'Cari Tuna')):
        D.text((xr, y), shown, font=sans(50, 700), fill=INK)
        t = f'${s[name]:,}'
        D.text((W - mx - D.textlength(t, font=sans(54, 700)), y - 4), t, font=sans(54, 700), fill=ACCT)
        x = xr
        for _, v in of[name]:
            w = max(16, round(v / 2175000 * (full - 30)))
            D.rectangle((x, y + 72, x + w - 5, y + 132), fill=ACC)
            x += w
        y += 178
    yr = para(xr, y + 2, 'Each block is one check. By September 19, 2020 it was 57 cents of every dollar that the committee had raised.', sans(46, 400), full, SEC, 60)
    # 4 where the three lines go
    top = max(yl, yr) + 36
    title(top, '4  Where the three names lead')
    y = top + 130
    col = (W - 2 * mx - 160) // 3
    ends = []
    for i, (a, b) in enumerate(WHERE):
        x = mx + i * (col + 80)
        D.text((x, y), a, font=sans(54, 700), fill=ACCT)
        ends.append(para(x, y + 74, b, sans(47, 400), col, INK, 62))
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
