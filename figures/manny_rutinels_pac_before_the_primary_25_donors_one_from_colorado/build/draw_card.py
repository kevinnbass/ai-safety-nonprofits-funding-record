"""Draws CARD.png out of the tables, the photographed passage and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5400
mx = 110
KICK = 'AMERICAN DREAM FOR ALL, THE PAC OF MANNY RUTINEL, DEMOCRAT, ELECTED TO CONGRESS IN NOVEMBER 2026'
HEAD = ("Manny Rutinel's PAC before the primary:", '25 donors, one from Colorado.')
FOOT = ("It's legal, and it's the donors' own money. Panel 1 is sorted by color inside each half month. Counted: everybody who gave $500 or more; the PAC also reports $2,625 in small gifts to June 30 without names. The campaign had donors in Colorado before the PAC opened: 349 with $203,647, against 422 in California with $572,548. "
        "Rutinel had sponsored Colorado's AI law of 2024. The AI safety donors list Anthropic, Open Philanthropy, the AI Futures Project, AVERI or 80,000 Hours, or have an earlier paper of that world. No paper that we found says why they gave.")
SOURCES = "Sources: reports of American Dream for All PAC, of Manny Rutinel for Congress and of four other committees to the Federal Election Commission; press release of Rep. Deluzio, Dec. 15, 2026."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    v = lambda t: float(t.strip('$').replace(',', ''))
    T, E, S, C = table('the_people.tsv'), table('the_ai_safety_donors.tsv'), table('small_gifts_without_a_name.tsv'), table('the_campaign_by_state.tsv')
    n = lambda R: {k: (sum(r['kind'] == k for r in R), round(sum(v(r['dollars']) for r in R if r['kind'] == k), 2)) for k in ('AI safety donor', 'Coloradan', 'other')}
    a = [r for r in T if r['first_gift'] <= '2026-06-30']
    if n(a) != {'AI safety donor': (15, 75000), 'Coloradan': (1, 500), 'other': (9, 42500)} or n(T) != {'AI safety donor': (20, 93000), 'Coloradan': (21, 62250), 'other': (33, 138500)}:
        raise ValueError('the 25 or the 74')
    if sum(r['gave_the_campaign_3500_for_the_primary_before'] == 'yes' for r in a) != 22 or any(r['gave_the_campaign_3500_for_the_primary_before'] != 'yes' for r in a if r['kind'] == 'AI safety donor') or sum(r['why_we_count_them'] == 'lists Anthropic' and r['first_gift'] <= '2026-06-30' for r in E) != 9 or any(r['lives_in'] == 'CO' for r in E):
        raise ValueError('the 22, the nine or the States')
    if round(sum(v(r['dollars']) for r in S[:3]), 2) != 2625.38 or [(r['where'], r['named_donors'], r['dollars']) for r in C[:2]] != [('Colorado', '349', '$203,647.22'), ('California', '422', '$572,547.87')]:
        raise ValueError('the small gifts or the campaign')
    return T


def draw():
    from PIL import Image, ImageDraw, ImageFont
    people = numbers()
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

    # panel 1: a dot for every donor, in the half month of the first gift
    title(y, '1  One dot for each person who gave $500 or more, by the half month of the first gift')
    names = ('Apr', 'May', 'June', 'July', 'Aug', 'Sept', 'Oct', 'Nov')
    slots = [(m, h) for m in range(4, 12) for h in (0, 1)][:-1]
    bw = full / len(slots)
    step, rad = 74, 32
    base = y + 890
    order = {'AI safety donor': 0, 'Coloradan': 1, 'other': 2}
    colour = {'AI safety donor': ACC, 'Coloradan': '#1f3b57', 'other': '#c9c4b6'}
    for i, (m, h) in enumerate(slots):
        x = mx + bw * (i + .5)
        R = sorted((r for r in people if int(r['first_gift'][5:7]) == m and (int(r['first_gift'][8:]) > 15) == bool(h)), key=lambda r: order[r['kind']])
        for k, r in enumerate(R):
            cx, cy = x + (k % 3 - 1) * step, base - 48 - step * (k // 3)
            D.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=colour[r['kind']])
    for i, m in enumerate(range(4, 12)):
        mid(mx + bw * (2 * i + (1 if m < 11 else .5)), base + 16, names[i], sans(46, 500), SEC)
        if i:
            D.line((mx + bw * 2 * i, base, mx + bw * 2 * i, base + 22), fill=INK, width=4)
    D.line((mx, base, W - mx, base), fill=INK, width=4)
    x = mx + bw * 6
    D.line((x, y + 140, x, base), fill=ACCT, width=7)
    for i, t in enumerate(('June 30, 2026:', 'the primary')):
        D.text((x + 28, y + 150 + 62 * i), t, font=sans(50, 700), fill=ACCT)
    for i, (k, t) in enumerate((('AI safety donor', 'AI safety donor, none lives in Colorado'), ('Coloradan', 'lives in Colorado'), ('other', 'lives elsewhere'))):
        cy = y + 184 + 84 * i
        D.ellipse((mx, cy - 28, mx + 56, cy + 28), fill=colour[k])
        D.text((mx + 80, cy - 34), t, font=sans(54, 600), fill=ACCT if k == 'AI safety donor' else INK)
    y = base + 120

    # panel 2: before the primary, and by late November
    title(y, '2  Before the primary, and by late November')
    third = (full - 120) / 3
    for i, (n, t) in enumerate((('15 of 25', 'were AI safety donors, with $5,000 each. Nine list Anthropic as their employer.'), ('22 of 25', "had already given Rutinel's campaign $3,500, the most for a primary, all 15 AI safety donors among them."), ('21 of 74', 'live in Colorado by Nov. 23, with $62,250. The AI safety donors were 20, with $93,000.'))):
        x = mx + i * (third + 60)
        D.text((x, y + 128), n, font=serif(190), fill=INK if i == 2 else ACCT)
        para(x, y + 340, t, sans(52, 500), third, INK, 68)
    y += 340 + 3 * 68 + 56

    # panel 3: Rutinel's own words
    title(y, '3  Rutinel on Dec. 15, 2026, in a call for a special committee on AI in Congress')
    y += 132
    with Image.open(O / 'build' / 'crops' / 'rutinel.png') as f:
        c = f.convert('RGB')
    w = full - 50
    c = c.resize((round(w), round(w * c.size[1] / c.size[0])), Image.LANCZOS)
    D.rectangle((mx, y, W - mx, y + c.size[1] + 40), fill='#ffffff', outline=HAIR, width=4)
    im.paste(c, (mx + 25, y + 20))
    y += c.size[1] + 40 + 28
    y += 14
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
