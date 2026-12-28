"""Draws CARD.png out of the tables the_12_awards, the_list_then_and_now and the_ai_lobby_2025 and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#cfc9ba'
YELLOW = '#ffe27a'
W, H = 3600, 4600
mx = 110
KICK = "DUSTIN MOSKOVITZ'S DONOR GROUP: OPEN PHILANTHROPY, TODAY COEFFICIENT GIVING"
HEAD = ("AI safety's biggest donor awarded", "a BLM co-founder's groups $5,773,000.")
SUB = '12 awards to five groups that Patrisse Cullors, a co-founder of Black Lives Matter, had founded, co-founded or led.'
MONTH = dict(zip(('01', '02', '04', '05', '06', '07', '08', '09', '10', '12'), ('Jan.', 'Feb.', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Dec.')))
WORDS = (('The donor, June 2017, on the fight against two new jails in Los Angeles', '"there is some indication that an organized campaign could permanently defeat the project"'),
         ('The donor\'s program head, Washington Post, March 16, 2021; the next sentence is about Cullors', '"To see what\'s possible when organizers are properly resourced, look to Los Angeles."'),
         ('Dustin Moskovitz, Bluesky, May 1, 2026', '"When we do local work elsewhere, which we do, people consider that interference."'))
FOOT = ("Awarded isn't always paid; the $2,341,000 for the ballot measure stands in the tax returns. We found no award to the Black Lives Matter foundation itself. The awards were on the donor's own pages, and the old file is still linked there; criminal justice is no fund of the donor anymore. The last one was made five months before Anthropic's first big round, "
        "in which Moskovitz took part. The same program awarded $993,000 to the foundation of the American Conservative Union. In 2021 it became a body of its own. Moskovitz: \"Our Anthropic shares are entirely in our foundation - no personal benefit.\"")
SOURCES = "Sources: Coefficient Giving's archive file and its list of Dec. 23, 2026; tax returns for 2018 to 2020 and 2025; Los Angeles County, March 3, 2020; the Washington Post; Bluesky."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def dollars(t):
    return int(t.strip('$').replace(',', ''))


def numbers():
    awards, then, lobby = table('the_12_awards.tsv'), table('the_list_then_and_now.tsv'), table('the_ai_lobby_2025.tsv')
    v = [dollars(r['dollars']) for r in awards]
    share = dollars(lobby[1]['dollars']) / dollars(lobby[0]['dollars'])
    if (len(v), sum(v), len({r['group'] for r in awards}), sum(dollars(r['dollars']) for r in awards if r['group'] == 'Reform L.A. Jails'), then[0]['old_file'], then[0]['on_the_list_of_december_23_2026'], int(share * 100)) != (12, 5773000, 5, 2341000, '397', '0', 96):
        raise ValueError('the numbers of the card')
    return awards, then, share


def draw():
    from PIL import Image, ImageDraw, ImageFont
    awards, then, share = numbers()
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

    def marked(x, y, t, f, width, lh, h):
        for line in wrap(t, f, width):
            D.rectangle((x - 6, y + 4, x + D.textlength(line, font=f) + 6, y + h), fill=YELLOW)
            D.text((x, y), line, font=f, fill=INK)
            y += lh
        return y

    def box(x, y, x2, y2, a, b, fill, ink, size=60):
        D.rectangle((x, y, x2, y2), fill=fill)
        yy = para(x + 34, y + 24, a, sans(size, 700), x2 - x - 60, ink, size + 14) + 6
        para(x + 34, yy, b, sans(50, 400), x2 - x - 60, ink, 62)

    def arrow(pts, fill):
        D.line(pts, fill=fill, width=10, joint='curve')
        (xa, ya), (xb, yb) = pts[-2], pts[-1]
        s = 26
        if xa == xb:
            q = 1 if yb > ya else -1
            D.polygon((xb - s, yb - q * 6, xb + s, yb - q * 6, xb, yb + q * 38), fill=fill)
        else:
            q = 1 if xb > xa else -1
            D.polygon((xb - q * 6, yb - s, xb - q * 6, yb + s, xb + q * 38, yb), fill=fill)

    D.text((mx, 80), KICK, font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    s = 172
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    D.text((mx, 212), HEAD[0], font=serif(s), fill=ACCT)
    D.text((mx, 212 + round(s * 1.1)), HEAD[1], font=serif(s), fill=INK)
    para(mx, 640, SUB, sans(56, 400), W - 2 * mx, SEC, 74)
    top = 780
    title(top, '1  The 12 awards')
    y = top + 128
    xg, xf, xm = mx + 250, mx + 960, mx + 2330
    full = W - mx - xm - 330
    for r in awards:
        yy, mo = r['day'].split('-')
        v = dollars(r['dollars'])
        D.text((mx, y), MONTH[mo] + ' ' + yy, font=sans(46, 400), fill=SEC)
        D.text((xg + 60, y - 3), r['group'], font=sans(50, 700), fill=INK)
        D.text((xf + 60, y), r['for'], font=sans(46, 400), fill=SEC)
        hot = r['group'] == 'Reform L.A. Jails'
        w = max(8, round(v / 1700000 * full))
        D.rectangle((xm, y + 4, xm + w, y + 52), fill=ACC if hot else GREY)
        D.text((xm + w + 18, y - 2), r['dollars'], font=sans(48, 700), fill=ACCT if hot else INK)
        y += 80
    y = para(mx, y + 6, 'Orange: $2,341,000 for the ballot measure on the jails and the sheriff of Los Angeles. It passed on March 3, 2020, with 73 percent.', sans(50, 600), W - 2 * mx, ACCT, 64)
    top = y + 30
    half = (W - 2 * mx - 100) // 2
    xr = mx + half + 100
    title(top, "2  Criminal justice on the donor's list", mx, mx + half)
    y = top + 130
    for lab, val, c in (('in the old file', int(then[0]['old_file']), GREY), ('on the list today', 0, ACC)):
        D.text((mx, y), lab, font=sans(48, 400), fill=SEC)
        w = round(val / 397 * (half - 760))
        if w:
            D.rectangle((mx + 440, y, mx + 440 + w, y + 58), fill=c)
        D.text((mx + 440 + w + (18 if w else 0), y - 2), f'{val} awards', font=sans(52, 700), fill=INK if w else ACCT)
        y += 88
    yl = para(mx, y + 6, 'Together $207,244,453. Of 2,316 other awards in that file 1,984 are on the list.', sans(46, 400), half, SEC, 60)
    title(top, '3  The same donor and AI, 2025', xr, W - mx)
    y = top + 130
    w = W - mx - xr
    D.rectangle((xr, y, xr + w, y + 90), fill=GREY)
    D.rectangle((xr, y, xr + round(w * share), y + 90), fill=ACC)
    D.text((xr + 24, y + 10), '96 cents of every dollar', font=sans(56, 700), fill='#ffffff')
    yr = para(xr, y + 112, "in gifts to Americans for Responsible Innovation, Brad Carson's AI lobby, came from the donor's action fund, at least.", sans(46, 400), w, SEC, 60)
    top = max(yl, yr) + 34
    title(top, '4  In their own words')
    y = top + 122
    col = (W - 2 * mx - 160) // 3
    ends = []
    for i, (a, b) in enumerate(WORDS):
        x = mx + i * (col + 80)
        q = para(x, y, a, sans(44, 600), col, MUT, 56) + 10
        ends.append(para(x, q, b, serif(64, 560), col, INK if i != 1 else ACCT, 78))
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
