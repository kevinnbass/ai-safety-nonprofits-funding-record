"""Draws CARD.png out of the_155 in ../tables and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#cfc9ba'
YELLOW = '#ffe27a'
W, H = 3600, 4700
mx = 110
KICK = "WHO PAYS FOR AMERICA'S SUPER PACS?"
HEAD = ("AI safety's super PACs: 85% dark money.", 'The typical super PAC: 7%.')
SUB = "Dark money: it comes from a nonprofit that doesn't have to name its givers. January 2025 to November 2026."
SAYS = '"Public First Action doesn\'t disclose its donors"'
ANTH = ('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.', "It says that its money can't be used to influence elections.", "That is Anthropic's word. No report shows how its money was used, or whose money Public First Action passed on.")
THREE = "Up to Nov. 23, 2026. Public First passed $4,599,000 on to the other two, so the three rows add up to more than the last. An ad firm's refund of $1,037,128 is out."
FOOT = ("What is fair: it's legal, and both parties do it. Of the 21 networks at 60% or more 13 are on the Democratic side and 5 on the Republican. The 85% is a share of what the super PACs took in, and not of "
        "what the nonprofit spends. Leading the Future's own nonprofit doesn't name its givers either. 5.4% of all the money couldn't be classified. Unions aren't counted as dark money, trade and "
        "environmental groups are. Which super PACs belong together is our own reading. Among the 43 with $20 million or more the one in the middle has 24%. Of all the dollars 26% are dark money. "
        "32 networks that live on another committee's money aren't in it.")
SOURCES = "Sources: the networks' reports to the Federal Election Commission up to Nov. 23, 2026; ABC News, Apr. 2, 2026; Anthropic."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    import statistics
    r = table('the_155.tsv')
    p = {x['network']: x for x in r}
    us, them = p['Public First'], p['Leading the Future']
    big = sorted((x for x in r if int(x['money_from_outside']) >= 20000000), key=lambda x: -float(x['its_share']))
    hi = [x for x in r if float(x['share']) >= 60]
    d = dict(all=r, us=float(us['share']), them=float(them['share']), median=statistics.median(float(x['share']) for x in r), big=big, mid_big=statistics.median(float(x['share']) for x in big), dollars=round(sum(int(x['from_nonprofits_without_names']) for x in r) / sum(int(x['money_from_outside']) for x in r) * 100, 1), high=(len(hi), sum(x['side'] == 'Democratic' for x in hi), sum(x['side'] == 'Republican' for x in hi)))
    if (len(r), d['us'], d['them'], d['median'], len(big), [x['network'] for x in big].index('Public First'), d['high'], d['mid_big'], d['dollars']) != (155, 84.6, 5.0, 7.3, 43, 2, (21, 13, 5), 24.4, 26.3):
        raise ValueError(('the numbers of the card', len(r), d['us'], d['them'], d['median'], len(big), d['high']))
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
    D.text((mx, 650), SUB, font=sans(60, 400), fill=SEC)
    # ---- panel 1: all 155 as dots
    top = 790
    title(top, '1  155 networks of super PACs with $5 million or more, by share of dark money')
    r = d['all']
    n, base = 20, 1890
    cw = (W - 2 * mx) / n
    per, sp, rad = 4, 40, 17
    bins = {}
    for x in r:
        bins.setdefault(min(n - 1, int(float(x['share']) // 5)), []).append(x)
    first = {}
    for b, xs in bins.items():
        xs = sorted(xs, key=lambda x: ({'Leading the Future': 0, 'Public First': 2}.get(x['network'], 1), x['network']))
        for q, x in enumerate(xs):
            cx = mx + b * cw + 14 + rad + (q % per) * sp
            cy = base - 14 - rad - (q // per) * sp
            c = ACC if x['network'] == 'Public First' else INK if x['network'] == 'Leading the Future' else GREY
            rr = rad + 6 if x['network'] in ('Public First', 'Leading the Future') else rad
            D.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=c)
            first[x['network']] = (cx, cy)
    D.line((mx, base, W - mx, base), fill=INK, width=4)
    for q in range(0, 101, 20):
        t = f'{q}%'
        f = sans(50, 600)
        x = mx + q / 100 * (W - 2 * mx)
        D.line((x, base, x, base + 16), fill=INK, width=4)
        D.text((min(max(x - D.textlength(t, font=f) / 2, mx), W - mx - D.textlength(t, font=f)), base + 24), t, font=f, fill=SEC)

    cx = first['Public First'][0]
    f = serif(150)
    D.text((cx - 440, 1330), f"{d['us']:.0f}%", font=f, fill=ACCT)
    para(cx - 440, 1500, 'Public First, the biggest super PACs of the AI safety side', sans(54, 700), 900, INK, 64)
    D.line((cx, 1640, cx, first['Public First'][1] - 28), fill=ACCT, width=6)
    hx = mx + 640
    D.text((hx, 960), f"{d['median']:.0f}%", font=f, fill=INK)
    para(hx + D.textlength(f"{d['median']:.0f}%", font=f) + 40, 1000, 'the one in the middle: half of the 155 have less dark money, half have more', sans(54, 700), 1000, INK, 64)
    lx, ly = first['Leading the Future']
    D.text((hx, 1330), f"{d['them']:.0f}%", font=f, fill=INK)
    para(hx, 1500, "Leading the Future, the AI industry's super PAC", sans(54, 700), 900, INK, 64)
    D.line((lx, ly - 28, lx, 1420), fill=INK, width=6)
    D.line((lx, 1420, hx - 30, 1420), fill=INK, width=6)
    # ---- panel 2: the three super PACs of Public First, one by one
    top = 2010
    title(top, "2  Public First's three super PACs, and what came from Public First Action")
    three = table('the_three_super_pacs.tsv')
    usd = lambda v: f'${float(v):,.0f}'
    col = (1960, 2440, 3010, W - mx - 24)
    y = top + 128
    for x, t in zip(col, ('Money in', 'Money out', 'From Public First Action', 'Dark money')):
        f = sans(48, 600)
        D.text((x - D.textlength(t, font=f), y), t, font=f, fill=ACCT if t == 'Dark money' else MUT)
    y += 76
    for q, z in enumerate(three):
        last = q == len(three) - 1
        D.line((mx, y, W - mx, y), fill=INK if last else HAIR, width=5 if last else 4)
        if last:
            D.rectangle((mx, y + 3, W - mx, y + 100), fill='#ebe7dc')
        f = sans(54, 700)
        D.text((mx + 16, y + 18), z['super_pac'], font=f, fill=INK)
        D.text((mx + 16 + D.textlength(z['super_pac'], font=f) + 24, y + 22), z['what_for'], font=sans(48, 400), fill=SEC)
        for x, t, w in zip(col, (usd(z['money_in']), usd(z['money_out']), usd(z['from_Public_First_Action']), z['share'] + '%'), (700 if last else 400, 700 if last else 400, 700, 700)):
            f = sans(62 if x == col[3] else 54, w)
            D.text((x - D.textlength(t, font=f), y + (13 if x == col[3] else 18)), t, font=f, fill=ACCT if x in col[2:] else INK)
        y += 100
    D.line((mx, y, W - mx, y), fill=HAIR, width=4)
    y = para(mx, y + 20, THREE, sans(46, 400), W - 2 * mx, MUT, 59)
    # ---- panel 3: the big ones
    top = round(y) + 40
    x2 = mx + 1960
    title(top, '3  Who lives on one single nonprofit?', mx, x2)
    D.text((mx, top + 116), f"The {len(d['big'])} networks with $20 million or more, share from the largest one", font=sans(50, 400), fill=SEC)
    y = top + 210
    show = d['big'][:6] + [next(x for x in d['big'] if x['network'] == z) for z in ('Senate Majority PAC', 'Senate Leadership Fund', 'Leading the Future')]
    nice = {'National Association of Realtors Congressional Fund': 'The realtors', 'Senate Majority PAC': 'Senate Majority PAC (D)', 'Senate Leadership Fund': 'Senate Leadership Fund (R)', 'LCV Victory Fund': 'League of Conservation Voters'}
    lab, wid = 760, 900
    for q, x in enumerate(show):
        us = x['network'] == 'Public First'
        if q == 6:
            D.text((mx, y - 6), '...', font=sans(50, 700), fill=MUT)
            y += 56
        D.text((mx, y + 4), nice.get(x['network'], x['network']), font=sans(50, 700 if us else 400), fill=ACCT if us else INK)
        v = float(x['its_share'])
        D.rectangle((mx + lab, y, mx + lab + max(4, v / 100 * wid), y + 62), fill=ACC if us else INK if x['network'] == 'Leading the Future' else GREY)
        D.text((mx + lab + v / 100 * wid + 20, y + 4), f'{v:.1f}%' if 99.5 <= v < 100 else f'{v:.0f}%', font=sans(50, 700), fill=ACCT if us else INK)
        y += 86
    y2 = y
    # ---- panel 4: so who paid
    x3 = x2 + 110
    title(top, '4  So who paid?', x3)
    bw = W - mx - x3
    y = top + 130

    def box(y, a, b, fill, ink, h=170):
        D.rectangle((x3, y, x3 + bw, y + h), fill=fill)
        D.text((x3 + 34, y + 22), a, font=sans(56, 700), fill=ink)
        D.text((x3 + 34, y + 94), b, font=sans(48, 400), fill=ink)
        return y + h

    def arrow(y):
        x = x3 + 90
        D.line((x, y + 8, x, y + 58), fill=INK, width=8)
        D.polygon((x - 24, y + 46, x + 24, y + 46, x, y + 82), fill=INK)
        return y + 92

    y = arrow(box(y, "Public First's super PACs", 'have to print who gave: 85% Public First Action', '#ebe7dc', INK))
    y = box(y, 'Public First Action, a nonprofit', "doesn't have to. Its spokesperson to ABC News:", ACC, 'white')
    f = serif(80, 600)
    y += 26
    for line in wrap(SAYS, f, bw - 20):
        D.rectangle((x3 - 6, y + 4, x3 + D.textlength(line, font=f) + 6, y + 88), fill=YELLOW)
        D.text((x3, y), line, font=f, fill=INK)
        y += 94
    y += 22
    y = para(x3, y, ANTH[0] + ' ' + ANTH[1], sans(48, 400), bw, INK, 61) + 8
    y = para(x3, y, ANTH[2], sans(48, 700), bw, ACCT, 61)
    # ---- the foot
    y = max(y, y2) + 30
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
