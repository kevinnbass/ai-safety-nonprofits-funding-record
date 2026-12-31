"""Draws CARD.png from tables/the_five_steps.tsv, with CARD_1000.png and CARD_390.png.  python3 -B build/draw_card.py [OUT_FOLDER]
A line of time from top to bottom: five steps, the two days between them, and the donor's name as each paper prints it."""
import csv, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
O = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else O
W, L, R = 3000, 110, 2890
PAPER, INK, SEC, RULE, RUST, YELLOW = '#faf9f5', '#141413', '#4a4843', '#cfc9bb', '#9a3e20', '#ffe27a'
TITLE = [[('An Anthropic stock buyer stands', INK)], [('at ', INK), ('five steps', RUST), (" around California\u2019s AI law", INK)]]
SUB = 'Omidyar Network, the philanthropy of eBay\u2019s founder, in the words of four papers'
STOCK, SIGNED = 'Spring 2024: it buys Anthropic stock', 'Sept. 29, 2025: the law, SB 53, is signed'
FOOT = ['All of this is public. Three other groups sponsored the law. The class and the experts have other donors, too, and nothing',
        'here says that this one picked them. One name, two legal bodies: its foundation paid for the poll, its LLC bought the',
        'stock. AB 1405 is one of two laws on private AI inspectors. Set in our type.']


def font(n, w, serif=False):
    f = ImageFont.truetype(str(O/'build'/'fonts'/('newsreader.woff2' if serif else 'inter.woff2')), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def curl(s):
    return s.replace("'", '\u2019')


def draw():
    rows = list(csv.DictReader(open(O/'tables/the_five_steps.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
    assert len(rows) == 5 and all(r['name'] == 'Omidyar Network' for r in rows)
    im = Image.new('RGB', (W, 3700), PAPER)
    g = ImageDraw.Draw(im)
    def t(x, y, s, f, c=INK):
        assert x+f.getlength(s) <= R+2, ('too wide', s, x+f.getlength(s))
        g.text((x, y), s, font=f, fill=c, anchor='ls')
        return x+f.getlength(s)
    y = 60
    f = font(158, 650, True)
    for row in TITLE:
        y += 168
        x = L
        for s, c in row:
            x = t(x, y, s, f, c)
    y += 118
    t(L, y, SUB, font(66, 520), SEC)
    y += 90
    spine, x1, x2 = L+22, L+100, 1470
    day, step, date, word, name = font(84, 650), font(136, 650, True), font(68, 520), font(80, 480, True), font(136, 650, True)
    dots, top = [], y+66
    def mark(s):
        nonlocal y
        t(x1, y+96, s, day)
        w = day.getlength(s)
        g.line((x1+w+40, y+66, R, y+66), fill=INK, width=6)
        dots.append((y+66, INK))
        y += 180
    mark(STOCK)
    for i, r in enumerate(rows):
        if i == 2:
            y += 26
            mark(SIGNED)
        t(x1, y+128, curl(r['step']), step)
        t(x1, y+222, curl(r['date_on_the_card']), date, SEC)
        if r['words_before']:
            t(x2, y+62, curl(r['words_before']), word, SEC)
        w = name.getlength(r['name'])
        a, b = name.getmetrics()
        by = y+204
        g.rectangle((x2-14, by-112, x2+w+14, by+36), fill=YELLOW)
        t(x2, by, r['name'], name)
        if r['words_after']:
            if x2+w+44+word.getlength(r['words_after']) <= R:
                t(x2+w+44, by, curl(r['words_after']), word, SEC)
            else:
                t(x2, by+118, curl(r['words_after']), word, SEC)
        dots.append((y+88, RUST))
        y += 372
    g.line((spine, top, spine, dots[-1][0]), fill=RULE, width=10)
    for d, c in dots:
        q = 26 if c == RUST else 20
        g.ellipse((spine-q, d-q, spine+q, d+q), fill=c)
    y += 24
    for s in FOOT:
        y += 64
        t(L, y, s, font(49, 500), SEC)
    y += 80
    return im.crop((0, 0, W, y))


if __name__ == '__main__':
    im = draw()
    im.save(OUT/'CARD.png')
    for w in (390, 1000):
        im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS).save(OUT/f'CARD_{w}.png')
    print('ok', im.size)
