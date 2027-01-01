"""Draws CARD.png out of the tables and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5000
mx = 110
KICK = 'MEMBERS OF CONGRESS AND THE CHIP CONTROL BILLS OF 2025'
HEAD = ('Chip control signers average', 'seven times the AI safety money.')
SUB = '68 members put their names on a bill in 2025 to control where AI chips go or to catch smugglers. Averages for a member, gifts of $500 and more in that year.'
QUOTE = '"We had to have a big lead so that we could spend the lead on safety. And there would be no appetite to slow down or regulate in the United States if we were neck and neck with China."'
WHO = "Ben Buchanan, who helped design the chip controls of 2022, on the idea in Biden's White House. Podcast of November 25, 2026."
FOOT = ("It's their own money, and it's legal. Nothing shows that anybody was bought, and more than half of the signers' money came after the first signature. 28 of the 68 got something, and so did 61 of the 485 others. Next to members of the same party who raise about the same, it's 4.8 times, and next to those with as many other AI bills at least 4.4. In 2026 it was 2.5 times. "
        'The AI safety world: people at Anthropic or at one of 46 other groups, and givers to their PACs.')
SOURCES = 'Sources: 398 gifts in 141 reports to the Federal Election Commission; the files of ten bills in Congress; the AI Policy Podcast.'


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def dollars(t):
    return int(t.strip('$').replace(',', ''))


def numbers():
    c = {r['who_gave_or_who_got']: r for r in table('the_count.tsv')}
    a = c['the AI safety world, 2025']
    if (a['signers'], a['average_for_a_signer'], a['others'], a['average_for_the_others'], a['times']) != ('68', '$11,122', '485', '$1,592', '7.0') or [(r['members'], r['average']) for r in table('three_groups.tsv')] != [('68', '$11,122'), ('277', '$2,313'), ('208', '$633')]:
        raise ValueError('the numbers of the card')
    return c


def draw():
    from PIL import Image, ImageDraw, ImageFont
    c = numbers()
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

    def bar(y, x, full, name, v, most, text, fill, ink=INK, h=110, size=62):
        D.text((mx, y + (h - size * 1.2) / 2), name, font=sans(54, 600), fill=ink)
        b = max(8, round(full * v / most))
        D.rectangle((x, y, x + b, y + h), fill=fill)
        D.text((x + b + 28, y + (h - size * 1.2) / 2), text, font=sans(size, 700), fill=ink)

    # panel 1: what a member got
    title(y, '1  What a member got from the AI safety world in 2025, on average')
    y += 150
    a = c['the AI safety world, 2025']
    bar(y, mx + 1000, 1950, 'The 68 who signed', dollars(a['average_for_a_signer']), 11122, a['average_for_a_signer'], ACC, ACCT, 150, 84)
    y += 180
    bar(y, mx + 1000, 1950, 'The 485 others', dollars(a['average_for_the_others']), 11122, a['average_for_the_others'], GREY, INK, 150, 84)
    y += 180
    bar(y, mx + 1000, 1950, '  277 of them: other AI measures', 2313, 11122, '$2,313', HAIR, SEC, 84, 60)
    y += 104
    bar(y, mx + 1000, 1950, '  208 of them: neither', 633, 11122, '$633', HAIR, SEC, 84, 60)
    y += 132

    # panel 2: one member in eight, half of the money
    title(y, '2  One member in eight, almost half of the money')
    y += 144
    full = W - 2 * mx - 700
    for name, part, left, right in (('The members', 68 / 553, '68', '485'), ('The money', 0.495, '$756,279', '$772,347')):
        D.text((mx, y + 26), name, font=sans(54, 600), fill=INK)
        x0, cut = mx + 700, mx + 700 + round(full * part)
        D.rectangle((x0, y, cut - 5, y + 118), fill=ACC)
        D.rectangle((cut + 5, y, W - mx, y + 118), fill=GREY)
        D.text((x0 + 26, y + 24), left, font=sans(56, 700), fill='#ffffff')
        D.text((cut + 34, y + 24), right, font=sans(56, 700), fill='#ffffff')
        y += 142
    y += 24

    # panel 3: how many times as much, by who gave and by who got
    title(y, '3  How many times as much the signers got')
    y += 140
    for name, key, hot in (('From all other donors', 'all other donors, 2025', 0), ('From people at big tech companies', 'people at big tech companies, 2025', 0), ('From the AI safety world', 'the AI safety world, 2025', 1), (None, None, 0), ('  Republicans in the House', 'Republicans in the House, 2025', 1), ('  Democrats in the House', 'Democrats in the House, 2025', 1), ('  Republicans in the Senate', 'Republicans in the Senate, 2025', 1), ('  Democrats in the Senate', 'Democrats in the Senate, 2025', 1)):
        if name is None:
            D.text((mx, y + 6), 'The AI safety world, by who got it:', font=sans(48, 500), fill=SEC)
            y += 80
            continue
        t = c[key]['times']
        bar(y, mx + 1000, 2060, name, float(t), 22, t.replace('.0', '') + ' times', ACC if hot else GREY, ACCT if hot else INK, 66, 54)
        y += 84
    y += 24

    # the quotation
    D.rectangle((mx, y, W - mx, y + 444), fill=SOFT)
    q = para(mx + 50, y + 40, QUOTE, serif(84, 560), W - 2 * mx - 100, INK, 100)
    q = para(mx + 50, q + 16, WHO, sans(48, 500), W - 2 * mx - 100, SEC, 60)
    if q > y + 440:
        raise ValueError(f'the quotation is too long: {q - y}')
    y += 480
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
