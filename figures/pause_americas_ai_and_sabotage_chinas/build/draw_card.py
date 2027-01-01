"""Draws CARD.png out of the_footnote.tsv, the_chapter.tsv, the_plans_in_the_testimony.tsv and who_pays.tsv in tables and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#cfc9ba'
YELLOW = '#ffe27a'
W, H = 3600, 4300
mx = 110
SUB = "For the case that China won't sign a deal. In a footnote, Dec. 9, 2026."
MARKED = ('(c) preparing to sabotage and steal IP from China', 'if we can sabotage them and steal their IP')
DEAL = "If a deal didn't work out, then we'd advocate for resuming development at the minimum speed needed to keep pace with China (which might be quite slow, if we can sabotage them and steal their IP)."
FOOT = ('What is fair: Both articles put diplomacy first. The chapter calls even a good Plan B "significantly worse than Plan A or Plan S", and it says that militaries prepare '
        'such options in any plan. Of the group\'s people, Daniel Kokotajlo "thinks that a good version of Plan B is unlikely", and Eli Lifland "is more optimistic". '
        'Lifland is the first of the five writers of the footnote. No paper shows that Anthropic, the bill\'s author or a giver shares the plan.')
SOURCES = "Sources: AI Futures Project, Dec. 1 and 9, 2026; AI 2040, saved Dec. 27, 2026; Senate testimony, Sept. 30, 2026; tax returns; Anthropic."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    """the words of the chapter on the card, the plans in the testimony, the money"""
    note = [r['words'] for r in table('the_footnote.tsv') if r['part'] == 'on the card'][0]
    said = []
    for r in table('the_chapter.tsv'):
        for w in r['on_the_card'].split(' | '):
            if w:
                if w not in r['words']:
                    raise ValueError('not in the chapter: ' + w)
                said.append(w)
    plans = {r['words']: (r['what_it_is'], int(r['times']), r['in_note_36']) for r in table('the_plans_in_the_testimony.tsv')}
    pay = table('who_pays.tsv')
    named = sum(int(r['dollars']) for r in pay if r['group'] == 'named')
    whole = [int(r['dollars']) for r in pay if r['group'] == 'all'][0]
    if len(said) != 10 or any(w not in FOOT for w in said[-4:] if 'risk of war' not in w):
        raise ValueError('the words of the chapter')
    if [plans[k][1] for k in ('Plan A', 'Plan S', 'Plan B', 'the word sabotage')] != [4, 1, 0, 0]:
        raise ValueError('the plans in the testimony')
    if whole != 6466209 or round(100 * named / whole) != 28 or named + int([r for r in pay if r['group'] == 'without a name'][0]['dollars']) != whole:
        raise ValueError('the money')
    if any(note.count(m) != 1 for m in MARKED + (DEAL,)):
        raise ValueError('the marked words')
    return said, plans, named, whole


def draw():
    from PIL import Image, ImageDraw, ImageFont
    said, plans, named, whole = numbers()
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

    def right(x, y, t, f, fill):
        D.text((x - D.textlength(t, font=f), y), t, font=f, fill=fill)

    def title(y, t, x=mx, x2=W - mx):
        D.line((x, y, x2, y), fill=INK, width=5)
        D.text((x, y + 26), t, font=sans(66, 700), fill=INK)

    def arrow(x1, y1, x2, y2, fill, w=12):
        """a straight line or one with a slope, with a head"""
        import math
        a = math.atan2(y2 - y1, x2 - x1)
        bx, by = x2 - 40 * math.cos(a), y2 - 40 * math.sin(a)
        D.line((x1, y1, bx, by), fill=fill, width=w)
        D.polygon([(x2, y2), (bx - 26 * math.sin(a), by + 26 * math.cos(a)), (bx + 26 * math.sin(a), by - 26 * math.cos(a))], fill=fill)

    D.text((mx, 80), 'THE PLAN OF THE GROUP BEHIND "AI 2027"', font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    D.text((mx, 206), "Pause America's AI. And China's?", font=serif(196), fill=INK)
    D.text((mx, 410), '"sabotage them and steal their IP"', font=serif(196), fill=ACCT)
    D.text((mx, 660), SUB, font=sans(62, 400), fill=SEC)
    # ---- panel 1, two places of the footnote; the words set by us, the yellow is ours
    def marked(x, y, text, mark, f, width, lh, hi):
        pos, a, b = 0, text.index(mark), text.index(mark) + len(mark)
        for line in lines(text, f, width):
            i = text.index(line, pos)
            pos = i + len(line)
            s, e = max(a, i), min(b, i + len(line))
            if s < e:
                D.rectangle((x + D.textlength(line[:s - i], font=f) - 8, y - 2, x + D.textlength(line[:e - i], font=f) + 8, y + hi), fill=YELLOW)
            D.text((x, y), line, font=f, fill=INK)
            y += lh
        return y

    top = 780
    title(top, '1  Footnote 7, two places, word for word')
    right(W - mx, top + 36, 'AI Futures Project, Dec. 9, 2026', sans(54, 700), SEC)
    f, bx = serif(84, 480), mx + 50
    D.rectangle((mx, top + 124, W - mx, top + 622), fill='white', outline=HAIR, width=3)
    D.text((bx, top + 164), 'While America asks for a deal:', font=sans(56, 600), fill=SEC)
    marked(bx + 900, top + 152, '"' + MARKED[0] + '"', MARKED[0], f, 2400, 104, 90)
    marked(bx, top + 284, '"' + DEAL + '"', MARKED[1], f, W - 2 * mx - 100, 104, 90)
    # ---- panel 2, the chapter as a falling stair
    top = top + 680
    title(top, '2  How it goes on, in their own plan')
    right(W - mx, top + 36, 'Chapter "Plan B \u2014 Sabotage" of AI 2040, a scenario', sans(54, 700), SEC)
    xs, drop, t0 = [mx, 715, 1320, 1925, 2560], 74, top + 365
    shade = ['#8d8980', '#6d6a63', '#4a4843', '#2a2928', ACC]
    ty = [t0 + drop * k for k in range(5)]
    for k in range(5):
        x1, x2 = xs[k], xs[k + 1] if k < 4 else W - mx
        D.rectangle((x1, ty[k], x2, ty[k] + 16), fill=shade[k])
        if k < 4:
            D.rectangle((x2 - 16, ty[k], x2, ty[k + 1] + 16), fill=shade[k])

    def rack(x, y, dark, w=150, h=170):
        """a rack of a data center, its foot at y"""
        D.rounded_rectangle((x, y - h, x + w, y), 10, fill=INK)
        for q in range(4):
            yy = y - h + 18 + q * 38
            D.rectangle((x + 14, yy, x + w - 14, yy + 24), fill='#3a3936')
            D.ellipse((x + w - 42, yy + 5, x + w - 28, yy + 19), fill='#3a3936' if dark else '#8fd08a')

    def missile(x, y, dx, dy, c, s=1.0):
        """the nose at x, y; it flies along dx, dy"""
        n = (dx * dx + dy * dy) ** .5
        ux, uy = dx / n, dy / n
        at = lambda a, b: (x - s * a * ux - s * b * uy, y - s * a * uy + s * b * ux)
        D.polygon([at(0, 0), at(42, 20), at(130, 20), at(130, -20), at(42, -20)], fill=c)
        D.polygon([at(100, 20), at(150, 48), at(130, 20), at(130, -20), at(150, -48), at(100, -20)], fill=c)

    # 1 two computers that shoot at each other
    y = ty[0] - 14
    for x in (mx + 30, mx + 350):
        D.rounded_rectangle((x, y - 160, x + 190, y - 34), 12, fill=INK)
        D.rectangle((x + 14, y - 146, x + 176, y - 48), fill='#e9e4d8')
        D.rectangle((x + 82, y - 34, x + 108, y - 8), fill=INK)
        D.rectangle((x + 45, y - 12, x + 145, y), fill=INK)
    arrow(mx + 226, y - 118, mx + 344, y - 118, ACC, 10)
    arrow(mx + 344, y - 70, mx + 226, y - 70, ACC, 10)
    # 2 racks without light, the cable cut
    y = ty[1] - 14
    rack(xs[1] + 40, y, True)
    rack(xs[1] + 205, y, True)
    D.line((xs[1] + 355, y - 50, xs[1] + 415, y - 50), fill=INK, width=14)
    D.line((xs[1] + 480, y - 50, xs[1] + 545, y - 50), fill=INK, width=14)
    D.line((xs[1] + 418, y - 92, xs[1] + 476, y - 8), fill=ACC, width=12)
    D.line((xs[1] + 476, y - 92, xs[1] + 418, y - 8), fill=ACC, width=12)
    # 3 a missile at a data center
    y = ty[2] - 14
    missile(xs[2] + 330, y - 135, 1, .35, ACC, 1.5)
    rack(xs[2] + 385, y, False)
    # 4 bombs on a factory
    y = ty[3] - 14
    fx = xs[3] + 120
    D.polygon([(fx, y), (fx, y - 60), (fx + 80, y - 105), (fx + 80, y - 60), (fx + 160, y - 105), (fx + 160, y - 60), (fx + 240, y - 105), (fx + 240, y - 60), (fx + 330, y - 60), (fx + 330, y)], fill=INK)
    for q in range(4):
        D.rectangle((fx + 28 + q * 76, y - 38, fx + 62 + q * 76, y - 14), fill='#e9e4d8')
    for x, z in ((fx + 40, 125), (fx + 165, 150), (fx + 290, 118)):
        missile(x, y - z, 0, 1, ACC, .85)
    # 5 the road forks
    y, x = ty[4] - 14, xs[4] + 480
    D.line((x, y, x, y - 90), fill=ACC, width=24)
    arrow(x, y - 84, x - 190, y - 190, ACC, 24)
    arrow(x, y - 84, x + 190, y - 190, ACC, 24)
    # the words under the steps
    words = [('Both sides:', said[0]), ('Then:', said[1]), ("China's forces", said[2]), ('America gets ready to', said[3])]
    for k, (a, w) in enumerate(words):
        D.text((xs[k], ty[k] + 42), a, font=sans(50, 600), fill=SEC)
        para(xs[k], ty[k] + 122, '"' + w + '"', serif(76), xs[k + 1] - xs[k] - 45, INK, 82)
    x = xs[4]
    D.text((x, ty[4] + 42), 'And at the end:', font=sans(50, 600), fill=ACCT)
    big = lines('"' + said[5] + '"', serif(196), W - mx - x)
    if len(big) != 2:
        raise ValueError('the last step')
    for k, w in enumerate(big):
        D.text((x - 4, ty[4] + 112 + 176 * k), w, font=serif(196), fill=ACCT)
    y = para(x, ty[4] + 512, 'Two "unpleasant options". The president\'s advisors want one of them. The group\'s advice: take neither, go for the deal or another good plan.', sans(50, 500), W - mx - x, INK, 62)
    D.text((mx, ty[4] + 540), '"' + said[7] + '"', font=serif(136), fill=ACCT)
    bottom = max(y, ty[4] + 700)
    # ---- panel 3, the plans in the testimony
    top = bottom + 48
    cut = 2060
    title(top, '3  What the Senate could read, Sept. 30, 2026', x2=cut)
    y = top + 140
    bw, gap, bh = 622, 42, 330
    for k, p in enumerate(('Plan A', 'Plan S', 'Plan B')):
        x = mx + k * (bw + gap)
        what, times, in36 = plans[p]
        there = times > 0
        if there != (in36 == 'yes'):
            raise ValueError('note 36')
        D.rounded_rectangle((x, y, x + bw, y + bh), 24, fill='white' if there else PAPER, outline=INK if there else ACC, width=7)
        D.text((x + 36, y + 24), p, font=serif(112), fill=INK if there else ACCT)
        if there:
            D.text((x + 36, y + 162), '"' + what + '"' if p == 'Plan S' else what, font=sans(52, 500), fill=SEC)
            D.line((x + 470, y + 88, x + 506, y + 124, x + 576, y + 44), fill=INK, width=20, joint='curve')
            D.text((x + 36, y + 238), 'in footnote 36', font=sans(52, 700), fill=INK)
        else:
            D.text((x + 36, y + 162), what, font=sans(52, 500), fill=SEC)
            D.text((x + 36, y + 226), 'not in it', font=sans(64, 800), fill=ACCT)
    y3 = para(mx, y + bh + 28, 'Footnote 36 points to the site of AI 2040. The chapter on Plan B stands on that site, and the site\'s own list of changes names it in July 2026.', sans(48, 400), cut - mx, SEC, 60)
    # ---- panel 4, the money
    x0 = cut + 120
    title(top, '4  Who pays the group', x=x0)
    y = para(x0, top + 118, f'${whole:,} in gifts and grants, 2024 and 2025', sans(50, 400), W - mx - x0, SEC, 62) + 26
    bw = W - mx - x0
    split = x0 + round(bw * named / whole)
    D.rectangle((x0, y, split - 5, y + 150), fill=SEC)
    D.rectangle((split + 5, y, W - mx, y + 150), fill=GREY)
    D.text((x0 + (split - x0) // 2, y + 90), f'{100 * named / whole:.0f}', font=serif(120), fill=PAPER, anchor='mm')
    D.text(((split + W - mx) // 2, y + 90), f'{100 - round(100 * named / whole)} of 100', font=serif(120), fill=INK, anchor='mm')
    D.text((x0, y + 168), 'with a name', font=sans(50, 700), fill=SEC)
    D.text((split + 5, y + 168), 'without a name', font=sans(50, 700), fill=INK)
    y4 = para(x0, y + 262, "The named fund's money for the group is Jaan Tallinn's.", sans(50, 600), bw, INK, 62)
    y4 = para(x0, y4 + 10, 'Anthropic, May 28, 2021: "The Series A round was led by Jaan Tallinn".', sans(50, 400), bw, INK, 62)
    # ---- the foot
    y = max(y3, y4) + 36
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    n = len(lines(FOOT, sans(46, 400), W - 2 * mx))
    if n > 5:
        raise ValueError(f'the foot has {n} lines')
    y = para(mx, y + 26, FOOT, sans(46, 400), W - 2 * mx, MUT, 59) + 8
    y = para(mx, y, SOURCES, sans(46, 600), W - 2 * mx, SEC, 59)
    print('the last line ends at', round(y), 'of', H)
    end = round(y) + 50
    if end > H:
        raise ValueError(f'the card is too long: {y}')
    return im.crop((0, 0, W, end))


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
