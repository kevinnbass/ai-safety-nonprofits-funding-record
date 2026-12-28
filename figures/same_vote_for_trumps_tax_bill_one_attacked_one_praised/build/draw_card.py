"""Draws CARD.png out of the tables, the pictures of the ads and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0'
BLUE, RED = '#1f5fa8', '#9a3e20'
W, H = 3600, 4500
mx, gap = 110, 80
CW = (W - 2 * mx - gap) // 2
HEAD = ("Same vote for Trump's tax bill.", 'One attacked, one praised.')
SUB = 'Both ads ran in 2026, from super PACs of one political group. It wants rules for AI.'
FOOT = ("The Maloy ad doesn't say which tax cuts it means, and it ran months before the Evans ad. Other groups have a super PAC for each party, too. Eight other films of the group do speak of AI, seven of them for Alex Bores. "
        'Most of the money in both super PACs came from Public First Action. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. '
        "It says that its money can't be used to influence elections. No filing says whose money paid for the ads.")
SOURCES = "Sources: the ads in Google's library; House roll calls 145 and 190 of 2025; the super PACs' FEC reports to Nov. 23, 2026; Anthropic, Feb. 12 and July 21, 2026."
MONTHS = 'Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.'.split()
# picture: the part of it that is shown (left, top, right, bottom, of 1280 by 720); without black edges
CUT = {'evans_tax_breaks.jpg': (0, 110, 1280, 611), 'maloy_tax_cuts.jpg': (0, 24, 1280, 525), 'foushee_giveaways.jpg': (170, 120, 1170, 670), 'delacruz_cut_taxes.jpg': (22, 108, 972, 630), 'allred_agenda.jpg': (170, 90, 1090, 630),
       'mealer_agenda.jpg': (60, 40, 1160, 700), 'foushee_ice.jpg': (110, 80, 1170, 663), 'mealer_border_patrol.jpg': (180, 60, 1260, 710), 'bores_sanders.jpg': (20, 30, 1250, 706), 'maloy_endorsed.jpg': (40, 0, 1240, 640)}
TOPIC = {'2': 'Taxes', '3': "Trump's agenda", '4': 'ICE and the border', '5': 'Whose word counts'}
QUOTE = {'foushee_giveaways.jpg': "\u201cfighting Trump\u2019s giveaways to billionaires\u201d", 'delacruz_cut_taxes.jpg': '\u201ccut taxes and regulations\u201d',
         'allred_agenda.jpg': "\u201cone of the strongest voices against Trump\u2019s deportation agenda\u201d", 'mealer_agenda.jpg': "\u201cAlex will drive Trump\u2019s agenda\u201d",
         'foushee_ice.jpg': '\u201cleading the fight to hold ICE accountable\u201d', 'mealer_border_patrol.jpg': '\u201cBorder Patrol backs Alex Mealer\u201d',
         'bores_sanders.jpg': '\u201cthe movement founded by Bernie Sanders, says vote for Alex Bores\u201d', 'maloy_endorsed.jpg': '\u201cPresident Trump gave Celeste his complete and total endorsement\u201d',
         'evans_tax_breaks.jpg': '\u201cBillionaires and big corporations got tax breaks.\u201d', 'maloy_tax_cuts.jpg': '\u201cShe delivered tax cuts for working families.\u201d'}


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def days(r):
    a, b = (tuple(map(int, r[k].split('-'))) for k in ('first_day_on_google', 'last_day_on_google'))
    if a[1] == b[1]:
        return f'{MONTHS[a[1] - 1]} {a[2]} to {b[2]}'
    return f'{MONTHS[a[1] - 1]} {a[2]} to {MONTHS[b[1] - 1]} {b[2]}'


def numbers():
    """what the card says must stand in the tables"""
    A, V, M = table('the_ten_ads.tsv'), table('the_two_votes.tsv'), {r['candidate']: r for r in table('the_money.tsv')}
    plain = lambda t: t.replace('\u2019', "'").strip('\u201c\u201d')
    if len(A) != 10 or any(plain(QUOTE[r['picture']]) not in r['words_spoken'].replace('border patrol', 'Border Patrol') for r in A):
        raise ValueError('the words of an ad')
    if [(v['yes'], v['no']) for v in V] != [('215', '214'), ('218', '214')] or any(v[k] not in ('Yea', 'Aye') for v in V for k in ('gabe_evans', 'celeste_maloy')):
        raise ValueError('the votes')
    if (M['Gabe Evans']['dollars'], M['Celeste Maloy']['dollars'], M['Gabe Evans']['in_november'], M['Celeste Maloy']['in_november']) != ('$599,445', '$998,739', 'lost', 'won'):
        raise ValueError('the money')
    return A, M


def draw():
    from PIL import Image, ImageDraw, ImageFont
    A, M = numbers()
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

    def picture(name, x, y, w, h, cut=None):
        with Image.open(O / 'build' / 'stills' / name) as f:
            p = f.convert('RGB').crop(cut or CUT[name])
        k = max(w / p.size[0], h / p.size[1])
        p = p.resize((round(p.size[0] * k), round(p.size[1] * k)), Image.LANCZOS)
        a, b = (p.size[0] - w) // 2, (p.size[1] - h) // 2
        im.paste(p.crop((a, b, a + w, b + h)), (x, y))

    X = (mx, mx + CW + gap)
    s = 218
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    y = 74
    for t, c in zip(HEAD, (INK, RED)):
        D.text((mx, y), t, font=serif(s), fill=c)
        y += round(s * 1.08)
    y += 18
    D.text((mx, y), SUB, font=sans(70, 500), fill=SEC)
    y += 142

    # the two columns
    for x, c, n, w in ((X[0], BLUE, 'Jobs and Democracy PAC', 'for the Democratic side'), (X[1], RED, 'Defending Our Values PAC', 'for the Republican side')):
        D.rectangle((x, y, x + CW, y + 14), fill=c)
        D.text((x, y + 36), n, font=sans(80, 700), fill=c)
        D.text((x + CW, y + 64), w, font=sans(50, 500), fill=MUT, anchor='ra')
    y += 160

    # the pair on top
    P = {p: [r for r in A if r['pair'] == p] for p in '12345'}
    h = 650
    for x, c, r in zip(X, (BLUE, RED), P['1']):
        picture(r['picture'], x, y, CW, h)
        z = para(x, y + h + 26, QUOTE[r['picture']], serif(92, 620), CW, INK, 100)
        m = M[r['candidate']]
        who = f"{'Against' if r['for_or_against'] == 'against' else 'For'} {r['candidate']}, Republican, {r['state']}"
        D.text((x, z + 14), who, font=sans(58, 600), fill=c)
        D.text((x + D.textlength(who, font=sans(58, 600)) + 26, z + 22), days(r), font=sans(48, 500), fill=MUT)
        D.text((x, z + 88), f"{m['dollars']} {'of ads' if r['for_or_against'] == 'against' else 'of ads and mailers'}. {r['candidate'].split()[-1]} {m['in_november']}.", font=sans(58, 500), fill=SEC)
    y = z + 88 + 110

    # the votes
    bh = 334
    D.rectangle((mx, y, W - mx, y + bh), fill='#ffffff', outline=HAIR, width=4)
    D.text((mx + 40, y + 34), 'The ad against Evans names two votes in small print:', font=sans(54, 500), fill=SEC)
    cut = (386, 646, 896, 696)
    k = 2.6
    picture('evans_roll_calls.jpg', mx + 40, y + 116, round((cut[2] - cut[0]) * k), round((cut[3] - cut[1]) * k), cut)
    D.text((mx + 40, y + 254), "Trump's tax bill in the House, May 22 and July 3, 2025", font=sans(50, 500), fill=MUT)
    vx = X[1] + 60
    for i, n in enumerate(('Evans', 'Maloy')):
        yy = y + 30 + i * 138
        D.text((vx, yy), n, font=serif(108), fill=INK)
        D.text((vx + 420, yy), 'yes and yes', font=serif(108), fill=RED)
    y += bh + 44

    # four more pairs
    D.text((mx, y), 'Four more pairs. None of these ten ads says AI.', font=serif(116), fill=INK)
    y += 152
    pw, ph = 520, 286
    for p in '2345':
        D.line((mx, y, W - mx, y), fill=HAIR, width=4)
        D.text((mx, y + 18), TOPIC[p], font=sans(50, 700), fill=MUT)
        y += 84
        for x, c, r in zip(X, (BLUE, RED), P[p]):
            picture(r['picture'], x, y, pw, ph)
            z = para(x + pw + 40, y - 14, QUOTE[r['picture']], serif(72, 620), CW - pw - 40, INK, 76)
            if z > y + ph - 50:
                raise ValueError('a quotation is too long: ' + r['picture'])
            D.text((x + pw + 40, y + ph - 50), f"{r['candidate']}, {r['state']}", font=sans(46, 600), fill=c)
            nw = D.textlength(f"{r['candidate']}, {r['state']}", font=sans(46, 600))
            D.text((x + pw + 40 + nw + 24, y + ph - 48), days(r), font=sans(44, 500), fill=MUT)
        y += ph + 30
    y += 6
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 28, FOOT, sans(48, 500), W - 2 * mx, SEC, 61) + 8
    y = para(mx, y, SOURCES, sans(42, 400), W - 2 * mx, MUT, 54)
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
