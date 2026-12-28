"""Draws CARD.png out of the tables, the photographed passage and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5600
mx = 110
KICK = "ONE TEAM SENATE MAJORITY, THE REPUBLICANS' JOINT FUND, JULY TO SEPTEMBER 2026"
HEAD = ('One Republican Senate fund, 43 donors:', '18 work at Anthropic.')
FOOT = ("It's legal, and it's their own money. No paper that we found says who picked the five, or that the money was about chips. All five were on the ballot in November 2026. 17 of the 53 Republican senators had their names on a chip control bill by July 13. Nine of the 18 also gave to Tim Scott, Tom Cotton or Roger Wicker by August 6. "
        "$194,893 of the $487,393 went to the party's own committee, and $20,500 we didn't find. One of the 15 others gave to the five alone, too.")
SOURCES = "Sources: reports of the fund and of its members to the Federal Election Commission for July to September 2026; the fund's form of February 2026; the files of Congress on the bills; Americans for Responsible Innovation, July 14, 2026."
RULE = "By the fund's own form, a check that names nobody is split equally over 22 campaigns and the party."
FIVE = ('Moody', 'Rounds', 'Husted', 'Sullivan', 'Ricketts')
REST = (('Rogers', 'MI'), ('Hinson', 'IA'), ('Collins', 'ME'), ('Paxton', 'TX'), ('Sununu', 'NH'), ('Marshall', 'KS'), ('Tafoya', 'MN'), ('Barr', 'KY'))
STATE = dict(Moody='FL', Rounds='SD', Husted='OH', Sullivan='AK', Ricketts='NE')


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    v = lambda t: int(t.strip('$').replace(',', ''))
    ours, others, went, days, chips, gop = (table(n) for n in ('the_18_at_anthropic.tsv', 'the_25_others.tsv', 'where_the_money_of_the_18_went.tsv', 'day_by_day.tsv', 'the_five_and_chips.tsv', 'republicans_on_a_chip_control_bill.tsv'))
    seen = [r for r in others if 'yes' in [r[s] for s in FIVE] or r['other_receivers'] != 'nobody']
    if len(ours) != 18 or abs(sum(v(r['dollars']) for r in ours) - 487393) > 2 or any(r['other_receivers'] != 'nobody' or not 1 <= sum(r[s] == 'yes' for s in FIVE) <= 2 for r in ours):
        raise ValueError('the 18')
    if len(others) != 25 or len(seen) != 15 or sum(r['other_receivers'] != 'nobody' for r in seen) != 14 or sum('Mike Rogers' in r['other_receivers'] for r in seen) != 14:
        raise ValueError('the others')
    three = [r for r in days if '2026-07-13' <= r['day'] <= '2026-07-15']
    if abs(sum(v(r['dollars_from_anthropic']) for r in three) - 395996) > 1 or any(r['gifts_of_others'] != '0' for r in three) or len(gop) != 17 or len(chips) != 5:
        raise ValueError('the three days, the bills')
    if v(went[5]['dollars']) != 194893 or v(went[6]['dollars']) != 20500 or abs(sum(v(r['dollars']) for r in went) - 487393) > 1:
        raise ValueError('where it went')
    return ours, seen, chips


def draw():
    from PIL import Image, ImageDraw, ImageFont
    ours, seen, chips = numbers()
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

    full = W - 2 * mx

    # panel 1: everybody who gave
    title(y, '1  Everybody who gave to the fund')
    step = full / 43
    for i in range(43):
        cx = mx + step * (i + .5)
        D.ellipse((cx - 31, y + 150, cx + 31, y + 212), fill=ACC if i < 18 else '#c9c4b6')
    D.text((mx, y + 244), '18 at Anthropic: $487,393, 30% of the money', font=sans(58, 700), fill=ACCT)
    t = '25 others: $1,115,800'
    D.text((mx + 18 * step + 260, y + 244), t, font=sans(58, 700), fill=SEC)
    y = para(mx, y + 330, '14 of the 18 gave $395,996 on July 13, 14 and 15. Nobody else gave the fund anything on these three days.', sans(56, 500), full, INK, 70) + 26

    # panel 2: a row for each giver, a column for each receiver
    title(y, "2  Each row is a donor, each dot is somebody who got the donor's money through this fund")
    left = 700
    cols = [*((s, STATE[s]) for s in FIVE), *REST, ('others', '')]
    cw = (full - left) / len(cols)
    yy = y + 142
    D.rectangle((mx + left, yy - 14, mx + left + 5 * cw - 14, yy + 126 + 18 * 50 + 62 + 15 * 50), fill='#f3e6dd')
    for i, (n, st) in enumerate(cols):
        cx = mx + left + cw * (i + .5) - 7
        f = sans(43, 700)
        while D.textlength(n, font=f) > cw - 6:
            f = sans(f.size - 1, 700)
        mid(cx, yy, n, f, ACCT if i < 5 else SEC)
        mid(cx, yy + 52, st, sans(40, 500), ACCT if i < 5 else MUT)
    yy += 126
    for label, sub, rows, col in (('18 people', 'at Anthropic, $487,393', ours, ACC), ('15 others', 'who can be followed', seen, '#6f6b60')):
        h = 50 * len(rows)
        D.text((mx, yy + h / 2 - 78), label, font=serif(92), fill=ACCT if col == ACC else INK)
        D.text((mx, yy + h / 2 + 22), sub, font=sans(54, 500), fill=INK)
        for j, r in enumerate(rows):
            cy = yy + 50 * j + 25
            D.line((mx + left - 20, cy, W - mx, cy), fill='#e6e1d6', width=2)
            hit = [r[s] == 'yes' for s in FIVE] + [n in r['other_receivers'] for n, _ in REST]
            rest = [x for x in r['other_receivers'].split('; ') if x != 'nobody' and not any(n + ' (' in x for n, _ in REST)]
            for i, on in enumerate(hit + [bool(rest)]):
                if on:
                    cx = mx + left + cw * (i + .5) - 7
                    D.ellipse((cx - 21, cy - 21, cx + 21, cy + 21), fill=col)
        yy += h + 62
    y = yy - 62 + 26
    y = para(mx, y, RULE, sans(56, 700), full, ACCT, 70) + 26

    # panel 3: the chips
    title(y, '3  The five and the control of AI chips')
    yy = y + 134
    for r in chips:
        D.text((mx, yy), r['senator'], font=sans(56, 700), fill=INK)
        D.text((mx + 560, yy), r['days_from_the_first_gift'].replace(' before', ' before the first check').replace(' after', ' after the first check'), font=sans(54, 700), fill=SEC)
        q = para(mx + 1440, yy, r['what'] + ', ' + r['bill'], sans(54, 400), full - 1440, INK, 66)
        yy = q + 20
        D.line((mx, yy - 8, W - mx, yy - 8), fill=HAIR, width=3)
        yy += 8
    y = para(mx, yy + 4, 'On July 14 the news came that the Senate defense bill would carry three chip control bills.', sans(56, 700), full, ACCT, 70) + 30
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
