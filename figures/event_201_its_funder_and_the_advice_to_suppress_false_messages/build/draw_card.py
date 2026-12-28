"""Draws CARD.png out of the tables, the photographed passage and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5200
mx = 110
KICK = 'A PANDEMIC EXERCISE OF OCTOBER 2019, ITS FUNDER AND ITS ADVICE'
HEAD = ('The donor paying to slow AI', 'helped pay for Event 201.')
FOOT = ('The center says that the exercise \u201cwas not a prediction\u201d. The advice is by the three hosts, not by the donor. No paper says that it led to Facebook\'s rule, and Facebook named the World Health Organization and others. '
        'What the donor paid for the exercise isn\'t printed, and its page on the award of September 2019 doesn\'t mention it. The $20.2M is the sum since an update in July 2022. An award is not a payment.')
SOURCES = 'Sources: Johns Hopkins Center for Health Security, pages of October 19, 2019, and January 22 and 24, 2020; Coefficient Giving, its list of grants and the archive of its older pages; Dustin Moskovitz on Bluesky, April 27, 2026; Facebook, February 8 and May 26, 2021; the White House, May 26, 2021.'
MONTHS = 'January February March April May June July August September October November December'.split()


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def awards():
    v = lambda t: int(t.strip('$').replace(',', ''))
    return [(int(r['month'].split()[1]) + MONTHS.index(r['month'].split()[0]) / 12, v(r['dollars']), r['month']) for r in table('the_awards.tsv')]


def numbers():
    A = awards()
    if len(A) != 15 or sum(d for _, d, _ in A) != 67003407 or [m for _, d, m in A if d >= 10 ** 7] != ['January 2017', 'September 2019', 'March 2023'] or max(d for _, d, _ in A) != 20192755:
        raise ValueError('the awards')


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

    def mid(x, y, t, f, fill):
        D.text((x - D.textlength(t, font=f) / 2, y), t, font=f, fill=fill)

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

    def photo(x, y, name, w):
        with Image.open(O / 'build' / 'crops' / name) as f:
            p = f.convert('RGB')
        p = p.resize((round(w - 60), round((w - 60) * p.size[1] / p.size[0])), Image.LANCZOS)
        D.rectangle((x, y, x + w, y + p.size[1] + 60), fill=p.getpixel((2, p.size[1] - 3)), outline=HAIR, width=4)
        im.paste(p, (x + 30, y + 30))
        return y + p.size[1] + 60

    # panel 1: the funder
    title(y, '1  Who paid: the last line of the exercise\'s own page, October 2019')
    y = photo(mx, y + 134, 'funder.png', full) + 34
    y = para(mx, y, 'That group is Coefficient Giving today. Its main funders are Facebook co-founder Dustin Moskovitz and Cari Tuna. Moskovitz in April 2026: \u201cwe heavily fund the organizations working to regulate and mitigate AI and slow it down\u201d.', sans(56, 600), full, SEC, 74) + 44

    # panel 2: the awards
    title(y, '2  What the donor has awarded the center that ran it: 15 times, $67 million in all')
    y += 150
    A = awards()
    base, top, gap = y + 560, 440, 90
    slot = (full - gap) / 15
    for i, (t, d, m) in enumerate(A):
        cx = mx + (i + .5) * slot + (gap if t >= 2019.75 else 0)
        z = base - max(top * d / 20192755, 7)
        D.rectangle((cx - 78, z, cx + 78, base), fill=ACCT if t < 2019.75 else ACC)
        mid(cx, z - 72, f'${d / 10 ** 6:.1f}'.replace('.0', '') + 'M' if d >= 10 ** 6 else f'${d / 1000:.0f}K', sans(56, 700), INK)
        mid(cx, base + 18, m[:3], sans(48, 600), MUT)
        mid(cx, base + 76, m.split()[1], sans(48, 600), MUT)
    e = mx + 4 * slot + gap / 2
    D.line((mx, base, e - 20, base), fill=GREY, width=5)
    D.line((e + 20, base, W - mx, base), fill=GREY, width=5)
    D.line((e, base - 520, e, base + 130), fill=INK, width=9)
    D.text((e + 34, base - 526), 'Event 201', font=sans(66, 700), fill=INK)
    D.text((e + 34, base - 444), 'October 18, 2019', font=sans(52, 600), fill=SEC)
    y = base + 184

    # panel 3: the advice
    title(y, '3  What the three hosts advised: the last of seven recommendations')
    y = photo(mx, y + 134, 'advice.png', full) + 60

    # panel 4: Facebook
    title(y, '4  What Facebook did in 2021')
    y += 130
    gap = 80
    cw = (full - gap) // 2
    D.text((mx, y), 'February 8', font=sans(60, 700), fill=ACCT)
    D.text((mx + cw + gap, y), 'May 26', font=sans(60, 700), fill=ACCT)
    y1 = photo(mx, y + 88, 'facebook_february.png', cw)
    y2 = photo(mx + cw + gap, y + 88, 'facebook_may.png', cw)
    para(mx + cw + gap, y2 + 34, 'Same day: President Biden asks the intelligence agencies for a new report on the origin.', sans(54, 600), cw, SEC, 70)
    y = max(y1, y2 + 180) + 56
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
