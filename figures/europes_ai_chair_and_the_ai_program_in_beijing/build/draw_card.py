"""Draws CARD.png out of the tables the_two_chairs, the_58_groups, the_writing_group and the_posts, the fonts and the crops in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#cfc9ba'
W, H = 3600, 5200
mx = 110
KICK = "SEÁN Ó hÉIGEARTAIGH, UNIVERSITY OF CAMBRIDGE"
HEAD = ("Europe's AI chair has", 'a second chair in Beijing.')
SUB = "One chair is at the panel that advises Brussels on dangerous AI. The other one is at a conference that the head of China's internet censor chairs."
ROWS = (('The body', "Scientific Panel under the EU's AI Act", 'AI Safety and Governance Program of the World Internet Conference'),
        ('The role', 'chair, by October 9, 2026', 'co-lead, by November 2024'),
        ('Who is behind it', 'the European Commission, which appoints the chair', 'the conference, chaired by the head of the Cyberspace Administration of China'),
        ('What it did in the fall of 2026', 'gave questions for OpenAI and Anthropic', 'a report with Huawei and ZTE in it'))
POSTS = (('3lbdxdasjic2e', 'November 20, 2024, from Wuzhen', "\"China isn't 'racing' to acquire AGI, and the US shouldn't either.\""),
         ('3lbdyaqxtns2e', '16 minutes later', '"Wuzhen turns out to be almost absurdly pretty."'),
         ('3lbgfgkbp3c2h', 'The next day', '"The actors presently racing towards AGI are all US-based companies."'),
         ('3lby3ytus3225', 'A week later', '"With the possible exception of DeepSeek"'))
FOOT = ("58 groups: the report's own list, without the two leads and the writing group; the 40 are the ones that sit in China by their names, two universities in Hong Kong and Nokia's Shanghai company among them. They gave content or comments. "
        "Other people from Europe are in the program, too, and Tom David of the EU's panel is in the report. The EU printed the Beijing role in his biography, and then it made him chair. Nothing here says that the role in Beijing is paid. AGI: artificial general intelligence.")
SOURCES = "Sources: World Internet Conference, Frontier AI Safety and Governance 2026, November 3, 2026, and its page on the program; European Commission, biographies, October 9 and November 25, 2026; Regulation 2025/454, Article 5; Cyberspace Administration of China, November 3, 2026; Bluesky."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    groups, writers, posts = (table(n + '.tsv') for n in ('the_58_groups', 'the_writing_group', 'the_posts'))
    cn = [g for g in groups if g['where'].startswith('China')]
    people = {g['group'].split()[0]: int(g['people_named']) for g in groups}
    if (len(groups), len(cn), len(writers), people['Huawei'], people['ZTE']) != (58, 40, 11, 4, 1):
        raise ValueError('the numbers of the card')
    plain = lambda t: ''.join(z for z in t.lower() if z.isalnum())
    for key, _, words in POSTS:
        if not any(p['address'].endswith(key) and plain(words) in plain(p['words']) for p in posts):
            raise ValueError('the words of a post: ' + key)
    return groups


def draw():
    from PIL import Image, ImageChops, ImageDraw, ImageFont
    groups = numbers()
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

    def crop(name, x, y, width, marks=()):
        with Image.open(O / 'build' / 'crops' / (name + '.png')) as f:
            c = f.convert('RGB')
        for box in marks:  # a yellow marker behind the letters, as shares of the cut
            m = Image.new('RGB', c.size, '#ffffff')
            ImageDraw.Draw(m).rectangle([round(q * c.size[i % 2]) for i, q in enumerate(box)], fill='#ffe58a')
            c = ImageChops.multiply(c, m)
        c = c.resize((width, round(c.height * width / c.width)), Image.LANCZOS)
        im.paste(c, (x, y))
        D.rectangle((x - 3, y - 3, x + width + 2, y + c.height + 2), outline=GREY, width=4)
        return y + c.height

    D.text((mx, 80), KICK, font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    z = 236
    while max(D.textlength(t, font=serif(z)) for t in HEAD) > W - 2 * mx:
        z -= 2
    D.text((mx, 200), HEAD[0], font=serif(z), fill=INK)
    D.text((mx, 200 + round(z * 1.08)), HEAD[1], font=serif(z), fill=ACCT)
    y = para(mx, 200 + round(z * 2.28), SUB, sans(54, 400), W - 2 * mx, SEC, 72)
    # 1 the two chairs
    top = y + 34
    title(top, '1  The two chairs')
    y = top + 128
    lab, gap = 560, 40
    cw = (W - 2 * mx - lab - 2 * gap) // 2
    xb, xc = mx + lab + gap, mx + lab + 2 * gap + cw
    for x, t, c in ((xb, 'Brussels', INK), (xc, 'Beijing', ACC)):
        D.rectangle((x, y, x + cw, y + 96), fill=c)
        D.text((x + 28, y + 14), t, font=sans(56, 700), fill='#ffffff')
    y += 122
    for i, (a, b, c) in enumerate(ROWS):
        f, lh = (sans(58, 700), 74) if i == 3 else (sans(50, 500), 64)
        q = max(para(mx, y, a, sans(48, 600), lab, MUT, 62), para(xb + 28, y, b, f, cw - 40, INK, lh), para(xc + 28, y, c, f, cw - 40, ACCT, lh))
        y = q + 18
        D.line((mx, y, W - mx, y), fill=HAIR, width=3)
        y += 20
    # 2 who is in the report
    top = y + 14
    title(top, '2  Who is in the Beijing report: 40 of 58 groups sit in China')
    y0 = top + 136
    left = 1500
    s, g = 84, 14
    order = sorted(groups, key=lambda r: not r['where'].startswith('China'))
    for i, r in enumerate(order):
        x, yy = mx + (i % 15) * (s + g), y0 + (i // 15) * (s + g)
        D.rectangle((x, yy, x + s, yy + s), fill=ACC if r['where'].startswith('China') else GREY)
    y = y0 + 4 * (s + g) + 14
    y = para(mx, y, 'orange: in China   grey: elsewhere', sans(46, 500), left, MUT, 60) + 14
    y = para(mx, y, "Among the 40: Huawei, ZTE, China Mobile, China Telecom, Tencent, Alibaba, and the online companies of China's state television and of the People's Daily.", sans(50, 500), left, INK, 65) + 14
    y = para(mx, y, 'The writing group: 11 people, all at institutions in Beijing.', sans(50, 700), left, ACCT, 65) + 34
    y = crop('eu_biography', mx, y, left, ((0.659, 0.36, 0.99, 0.65), (0.01, 0.665, 0.596, 0.955)))
    y = para(mx, y + 14, "Brussels knew: the EU's own biography of him, page 19", sans(42, 500), left, MUT, 56)
    xr = mx + left + 90
    q = crop('co_leads', xr, y0 + 4, 1790)
    hy = q + 40
    q1 = crop('huawei', xr, hy, 1000)
    q2 = crop('zte', xr + 1060, hy, 730)
    D.text((xr, max(q1, q2) + 14), "The report's own pages I, II and III", font=sans(42, 500), fill=MUT)
    y = max(y, max(q1, q2) + 74)
    # 3 the posts
    top = y + 24
    title(top, '3  On Bluesky in November 2024, before Europe had the panel')
    y = top + 130
    col = (W - 2 * mx - 3 * 70) // 4
    ends = []
    for i, (_, a, b) in enumerate(POSTS):
        x = mx + i * (col + 70)
        D.rectangle((x, y + 4, x + 26, y + 30), fill=ACC)
        D.line((x + 26, y + 17, x + col + 70 if i < 3 else x + col, y + 17), fill=GREY, width=5)
        q = para(x, y + 52, a, sans(44, 600), col, MUT, 56) + 6
        ends.append(para(x, q, b, serif(60, 560), col, ACCT if i in (0, 3) else INK, 72))
    y = max(ends) + 34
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
