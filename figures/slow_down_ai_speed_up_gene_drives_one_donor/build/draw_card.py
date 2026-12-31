"""Draws CARD.png out of the tables, the photographed passage and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5200
mx = 110
KICK = 'DUSTIN MOSKOVITZ AND CARI TUNA, MAIN FUNDERS OF COEFFICIENT GIVING, FORMERLY OPEN PHILANTHROPY'
HEAD = ('Slow down AI. Speed up gene drives.', 'One donor.')
FOOT = ("The report doesn't say whose money paid for the help at the UN, and the Gates Foundation funds the agency, too. Gates gave Target Malaria $155.5 million by the same report. The awards say: only if feasible, ethical, safe, approved and supported by the communities. "
        "Malaria killed about 634,000 people in 2025. No gene-drive mosquito has been released anywhere.")
SOURCES = "Sources: Bluesky, April 27, 2026; Open Philanthropy's page on the award of May 2017; Coefficient Giving's list of grants; African Union panel, report of 2025, page 38; tax returns of Good Ventures Foundation; WHO; SciDev.Net."

POST = ('\u201cwe heavily fund the organizations working to regulate and mitigate AI and slow it down.\u201d', "\u201cI don't want acceleration.\u201d")
BARS = (('Target Malaria', 'works on the mosquitoes, May 2017', 17500000, True), ("African Union's agency", 'April 2017 and April 2020', 4850000, True))


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    v = lambda t: int(t.strip('$').replace(',', ''))
    A, F = table('the_awards.tsv'), table('the_foundation_paid.tsv')
    au = "the African Union's development agency"
    if len(A) != 12 or sum(v(r['dollars']) for r in A) != 46087475 or [v(r['dollars']) for r in A if r['to'] == 'Target Malaria'] != [BARS[0][2]] or sum(v(r['dollars']) for r in A if r['to'] == au) != BARS[1][2]:
        raise ValueError('the awards')
    if [v(r['dollars']) for r in F if r['to'] == au] != [500000] * 5 or {r['purpose_as_printed'] for r in F if r['to'] == au} != {'GENE DRIVE TECHNOLOGY EDUCATION IN AFRICA'}:
        raise ValueError('the foundation')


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

    # panel 1: two of the donor's own words
    title(y, '1  The same donor on two technologies')
    y += 150
    gap = 90
    cw = (full - gap) // 2
    x2 = mx + cw + gap
    D.text((mx, y), 'On AI', font=serif(120), fill=INK)
    D.text((x2, y), 'On gene drives', font=serif(120), fill=ACCT)
    y += 158
    para(mx, y, 'Moskovitz on Bluesky, April 27, 2026', sans(50, 600), cw, MUT, 62)
    para(x2, y, 'Open Philanthropy on its $17.5 million, May 2017', sans(50, 600), cw, MUT, 62)
    y += 92
    a = para(mx, y, POST[0], serif(104, 560), cw, INK, 122)
    a = para(mx, a + 34, POST[1], serif(104, 560), cw, INK, 122)
    y = max(a, photo(x2, y, 'award.png', cw)) + 62

    # panel 2: the money
    title(y, '2  What the group gave these two')
    y += 146
    x0 = mx + 1190
    k = (full - 1190 - 780) / 17.5
    for lab, sub, v, hot in BARS:
        D.text((mx, y + 6), lab, font=sans(58, 700), fill=INK)
        D.text((mx, y + 80), sub, font=sans(48, 500), fill=SEC)
        w = v / 1000000 * k
        D.rectangle((x0, y + 8, x0 + w, y + 138), fill=ACC if hot else GREY)
        D.text((x0 + w + 30, y + 2), f'${v / 1000000:.1f} million' if v == 17500000 else f'${v / 1000000:.2f} million', font=serif(112), fill=ACCT if hot else INK)
        y += 186
    y = para(mx, y + 4, 'Twelve listed awards around gene drives: $46.1 million.', sans(60, 700), full, ACCT, 78) + 10
    y = para(mx, y, "The couple's own foundation paid the agency $500,000 a year, five years in a row, for \u201cGENE DRIVE TECHNOLOGY EDUCATION IN AFRICA\u201d. Together that's as much as the award of April 2020.", sans(54, 500), full, INK, 70) + 52

    # panel 3: the agency's own words
    title(y, '3  Who helped to avoid a worldwide moratorium at the UN')
    y += 138
    y = para(mx, y, "The African Union's report on a platform that this agency co-founded in 2018:", sans(56, 600), full, SEC, 72) + 22
    y = photo(mx, y, 'report.png', full) + 60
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
