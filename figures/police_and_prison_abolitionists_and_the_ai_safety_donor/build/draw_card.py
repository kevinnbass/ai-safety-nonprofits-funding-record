"""Draws CARD.png out of the tables, the photographed passage and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5200
mx = 110
KICK = 'OPEN PHILANTHROPY, NOW COEFFICIENT GIVING: ITS AWARDS FOR JUSTICE REFORM, 2016 TO 2021'
HEAD = ('$12.7 million to police or prison abolitionists', "from AI safety's biggest donor.")
FOOT = ('No award page says that the money was for abolishing the police. The words shown for at least four of the eight groups are later than their last award. The program had $207 million in awards, and a conservative foundation had almost $1 million of it. '
        'The program left the donor in 2021, and Project NIA closed in 2023. An award is not a payment.')
SOURCES = "Sources: Coefficient Giving's archive of its old award pages; the groups' own pages, June 28, 2018, September 21, 2022, December 5, 2026, and four read on December 28, 2026; Mariame Kaba and Andrea J. Ritchie in The Nation, September 2, 2022."
MONTHS = 'January February March April May June July August September October November December'.split()
ROWS = (('National Council for Incarcerated and Formerly Incarcerated Women and Girls', 'national_council.png'), ('Dignity and Power Now', 'dignity.png'), ('Community Justice Exchange', 'exchange.png'), ('Project NIA', 'kaba.png'), ('Grassroots Leadership', 'grassroots.png'), ('HEARD', 'heard.png'), ('Texas Organizing Project', 'texas.png'), ('Mijente', 'mijente.png'))
SAY = {'National Council for Incarcerated and Formerly Incarcerated Women and Girls': 'National Council, for women in and out of prison', 'Project NIA': 'Project NIA, for the work of Mariame Kaba', 'HEARD': 'HEARD, for deaf and disabled prisoners'}


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def groups():
    v = lambda t: int(t.strip('$').replace(',', ''))
    return {r['group']: (v(r['dollars']), r['would_abolish'], r['first_award'].split()[1], r['last_award'].split()[1]) for r in table('the_eight_groups.tsv')}


def numbers():
    G = groups()
    if [n for n, _ in ROWS] != list(G) or sum(g[0] for g in G.values() if g[1] == 'police or prisons') != 12688000 or sum(g[0] for g in G.values() if g[1] == 'ICE') != 7579900:
        raise ValueError('the groups')


def draw():
    from PIL import Image, ImageDraw, ImageFont
    numbers()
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

    D.text((mx, 80), KICK, font=sans(56, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    s = 226
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    D.text((mx, 212), HEAD[0], font=serif(s), fill=INK)
    y = 212 + round(s * 1.14)
    D.text((mx, y), HEAD[1], font=serif(s), fill=ACCT)
    y += round(s * 1.14) + 74

    full = W - 2 * mx

    G = groups()
    left, k = 1240, .95

    def row(y, name, crop):
        d, _, a, b = G[name]
        with Image.open(O / 'build' / 'crops' / crop) as f:
            p = f.convert('RGB')
        p = p.resize((round(p.size[0] * k), round(p.size[1] * k)), Image.LANCZOS)
        h = max(p.size[1] + 48, 246)
        D.rectangle((mx + left, y, W - mx, y + h), fill='#ffffff', outline=HAIR, width=4)
        im.paste(p, (mx + left + 34, y + (h - p.size[1]) // 2))
        for i, line in enumerate(wrap(SAY.get(name, name), sans(50, 600), left - 50)[:1]):
            D.text((mx, y - 6), line, font=sans(50, 600), fill=INK)
        amount = f'${d / 10 ** 6:.2f}'.rstrip('0').rstrip('.') + ' million' if d >= 10 ** 6 else f'${d:,}'
        if name == 'Texas Organizing Project':
            amount = '$6.7 million'
        if name == 'Dignity and Power Now':
            amount = '$2.8 million'
        D.text((mx, y + 70), amount, font=serif(92), fill=ACCT)
        w = D.textlength(amount, font=serif(92))
        D.text((mx + w + 30, y + 112), f'{a} to {b}', font=sans(46, 600), fill=MUT)
        D.rectangle((mx, y + 204, mx + (left - 90) * d / 6719900, y + 234), fill=ACC)
        return y + h + 34

    title(y, '1  Six would abolish the police or prisons. $12.7 million from 2016 to 2021, and their words')
    y += 140
    for name, crop in ROWS[:6]:
        y = row(y, name, crop)
    y += 20
    title(y, '2  Two would abolish ICE. Another $7.6 million')
    y += 140
    for name, crop in ROWS[6:]:
        y = row(y, name, crop)
    y += 20
    title(y, "3  What the donor's own award pages say")
    y += 136
    gap = 70
    cw = (full - gap) // 2
    ends = []
    for i, (h0, q) in enumerate((('On the National Council, seven times:', '\u201cfocused on ending the incarceration of women and girls\u201d'), ('On HEARD, October 2020, one item of its plans:', '\u201cmake police and prison abolition events more accessible to deaf and disabled people\u201d'))):
        x = mx + i * (cw + gap)
        D.text((x, y), h0, font=sans(50, 600), fill=SEC)
        ends.append(para(x, y + 74, q, serif(76, 560), cw, ACCT, 92))
    y = max(ends) + 50
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 28, FOOT, sans(48, 400), W - 2 * mx, MUT, 62) + 8
    y = para(mx, y, SOURCES, sans(48, 600), W - 2 * mx, SEC, 62)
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
