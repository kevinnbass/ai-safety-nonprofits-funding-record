"""Draws CARD.png out of the tables the_55 and the_forms, the two cuts chair.png and vice.png, and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#dedacd'
YELLOW = '#ffe27a'
W, H = 3600, 4300
mx = 110
HEAD = ('Europe\'s "independent" AI experts.', "17 of 55 tied to Anthropic investors' grants.")
SUB = "The European Union's expert panel against the grant lists of Dustin Moskovitz and Jaan Tallinn, two early investors in Anthropic."
WANT = ('a global agreement on limiting AI R&D automation', 'limiting and, if necessary, pausing frontier AI capability growth, until sufficient evidence demonstrates that safety is maintained')
LAW = 'without undue delay'
FOOT = ("What is fair: grants are legal and public, and most members have none of these ties. No paper that we have says that a donor asked the panel for anything. The panel also wrote questions to "
        "Anthropic. The fund's list shows recommended sums, and it doesn't say who recommended whom. Counted: lines after May 28, 2021 for a group that the expert leads, works at or advises, by the EU's own "
        "biography, or for the expert by name. Coefficient Giving, where Moskovitz's grants go out, has other donors, too.")
SOURCES = "Sources: European Commission, the panel's page, opinion and file of the experts, Dec. 27, 2026; Regulation 2025/454, article 12; Coefficient Giving; Survival and Flourishing Fund."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    people = table('the_55.tsv')
    forms = table('the_forms.tsv')
    if [int(r['place']) for r in people] != list(range(1, 56)):
        raise ValueError('the list')
    hot = sum(r['on_a_list'] == 'yes' for r in people)
    if HEAD[1].split()[:3] != [str(hot), 'of', str(len(people))]:
        raise ValueError('the headline')
    return people, hot, len(forms)


def surname(n):
    two = {'Seán Ó hÉigeartaigh': 'Ó hÉigeartaigh', 'José Hernández-Orallo': 'Hernández-Orallo'}
    return two.get(n, n.split()[-1])


def draw():
    from PIL import Image, ImageDraw, ImageFont
    people, hot, forms = numbers()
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

    def lines(t, f, width):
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
        for line in lines(t, f, width):
            D.text((x, y), line, font=f, fill=fill)
            y += lh
        return y

    def title(y, t, x=mx, x2=W - mx):
        D.line((x, y, x2, y), fill=INK, width=5)
        D.text((x, y + 26), t, font=sans(62, 700), fill=INK)

    def fit(t, name, size, weight, width):
        while D.textlength(t, font=font(name, size, weight)) > width:
            size -= 1
        return font(name, size, weight)

    D.text((mx, 80), 'WHO POLICES AI IN EUROPE?', font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    D.text((mx, 206), HEAD[0], font=serif(182), fill=INK)
    D.text((mx, 398), HEAD[1], font=fit(HEAD[1], 'newsreader.woff2', 182, 640, W - 2 * mx), fill=ACCT)
    y = para(mx, 634, SUB, sans(58, 400), W - 2 * mx, SEC, 74)
    # ---- panel 1: the 55, in the EU's own order
    top = y + 36
    title(top, "1  All 55, in the order of the EU's list. In color: a tie to one of the two lists")
    cols, gap = 8, 18
    pw = (W - 2 * mx - (cols - 1) * gap) // cols
    ph = 148
    gy = top + 136
    for r in people:
        k = int(r['place']) - 1
        x, yy = mx + (k % cols) * (pw + gap), gy + (k // cols) * (ph + gap)
        if r['on_a_list'] == 'yes':
            top2 = r['name'] in ('Seán Ó hÉigeartaigh', 'Nicolas Moës')
            D.rectangle((x, yy, x + pw, yy + ph), fill=ACCT if top2 else ACC)
            D.text((x + 20, yy + 18), surname(r['name']), font=fit(surname(r['name']), 'inter.woff2', 50, 700, pw - 40), fill='white')
            more = {'Seán Ó hÉigeartaigh': 'THE CHAIR', 'Nicolas Moës': 'THE VICE-CHAIR'}.get(r['name'], r['label_on_the_card'])
            D.text((x + 20, yy + 82), more, font=sans(46, 700 if top2 else 400), fill='white')
        else:
            D.rectangle((x, yy, x + pw, yy + ph), fill=GREY)
    rows = -(-len(people) // cols)
    y = gy + rows * (ph + gap) - gap
    # ---- panel 2: the two at the top, cuts of the fund's own pages
    top = y + 56
    title(top, "2  The two at the top, on the web pages of the fund that hands out Tallinn's money")
    y = top + 132
    lw = 1500
    a = Image.open(O / 'build' / 'chair.png').convert('RGB')
    s = lw / a.width
    a = a.resize((lw, round(a.height * s)), Image.LANCZOS)
    D.text((mx, y), 'The chair helped to decide who gets the money, 2025', font=sans(50, 700), fill=ACCT)
    D.rectangle((mx - 3, y + 80, mx + lw + 3, y + 86 + a.height), outline=HAIR, width=3, fill='white')
    im.paste(a, (mx, y + 83))
    rx = mx + lw + 70
    rw = W - mx - rx
    D.text((rx, y), "The vice-chair's think tank is on the list, 2026", font=sans(50, 700), fill=ACCT)
    b = Image.open(O / 'build' / 'vice.png').convert('RGB')
    left, money = b.crop((56, 40, 1510, 590)), b.crop((2250, 40, 3010, 590))
    b2 = Image.new('RGB', (left.width + money.width + 20, left.height), 'white')
    b2.paste(left, (0, 0))
    b2.paste(money, (left.width + 20, 0))
    b2 = b2.resize((rw, round(b2.height * rw / b2.width)), Image.LANCZOS)
    D.rectangle((rx - 3, y + 80, rx + rw + 3, y + 86 + b2.height), outline=HAIR, width=3, fill='white')
    im.paste(b2, (rx, y + 83))
    y = max(y + 86 + a.height, y + 86 + b2.height)
    # ---- panel 3: what they want, and the forms
    top = y + 56
    title(top, '3  What the panel wants, Dec. 17, 2026', mx, mx + 1640)
    yy = top + 130
    f = serif(92, 600)
    for w in WANT:
        for i, line in enumerate(lines('"' + w + '"', f, 1600)):
            D.rectangle((mx - 6, yy + 4, mx + D.textlength(line, font=f) + 6, yy + 98), fill=YELLOW)
            D.text((mx, yy), line, font=f, fill=INK)
            yy += 106
        yy += 26
    x3 = mx + 1720
    title(top, "4  Six forms of interests for 60 experts", x3)
    sw, sh, sg = 72, 92, 14
    n = 20
    zy = top + 136
    for k in range(60):
        x, z = x3 + (k % n) * (sw + sg - 4), zy + (k // n) * (sh + sg)
        D.rectangle((x, z, x + sw - 6, z + sh), fill=ACC if k < forms else 'white', outline=ACC if k < forms else '#bdb8aa', width=3)
        if k < forms:
            for q in range(4):
                D.line((x + 12, z + 20 + q * 18, x + sw - 18, z + 20 + q * 18), fill='white', width=5)
    z = zy + 3 * (sh + sg) + 14
    z = para(x3, z, 'The EU\'s own rule: every expert\'s form goes on a public website "' + LAW + '". In the file on the panel\'s page there were six on Dec. 27, 2026. The chair\'s and the vice-chair\'s aren\'t there.', sans(48, 400), W - mx - x3, INK, 63)
    y = max(yy, z) + 20
    # ---- the foot
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    k = len(lines(FOOT, sans(46, 400), W - 2 * mx))
    if k > 6:
        raise ValueError(f'the foot has {k} lines')
    y = para(mx, y + 26, FOOT, sans(46, 400), W - 2 * mx, MUT, 59) + 8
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
