"""Draws CARD.png out of tables/the_41_forms.tsv, the_station_that_asked.tsv and who_runs_it_by_its_own_papers.tsv, the three cuts and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20'
W, H = 3600, 4300
mx = 110
SUB = 'Forms from TV stations and cable companies for the ads of Public First Action, February to August 2026.'
MONEY = "Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its money can't be used to influence elections. No filing says whose money paid for the ads."
FOOT = "What is fair: Ad buyers filled in 39 of the forms, the station KSHB two. The 38 of the summer's ad buyer have only six combinations of day and subject, so they look like copies of a few. By law, keeping the list is the station's job. The group's leaders stand on its tax return and at the Federal Election Commission. Watchdogs have found short lists at groups of both parties. We hold no forms of other big groups to compare with."
SOURCES = "Sources: the stations' public files at the FCC (41 forms); the group's Form 990-EZ for 2025; Anthropic, Feb. 12 and July 21, 2026."
# the yellow marks in the cuts, out of build/make_crop.py and by eye: "ALL", then the answer
BOXES = (('box_feb_11.png', 'Feb. 11, 2026, a cable company', ((131, 22, 251, 116), (30, 222, 1316, 294))),
         ('box_july_2.png', 'July 2, 2026, KCTV, Kansas City', ((131, 22, 251, 116), (30, 222, 941, 294))))
ASK = ('kshb_july_9.png', ((12, 9, 3010, 130), (12, 137, 1722, 258)))


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    """the groups of squares, the next paper of KSHB, the officers"""
    F = table('the_41_forms.tsv')
    dark = [r['who_is_named'] != 'only a custodian of records' for r in F]
    if len(F) != 41 or dark != [True] + [False] * 40 or [r['day'] for r in F] != sorted(r['day'] for r in F):
        raise ValueError('not one form and then forty')
    if sum(r['filled_in_by'].startswith('Total') for r in F) != 38 or len({(r['day'], r['subject_of_the_ad']) for r in F if r['filled_in_by'].startswith('Total')}) != 6 or sum(r['filled_in_by'].startswith('KSHB') for r in F) != 2:
        raise ValueError('not 38 forms with six combinations and two of KSHB')
    n = {m: sum(r['day'][:7] == m for r in F) for m in ('2026-02', '2026-06', '2026-07', '2026-08')}
    K = table('the_station_that_asked.tsv')
    if [r['day_on_the_paper'] for r in K] != ['2026-07-02', '2026-07-09', '2026-07-13'] or K[2]['who_is_named'] != 'only a custodian of records':
        raise ValueError('the papers of KSHB')
    who = {r['title_or_role']: r['name'] for r in table('who_runs_it_by_its_own_papers.tsv') if r['paper'].startswith('tax return')}
    return n, who


def draw():
    from PIL import Image, ImageChops, ImageDraw, ImageFont
    n, who = numbers()
    im = Image.new('RGB', (W, H), PAPER)
    D = ImageDraw.Draw(im)

    def font(name, size, weight):
        f = ImageFont.truetype(str(O / 'build' / 'fonts' / name), size)
        v = []
        for q in f.get_variation_axes():
            a = q['name'].decode() if isinstance(q['name'], bytes) else q['name']
            v.append(weight if 'eight' in a else min(max(size, q['minimum']), q['maximum']))
        f.set_variation_by_axes(v)
        return f

    serif = lambda s: font('newsreader.woff2', s, 640)
    sans = lambda s, w: font('inter.woff2', s, w)

    def para(x, y, t, f, width, fill, lh):
        cur = ''
        for z in t.split() + [None]:
            k = (cur + ' ' + (z or '')).strip()
            if z is None or D.textlength(k, font=f) > width:
                D.text((x, y), cur, font=f, fill=fill)
                y += lh
                cur = z
            else:
                cur = k
        return y

    def rule(y, title, x0=mx, x1=W - mx):
        D.line((x0, y, x1, y), fill=INK, width=5)
        D.text((x0, y + 26), title, font=sans(64, 700), fill=INK)

    def cut(name, marks, x, y, width):
        """a piece of a paper with its yellow marks, on white with a thin edge; gives back where it ends"""
        c = Image.open(O / 'build' / name).convert('RGB')
        m = Image.new('RGB', c.size, 'white')
        for b in marks:
            ImageDraw.Draw(m).rectangle(b, fill='#ffe27a')
        c = ImageChops.multiply(c, m)
        c = c.resize((width, round(c.size[1] * width / c.size[0])), Image.LANCZOS)
        im.paste(c, (x, y))
        return y + c.size[1]

    D.text((mx, 80), 'WHO RUNS THE GROUP BEHIND THE ADS?', font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    for z, q, c, size in (('"List ALL" of the leaders.', 196, INK, 186), ('40 of 41 forms name the bookkeeper.', 400, ACCT, 186)):
        if D.textlength(z, font=serif(size)) > W - 2 * mx:
            raise ValueError('the headline is too wide')
        D.text((mx, q), z, font=serif(size), fill=c)
    D.text((mx, 648), SUB, font=sans(62, 400), fill=SEC)
    # ---- panel 1, the two boxes
    y = 768
    rule(y, '1  Same form, same question, two answers')
    y += 126
    for (name, label, marks), c in zip(BOXES, (SEC, ACCT)):
        D.text((mx, y), label, font=sans(56, 700), fill=c)
        y = cut(name, marks, mx, y + 78, W - 2 * mx) + 34
    # ---- panel 2, the squares
    y += 6
    rule(y, '2  From June 30 on, all 40 name only a custodian of records')
    y += 136
    s, g, x = 100, 14, mx
    for m, name, cols in (('2026-02', 'Feb. 11', 1), ('2026-06', 'June 30', 4), ('2026-07', 'July 2 to 13', 12), ('2026-08', 'Aug. 4 to 17', 5)):
        k = n[m]
        for i in range(k):
            a, b = x + (i % cols) * (s + g), y + (i // cols) * (s + g)
            D.rectangle((a, b, a + s, b + s), fill=INK if m == '2026-02' else ACC)
        D.text((x, y + 2 * s + g + 16), f'{name}: {k}', font=sans(54, 700), fill=INK if m == '2026-02' else ACCT)
        if m == '2026-02':
            para(x + s + 26, y - 6, 'names the president and the treasurer', sans(50, 400), 330, INK, 60)
            x += 610
        else:
            x += cols * (s + g) + 130
    y += 2 * s + g + 108
    y = para(mx, y, MONEY, sans(52, 400), W - 2 * mx, INK, 68)
    # ---- panels 3 and 4
    y += 30
    x4 = 2480
    rule(y, '3  One station asked', mx, x4 - 90)
    t = 'KSHB, Kansas City, July 9, 2026'
    D.text((x4 - 90 - D.textlength(t, font=sans(52, 700)), y + 36), t, font=sans(52, 700), fill=SEC)
    rule(y, '4  Who runs it', x4)
    wide = x4 - 90 - mx
    D.rectangle((mx, y + 130, mx + wide, y + 130 + round(525 * (wide - 40) / 3255) + 36), fill='white', outline=HAIR, width=3)
    e = cut(ASK[0], ASK[1], mx + 20, y + 148, wide - 40) + 42
    D.text((mx, e), 'Its next form, July 13: the same one name.', font=sans(62, 700), fill=ACCT)
    b = y + 112
    D.text((x4, b), 'by its own tax return for 2025', font=sans(52, 400), fill=SEC)
    b += 84
    for role in ('President', 'Treasurer'):
        D.text((x4, b), role, font=sans(50, 400), fill=SEC)
        D.text((x4, b + 68), who[role], font=serif(98), fill=INK)
        b += 194
    D.text((x4, b), 'and a secretary', font=sans(50, 400), fill=SEC)
    # ---- the foot
    y = max(e + 76, b + 60) + 30
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 26, FOOT, sans(46, 400), W - 2 * mx, MUT, 60) + 6
    y = para(mx, y, SOURCES, sans(46, 600), W - 2 * mx, SEC, 60)
    print('the last line ends at', round(y), 'of', H)
    if y >= H - 25:
        raise ValueError(f'the card is too long: {y}')
    return im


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
        k = difference(card)
        print(k, 'pixels differ')
        print('card: FAIL' if k else 'card: PASS')
        sys.exit(1 if k else 0)
