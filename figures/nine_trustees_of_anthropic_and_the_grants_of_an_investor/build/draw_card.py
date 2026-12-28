"""Draws CARD.png out of the tables nine_trustees and the_board_by_vox_in_2023 and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#cfc9ba'
W, H = 3600, 5200
mx = 110
KICK = "THE TRUST THAT PICKS MOST OF ANTHROPIC'S BOARD"
HEAD = ("7 of Anthropic's 9 watchdogs led groups", 'funded by an Anthropic investor.')
SUB = "The investor is Dustin Moskovitz. These are the awards of Open Philanthropy, the donor group of Moskovitz and Cari Tuna, today Coefficient Giving, to the groups of the trustees."
SHORT = {'RAND Corporation': 'RAND', 'Clinton Health Access Initiative': 'Clinton Health Access Initiative', 'Center for a New American Security': 'Center for a New American Security', 'Carnegie Endowment for International Peace': 'Carnegie Endowment', 'Effective Ventures US': 'Effective Ventures US, then CEA', 'none': 'led no group like that'}
WORDS = (('Anthropic, October 21, 2026', '"Trustees are independent of the company\'s management and investors."'),
         ('Dustin Moskovitz, October 20, 2025', '"I\'m a board observer at Anthropic"'),
         ("Anthropic's prospectus, November 2026", '"in August 2026, we made a $450,000 charitable donation to CNAS, of which Mr. Fontaine is the Chief Executive Officer"'))
PICK = "\"Anthropic's board and some observers\" picked them, the company's lawyer told Vox in 2023. One of the five, Zach Robinson, had been Open Philanthropy's chief of staff until January 2023."
FOOT = ("Awarded isn't always paid. $183 million of the $242 million went to two health groups, Evidence Action and the Clinton Health Access Initiative. The donor funds hundreds of groups, but of 20 large think tanks on our list only 9. No paper shows that a grant played a part in the choice. "
        "Who the observers of 2023 were isn't said. Moskovitz: \"Our Anthropic shares are entirely in our foundation - no personal benefit.\" Each trustee gets $400,000 a year from the trust, which Anthropic funds. It's legal. In office: until December 23, 2026, or until the month before a trustee left. From 2024 on Robinson led the Centre for Effective Altruism (CEA).")
SOURCES = "Sources: Coefficient Giving's list of grants of Dec. 23, 2026; Anthropic's five announcements and its prospectus of Nov. 2026; Vox, 2023; Stratechery, Oct. 20, 2025; EA Forum, Jan. 30, 2023; Bluesky."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def dollars(t):
    return int(t.strip('$').replace(',', ''))


def numbers():
    nine, board = table('nine_trustees.tsv'), table('the_board_by_vox_in_2023.tsv')
    a, b = (sum(dollars(r[k]) for r in nine) for k in ('dollars_before', 'dollars_in_office'))
    if (len(nine), sum(dollars(r['dollars_before']) > 0 for r in nine), a, b, len(board)) != (9, 7, 242035958, 127159826, 4):
        raise ValueError('the numbers of the card')
    return nine, board, a, b


def draw():
    from PIL import Image, ImageDraw, ImageFont
    nine, board, before, inoffice = numbers()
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

    def arrow(xa, ya, xb, yb, fill):
        D.line((xa, ya, xb, yb), fill=fill, width=12)
        s = 28
        if xa == xb:
            q = 1 if yb > ya else -1
            D.polygon((xb - s, yb - q * 6, xb + s, yb - q * 6, xb, yb + q * 40), fill=fill)
        else:
            q = 1 if xb > xa else -1
            D.polygon((xb - q * 6, yb - s, xb - q * 6, yb + s, xb + q * 40, yb), fill=fill)

    D.text((mx, 80), KICK, font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    z = 196
    while max(D.textlength(t, font=serif(z)) for t in HEAD) > W - 2 * mx:
        z -= 2
    D.text((mx, 212), HEAD[0], font=serif(z), fill=INK)
    D.text((mx, 212 + round(z * 1.1)), HEAD[1], font=serif(z), fill=ACCT)
    y = para(mx, 212 + round(z * 2.32), SUB, sans(54, 400), W - 2 * mx, SEC, 72)
    # 1 the nine
    top = y + 34
    title(top, '1  All nine trustees so far, and what the donor awarded to their groups')
    xg, xb, xo = mx + 560, mx + 1540, mx + 2560
    y = top + 124
    D.text((xb, y), 'before Anthropic named them', font=sans(46, 600), fill=MUT)
    D.text((xo, y), 'while in office', font=sans(46, 600), fill=ACCT)
    y += 78
    full = 640
    money = lambda v: f'${v / 1e6:.1f} million' if v >= 1e6 else ('$0.2 million' if v else '$0')
    for r in nine:
        led = r['group'] != 'none'
        D.text((mx, y), r['trustee'], font=sans(50, 700 if led else 400), fill=INK if led else MUT)
        D.text((xg, y + 2), SHORT.get(r['group'], r['group']), font=sans(48, 400), fill=SEC if led else MUT)
        for x, k, c, ink in ((xb, 'dollars_before', GREY, INK), (xo, 'dollars_in_office', ACC, ACCT)):
            v = dollars(r[k])
            if led:
                w = max(6, round(v / 172658526 * full)) if v else 0
                if w:
                    D.rectangle((x, y + 6, x + w, y + 56), fill=c)
                D.text((x + w + (18 if w else 0), y), money(v), font=sans(48, 700), fill=ink if v else MUT)
        y += 84
    D.line((mx, y + 8, W - mx, y + 8), fill=HAIR, width=4)
    D.text((mx, y + 26), 'The seven together', font=sans(52, 700), fill=INK)
    D.text((xb, y + 26), f'${before / 1e6:.0f} million', font=sans(52, 700), fill=INK)
    D.text((xo, y + 26), f'${inoffice / 1e6:.0f} million', font=sans(52, 700), fill=ACCT)
    # 2 the ring, 3 who picked them
    top = y + 128
    half = (W - 2 * mx - 120) // 2
    xr = mx + half + 120
    title(top, '2  How the ring closes', mx, mx + half)
    y = top + 140
    bw, bh, gap = 700, 250, half - 1400
    cells = ((mx, y, "The investor's donor group", 'Moskovitz chaired it in 2025', ACC, '#ffffff'), (mx + bw + gap, y, 'The groups', 'get the awards', '#efebdf', INK),
             (mx + bw + gap, y + bh + 150, 'The trustees', '7 of 9 led such a group', '#efebdf', INK), (mx, y + bh + 150, "Anthropic's board", 'trustees fill 4 of 7 seats', INK, '#ffffff'))
    for x, yy, a, b, c, ink in cells:
        D.rectangle((x, yy, x + bw, yy + bh), fill=c)
        q = para(x + 34, yy + 30, a, sans(54, 700), bw - 60, ink, 66) + 4
        para(x + 34, q, b, sans(46, 400), bw - 60, ink, 58)
    arrow(mx + bw + 12, y + bh // 2, mx + bw + gap - 46, y + bh // 2, ACC)
    arrow(mx + bw + gap + bw // 2, y + bh + 12, mx + bw + gap + bw // 2, y + bh + 104, ACC)
    arrow(mx + bw + gap - 12, y + bh + 150 + bh // 2, mx + bw + 46, y + bh + 150 + bh // 2, ACC)
    arrow(mx + 120, y + bh + 12, mx + 120, y + bh + 104, ACC)
    D.text((mx + 170, y + bh + 44), 'and an observer, 2025', font=sans(46, 600), fill=ACCT)
    yl = y + 2 * bh + 150 + 10
    title(top, '3  Who picked the first five', xr, W - mx)
    y = top + 134
    for r in board:
        hot = 'Open Philanthropy' in r['who']
        D.ellipse((xr, y + 8, xr + 40, y + 48), fill=ACC if hot else GREY)
        D.text((xr + 70, y), r['director'], font=sans(48, 700), fill=ACCT if hot else INK)
        q = para(xr + 650, y, r['who'], sans(46, 400), half - 650, ACCT if hot else SEC, 58)
        y = max(y + 72, q + 10)
    yr = para(xr, y + 14, PICK, sans(46, 400), half, SEC, 60)
    top = max(yl, yr) + 40
    title(top, '4  In their own words')
    y = top + 122
    col = (W - 2 * mx - 160) // 3
    ends = []
    for i, (a, b) in enumerate(WORDS):
        x = mx + i * (col + 80)
        q = para(x, y, a, sans(44, 600), col, MUT, 56) + 8
        ends.append(para(x, q, b, serif(66, 560), col, ACCT if i == 1 else INK, 80))
    y = max(ends) + 36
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
