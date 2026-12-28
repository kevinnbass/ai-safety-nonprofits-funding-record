"""Draws CARD.png out of the tables, the photographed passage and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5200
mx = 110
KICK = "TWO AI SAFETY GROUPS, THEIR PACS AND THE FEDERAL ELECTION COMMISSION"
HEAD = ('They want AI labs to report.', 'Their PACs left out $163,500.')
FOOT = ("Passing on donations is legal. The federal rule says that whoever passes one on shall report it, too. The 23 reports of the two PACs, to November 23, 2026, have no line on it, and they don't say why. "
        "Another $40,000 went through them to members' own PACs. The 46 are PACs that passed on ten donations or more to three receivers or more in 2025 and 2026, without ActBlue, WinRed and joint fundraising funds.")
SOURCES = "Sources: the AI Policy Network to the National Institute of Standards and Technology, March 3, 2026; Americans for Responsible Innovation to the House, December 2, 2026; reports to the Federal Election Commission; 11 CFR 110.6(c)."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    v = lambda t: int(t.strip('$').replace(',', ''))
    C = [r for r in table('by_receiver.tsv') if r['kind'] == 'candidate']
    P = table('the_46_pacs.tsv')
    if len(C) != 8 or sum(v(r['dollars']) for r in C) != 163500 or any(r['lines_that_name_a_donation_passed_on'] != '0' for r in table('the_pacs_own_reports.tsv')):
        raise ValueError('the donations')
    if len(P) != 46 or sum(r['shows_such_donations'] == 'yes' for r in P) != 35:
        raise ValueError('the 46')
    return [(r['receiver'], r['party'], v(r['dollars']), r['through_aris_pac'] != '$0') for r in C]


def draw():
    from PIL import Image, ImageDraw, ImageFont
    BARS = numbers()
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

    # panel 1: what they ask for
    title(y, '1  What the two groups want from AI companies')
    y += 138
    D.text((mx, y), 'The AI Policy Network to the government, March 3, 2026', font=sans(56, 600), fill=SEC)
    y = photo(mx, y + 84, 'nist.png', full) + 40
    D.text((mx, y), "Americans for Responsible Innovation, Brad Carson's group, to the House, December 2, 2026", font=sans(56, 600), fill=SEC)
    y = photo(mx, y + 84, 'house.png', full) + 58

    # panel 2: the donations
    title(y, '2  Donations that went through their two PACs to eight candidates for Congress')
    y += 156
    gap = 90
    cw = (full - gap) // 2
    for k, (big, word, col) in enumerate((('$163,500', "in the candidates' reports", INK), ('$0', "in the two PACs' own reports", ACCT))):
        x = mx + k * (cw + gap)
        D.text((x, y), big, font=serif(210), fill=col)
        D.text((x, y + 236), word, font=sans(62, 700), fill=col)
    y += 350
    x0 = mx + 1130
    k = (full - 1130 - 420) / 31500
    for who, party, v, ari in BARS:
        D.text((mx, y + 14), f'{who} ({party})', font=sans(56, 600), fill=INK)
        D.rectangle((x0, y + 6, x0 + v * k, y + 80), fill=ACC if ari else GREY)
        D.text((x0 + v * k + 26, y - 4), f'${v:,}', font=serif(84), fill=INK)
        y += 100
    y += 14
    x = mx
    for col, t in ((GREY, "through the AI Policy Network's PAC"), (ACC, "through the PAC of Carson's group")):
        D.rectangle((x, y + 8, x + 56, y + 64), fill=col)
        D.text((x + 80, y), t, font=sans(54, 600), fill=SEC)
        x += 80 + D.textlength(t, font=sans(54, 600)) + 120
    y += 142

    # panel 3: the others
    title(y, '3  46 PACs passed on donations like these. 35 show such donations in their reports.')
    y += 160
    n, r = 23, 58
    step = (full - 2 * r) / (n - 1)
    for i in range(46):
        cx, cy = mx + r + (i % n) * step, y + r + (i // n) * 142
        if i < 35:
            D.ellipse((cx - r, cy - r, cx + r, cy + r), fill=INK)
        elif i < 37:
            D.ellipse((cx - r, cy - r, cx + r, cy + r), fill=PAPER, outline=ACC, width=16)
        else:
            D.ellipse((cx - r, cy - r, cx + r, cy + r), fill=PAPER, outline=GREY, width=8)
    y += 2 * 142 + 14
    x = mx
    for fill, line, wd, t in ((INK, INK, 6, '35 show such donations'), (PAPER, ACC, 12, 'these two show none'), (PAPER, GREY, 6, '9 others show none')):
        D.ellipse((x, y + 6, x + 58, y + 64), fill=fill, outline=line, width=wd)
        D.text((x + 82, y), t, font=sans(56, 600), fill=SEC)
        x += 82 + D.textlength(t, font=sans(56, 600)) + 130
    y += 130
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
