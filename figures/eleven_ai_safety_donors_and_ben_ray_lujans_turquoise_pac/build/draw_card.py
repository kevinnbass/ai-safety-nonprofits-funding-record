"""Draws CARD.png out of the tables, the photographed passage and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5400
mx = 110
KICK = "AUGUST 27 TO SEPTEMBER 30, 2026: THE CAMPAIGN AND TURQUOISE, THE SENATOR'S PAC"
HEAD = ("Luján's two funds: Only 11 gave to both,", 'all AI safety donors.')
FOOT = ("It's legal, and it's their own money. People are the small part of this PAC: from January 2025 to November 2026 other PACs gave it $547,000 and Native American tribes $105,000. Over these two years three more people gave to both funds. No paper that we found says who told the eleven about the PAC. Luján was up for election in November 2026. "
        "Seven of the eleven work at Anthropic, one had listed it before; the others had listed the Center for Effective Altruism or given to a PAC for AI rules.")
SOURCES = "Sources: reports of the two committees, of ActBlue and of the group's PAC to the Federal Election Commission; release of Senator Luján, May 7, 2025."
BEFORE = "That group's PAC gave $5,500 to a joint fund of Luján's, from September 2025 to March 2026."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    v = lambda t: int(t.strip('$').replace(',', ''))
    eleven, months, whole, orders = table('the_eleven.tsv'), table('pac_by_month.tsv'), {r['from']: v(r['dollars']) for r in table('who_gave_to_the_pac.tsv')}, table('orders.tsv')
    ours, other = whole['the 11 AI safety donors, straight to the PAC'], whole['other people, straight to the PAC']
    if (len(eleven), ours, other, sum(v(r['to_the_pac']) for r in eleven)) != (11, 54000, 51500, 54000) or len(orders) != 5 or sum(r['in_one_actblue_order'] == 'yes' for r in eleven) != 5:
        raise ValueError('the eleven')
    if sum(v(r['the_eleven_dollars']) for r in months) != ours or sum(v(r['other_people_dollars']) for r in months) != other or len(months) != 23:
        raise ValueError('the months')
    if (whole['PACs'], whole['Native American tribes']) != (547000, 105000) or sum(r['employer_in_the_reports'].startswith('Anthropic') for r in eleven) != 7:
        raise ValueError('the foot')
    if sum(v(r['dollars']) for r in table('the_groups_pac.tsv') if r['receiver'] == 'Luján Victory Fund') != 5500:
        raise ValueError('the PAC of the group')
    return eleven, months, ours, other, v


def draw():
    from PIL import Image, ImageDraw, ImageFont
    eleven, months, ours, other, v = numbers()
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

    # panel 1: a dot for everybody in the campaign's reports
    title(y, "1  Everybody in the reports of Luján's campaign for these five weeks")
    yy = y + 150
    step = full / 127
    for i in range(762):
        cx, cy = mx + step * (i // 6 + .5), yy + step * (i % 6 + .5)
        q = 11 if i < 11 else 9
        D.ellipse((cx - q, cy - q, cx + q, cy + q), fill=ACC if i < 11 else '#c9c4b6')
    yy = round(yy + 6 * step) + 26
    third = (full - 120) / 3
    for i, (n, t) in enumerate((('762', 'people are named in the campaign\'s reports.'), ('11', 'of them gave to the PAC, too: $54,000, and $38,500 to the campaign. All 11 are AI safety donors, and none lives in New Mexico.'), ('5', 'did both in one ActBlue order. Nobody else did, in about 135,000 orders since January 2025. In all five ActBlue prints Anthropic.'))):
        x = mx + i * (third + 60)
        D.text((x, yy + 6), n, font=serif(210), fill=INK if i == 0 else ACCT)
        para(x, yy + 226, t, sans(54, 500), third, INK, 70)
    y = yy + 226 + 3 * 70 + 50

    # panel 2: month by month
    title(y, '2  What people gave straight to the PAC, month by month')
    top, base = y + 150, y + 650
    bw = full / len(months)
    peak = max(v(r['the_eleven_dollars']) + v(r['other_people_dollars']) for r in months)
    names = ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'June', 'July', 'Aug', 'Sept', 'Oct', 'Nov', 'Dec')
    for i, r in enumerate(months):
        a, b = v(r['the_eleven_dollars']), v(r['other_people_dollars'])
        x = mx + bw * i
        h1, h2 = (a / peak) * (base - top), (b / peak) * (base - top)
        if b:
            D.rectangle((x + 12, base - h2, x + bw - 12, base), fill='#b9b4a5')
        if a:
            D.rectangle((x + 12, base - h2 - h1, x + bw - 12, base - h2), fill=ACC)
        if a + b:
            mid(x + bw / 2, base - h1 - h2 - 62, f'${(a + b) // 1000}K' if (a + b) % 1000 == 0 else f'${(a + b) / 1000:.1f}K', sans(46, 700), ACCT if a else SEC)
        m = int(r['month'][5:])
        mid(x + bw / 2, base + 14, names[m - 1], sans(42, 500), SEC)
        if m == 1:
            D.text((x + 12, base + 66), r['month'][:4], font=sans(46, 700), fill=INK)
    D.line((mx, base, W - mx, base), fill=INK, width=4)
    D.rectangle((mx, top + 6, mx + 40, top + 46), fill=ACC)
    D.text((mx + 60, top - 6), 'the 11 AI safety donors', font=sans(54, 600), fill=ACCT)
    para(mx, top + 74, 'In the 20 months before August 27, 2026, five people gave straight to this PAC.', sans(54, 500), 1500, INK, 70)
    y = base + 156

    # panel 3: before
    title(y, "3  Before the 11 came: Luján's press release on the TEST AI Act, May 2025")
    with Image.open(O / 'build' / 'crops' / 'release.png') as f:
        c = f.convert('RGB')
    w = W - 2 * mx - 50
    c = c.resize((w, round(w * c.size[1] / c.size[0])), Image.LANCZOS)
    D.rectangle((mx, y + 132, W - mx, y + 132 + c.size[1] + 40), fill='#ffffff', outline=HAIR, width=4)
    im.paste(c, (mx + 25, y + 152))
    y += 132 + c.size[1] + 40 + 28
    D.text((mx, y), BEFORE, font=sans(58, 700), fill=ACCT)
    y += 112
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
