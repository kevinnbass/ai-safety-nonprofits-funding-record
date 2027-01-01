"""Draws CARD__v3.png out of the tables, the three photographed passages and the fonts in build.
python3 -IB build/draw_card__v3.py          draws the card again and compares every pixel with CARD__v3.png, the last line is "card: PASS"
python3 -IB build/draw_card__v3.py --write  writes CARD__v3.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5000
mx = 110
KICK = 'THE PRICE LIST OF TWO WHO ADVISE AI SAFETY DONORS ON POLITICIANS'
HEAD = ('One more vote: $300.', 'A 1% better future: $700 million.')
SUB = 'Eric Neyman and Zach Stein-Perlman published it themselves on LessWrong, the forum of the AI safety world. The passages below are photographs of the saved pages.'
ROWS = (('$300', 'One more voter for Alex Bores in Manhattan, in ads', 'Neyman, October 20, 2025', '300.png'),
        ('$700 million', 'A future that is 1% better: their bar for gifts to politicians', 'Stein-Perlman, March 27, 2026', '700m.png'),
        ('0.7 milliBores', 'A check for $7,000 on the first day of the campaign', 'Neyman, October 20, 2025', 'mb.png'))
FOOT = ("It's an estimate of what ads cost, and nobody paid a voter. Campaigns count the cost of a vote, too. By April 2026 Neyman guessed five votes for $3,500, so $700 each. $7,000 is the most that one person could give a campaign in 2025 and 2026 for a primary and a general election. No paper shows that the 86 gave because of the post. "
        'People at OpenAI and Google DeepMind stand with everybody else. All of the $12 million was spent by super PACs, and Neyman wrote that their money is worth maybe a quarter of early gifts. The winner had a super PAC, too, with $10.8 million.')
SOURCES = "Sources: LessWrong, October 2025 to November 2026; Bores's reports 1958064 and 2024825 to the Federal Election Commission; New York City Board of Elections, certified July 14, 2026."

BACK = '$231,440 of the $488,340 was for the general election and was paid back after the loss.'


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def dollars(t):
    return int(t.strip('$').replace(',', ''))


def numbers():
    p, d, b = {r['price']: r for r in table('price_list.tsv')}, table('first_day.tsv'), table('the_bill.tsv')
    if any(r[0] not in p for r in ROWS) or (d[0]['people'], d[0]['dollars'], d[0]['gave_exactly_7000'], d[1]['people'], d[1]['dollars']) != ('86', '$488,340', '63', '307', '$990,132') or [x['number'] for x in b] != ['about $12 million', 'around 40,000', 'around 35,800', '40,100']:
        raise ValueError('the numbers of the card')
    v, e = table('certified_votes.tsv'), table('first_day_by_election.tsv')
    if [x['votes'] for x in v] != ['37,637', '41,940'] or [(x['dollars'], x['paid_back']) for x in e] != [('$256,900', '$0'), ('$231,440', '$231,440')] or sum(dollars(x['dollars']) for x in e) != dollars(d[0]['dollars']):
        raise ValueError('the certified votes or the money paid back')
    return d


def draw():
    from PIL import Image, ImageDraw, ImageFont
    day = numbers()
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
        for z in t.split() + [None]:
            k = (cur + ' ' + z).strip() if z else None
            if z is None or D.textlength(k, font=f) > width:
                D.text((x, y), cur, font=f, fill=fill)
                y += lh
                cur = z
            else:
                cur = k
        return y

    def title(y, t):
        D.line((mx, y, W - mx, y), fill=INK, width=5)
        D.text((mx, y + 26), t, font=sans(62, 700), fill=INK)

    D.text((mx, 80), KICK, font=sans(56, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    s = 260
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    D.text((mx, 224), HEAD[0], font=serif(s), fill=INK)
    y = 224 + round(s * 1.1)
    D.text((mx, y), HEAD[1], font=serif(s), fill=ACCT)
    y = para(mx, y + round(s * 1.36), SUB, sans(54, 400), W - 2 * mx, SEC, 72) + 36

    # panel 1: the price list
    title(y, '1  The price list')
    y += 146
    left, cx = 1130, mx + 1190
    for price, what, who, crop in ROWS:
        D.text((mx, y), price, font=serif(150), fill=ACCT)
        yy = para(mx, y + 180, what, sans(50, 600), left, INK, 62)
        yy = para(mx, yy + 4, who, sans(44, 400), left, MUT, 56)
        with Image.open(O / 'build' / 'crops' / crop) as f:
            c = f.convert('RGB')
        w = W - mx - cx - 60
        c = c.resize((w, round(c.height * w / c.width)), Image.LANCZOS)
        top = y + max(0, (yy - y - c.height - 60) // 2)
        D.rectangle((cx, top, W - mx, top + c.height + 60), fill='#ffffff', outline=HAIR, width=4)
        im.paste(c, (cx + 30, top + 30))
        y = max(yy, top + c.height + 60) + 34
        if crop != 'mb.png':
            D.line((mx, y, W - mx, y), fill=HAIR, width=4)
        y += 40

    # panel 2: the first day
    title(y, "2  The same day: a third of the money came from the AI safety world")
    y += 140
    a, b = dollars(day[0]['dollars']), dollars(day[1]['dollars'])
    full = W - 2 * mx
    cut = mx + round(full * a / (a + b))
    D.rectangle((mx, y, cut - 6, y + 150), fill=ACC)
    D.rectangle((cut + 6, y, W - mx, y + 150), fill=GREY)
    D.text((mx + 30, y + 34), day[0]['dollars'], font=sans(66, 700), fill='#ffffff')
    D.text((cut + 36, y + 34), day[1]['dollars'], font=sans(66, 700), fill='#ffffff')
    D.text((cut + 6, y + 168), day[1]['people'] + ' other people', font=sans(50, 500), fill=SEC)
    D.text((mx, y + 168), day[0]['people'] + ' people or more from that world', font=sans(50, 600), fill=ACCT)
    D.text((mx, y + 244), BACK, font=sans(50, 400), fill=SEC)
    y0 = y + 344
    D.text((mx, y0), 'The 86 work at Anthropic, Open Philanthropy and 28 other groups. 63 of them gave exactly $7,000, the sum in the post.', font=sans(50, 600), fill=INK)
    for k in range(86):
        x, yk = mx + (k % 43) * 78.8, y0 + 88 + (k // 43) * 76
        D.ellipse((x, yk, x + 58, yk + 58), fill=ACC if k < 63 else PAPER, outline=ACC, width=6)
    y = y0 + 278

    # panel 3: the bill
    title(y, "3  The bill: a forum writer's estimate beside the certified votes")
    y += 136
    xb, full = mx + 1330, W - 2 * mx - 1330 - 560
    bores, winner = (int(x['votes'].replace(',', '')) for x in table('certified_votes.tsv'))
    for name, v, t, c in (('$12 million more for Bores, at $300 a vote', 40000, 'around 40,000 votes', GREY), ('All the votes that Bores got', bores, f'{bores:,} votes', ACC), ('The winner', winner, f'{winner:,} votes', INK)):
        D.text((mx, y + 4), name, font=sans(52, 600), fill=INK)
        D.rectangle((xb, y + 4, xb + round(full * v / winner), y + 64), fill=c)
        D.text((xb + round(full * v / winner) + 24, y + 4), t, font=sans(50, 700), fill=INK)
        y += 88
    y += 26
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 28, FOOT, sans(46, 400), W - 2 * mx, MUT, 59) + 6
    y = para(mx, y, SOURCES, sans(46, 600), W - 2 * mx, SEC, 59)
    print('the last line ends at', round(y), 'of', H)
    if y + 50 > H:
        raise ValueError(f'the card is too long: {y}')
    return im.crop((0, 0, W, round(y) + 50))


def difference(im):
    """how many pixels of CARD__v3.png are not as drawn"""
    from PIL import Image, ImageChops
    with Image.open(O / 'CARD__v3.png') as f:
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
        card.save(O / 'CARD__v3.png')
        print('card written')
    else:
        n = difference(card)
        print(n, 'pixels differ')
        print('card: FAIL' if n else 'card: PASS')
        sys.exit(1 if n else 0)
