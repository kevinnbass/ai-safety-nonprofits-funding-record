"""Draws CARD.png out of the tables the_three_posts, the_list_square_by_square, the_sums and what_they_say, and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#cfc9ba'
YELLOW = '#ffe27a'
W, H = 3600, 4300
mx = 110
SUB = 'Dustin Moskovitz, co-founder of Facebook, in posts of 2026.'
FOOT = ("What is fair: Tegmark names no donor and no sum. No paper that we have names a group that kept quiet. Moskovitz writes that the shares bring \"no personal benefit\", and that the money "
        "helps groups that want to slow AI down. The three posts on top don't name the foundation. The fund has other donors, too. Jaan Tallinn, one of the five directors of Tegmark's own "
        "institute, led Anthropic's round of 2021. The list shows commitments, not payments.")
SOURCES = 'Sources: Bluesky; Coefficient Giving, list read Dec. 21, 2026; Fortune; Pod Save America; X; 80,000 Hours; MisAnthropic Statement.'
WAVE = 'is itself a beneficiary of that wave (via Anthropic and a number of other investments)'
MONTH = ('', 'Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.')


def day(s):
    return f'{MONTH[int(s[5:7])]} {int(s[8:10])}, {s[:4]}'


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    """the three posts, the squares, the two sums, the three voices"""
    posts = table('the_three_posts.tsv')
    squares = table('the_list_square_by_square.tsv')
    sums = {r['group']: r for r in table('the_sums.tsv')}
    said = table('what_they_say.tsv')
    wave = table('the_foundation.tsv')[1]
    if wave['day'] != '2026-08-26' or WAVE not in wave['sentence']:
        raise ValueError('the post of August')
    if len(posts) != 3 or any(p['sentence_on_the_card'].count(p['in_yellow']) != 1 for p in posts):
        raise ValueError('the posts')
    if [int(r['place']) for r in squares] != list(range(1, len(squares) + 1)):
        raise ValueError('the squares')
    return posts, squares, sums, said


def draw():
    from PIL import Image, ImageDraw, ImageFont
    posts, squares, sums, said = numbers()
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

    D.text((mx, 80), 'WHO PAYS THE AI SAFETY PEOPLE?', font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    D.text((mx, 206), '"Almost the entire field" of AI safety.', font=serif(196), fill=INK)
    D.text((mx, 410), 'One donor. And Anthropic shares.', font=serif(196), fill=ACCT)
    D.text((mx, 660), SUB, font=sans(62, 400), fill=SEC)
    # ---- panel 1, three posts; the words set by us, the yellow is ours

    def marked(x, y, text, mark, f, width, lh, hi):
        pos, a, b = 0, text.index(mark), text.index(mark) + len(mark)
        for line in lines(text, f, width):
            i = text.index(line, pos)
            pos = i + len(line)
            s, e = max(a, i), min(b, i + len(line))
            if s < e:
                D.rectangle((x + D.textlength(line[:s - i], font=f) - 6, y - 2, x + D.textlength(line[:e - i], font=f) + 6, y + hi), fill=YELLOW)
            D.text((x, y), line, font=f, fill=INK)
            y += lh
        return y

    top = 790
    title(top, "1  The donor's own words, on Bluesky")
    y, gap = top + 136, 36
    widths = [860, 1110, W - 2 * mx - 860 - 1110 - 2 * gap]
    f = serif(88, 500)
    tall = max(len(lines('"' + p['sentence_on_the_card'] + '"', f, w - 90)) for p, w in zip(posts, widths))
    box = 124 + tall * 104 + 30
    x = mx
    for p, w in zip(posts, widths):
        D.rectangle((x, y, x + w, y + box), fill='white', outline=HAIR, width=3)
        D.text((x + 45, y + 32), day(p['day']), font=sans(56, 700), fill=ACCT)
        marked(x + 45, y + 124, '"' + p['sentence_on_the_card'] + '"', p['in_yellow'], f, w - 90, 104, 94)
        x += w + gap
    # ---- panel 2, where the money goes
    top = y + box + 56
    title(top, '2  Where the money goes')
    money = sum(int(r['dollars']) for r in squares)
    n = len(squares)
    cols, sq, step = 33, 46, 55
    nrows = -(-n // cols)
    gx = W - mx - cols * step + step - sq
    gy = top + 368
    D.text((gx - 6, top + 116), f'${money / 1e9:.2f} billion', font=serif(190), fill=INK)
    wx = gx - 6 + D.textlength(f'${money / 1e9:.2f} billion', font=serif(190)) + 40
    D.text((wx, top + 158), f'to {n} recipients', font=sans(62, 700), fill=SEC)
    D.text((wx, top + 240), 'committed to AI since 2015', font=sans(48, 400), fill=SEC)
    foot2 = gy + nrows * step
    spot = {}
    for r in squares:
        k = int(r['place']) - 1
        cx, cy = gx + (k % cols) * step, foot2 - (k // cols + 1) * step
        who = r['recipient_if_this_page_names_it']
        hot = who in ('MIRI', 'Center for AI Safety')
        D.rectangle((cx, cy, cx + sq, cy + sq), fill=ACC if hot else '#8d8980')
        if hot:
            spot[who] = (cx + sq // 2, cy + sq)
    if len(spot) != 2:
        raise ValueError('the two squares')
    # the two that signed
    ly = foot2 + 70
    names = (('MIRI', 'Machine Intelligence Research Institute (MIRI)', gx, 'MIRI', 'Machine Intelligence Research Institute'), ('Center for AI Safety', 'Center for AI Safety', gx + 960, 'Center for AI Safety', 'It published the statement'))
    for key, group, lx, label, more in names:
        sx, sy = spot[key]
        ex = lx + 560 if key == 'MIRI' else lx + 280
        D.line((sx, sy, sx, sy + 26, ex, sy + 26, ex, ly + 6), fill=ACC, width=7)
        s = sums[group]
        D.text((lx, ly + 14), label, font=sans(62, 700), fill=ACCT)
        D.text((lx, ly + 92), more, font=sans(46, 400), fill=SEC)
        D.text((lx, ly + 152), f"${int(s['dollars']) / 1e6:.1f} million, last one {MONTH[int(s['last'][5:7])]} {s['last'][:4]}", font=sans(50, 400), fill=INK)
    D.text((gx, ly + 232), 'Their leaders signed against Anthropic all the same.', font=sans(56, 700), fill=INK)
    # the donor and the shares
    mid = gy + (nrows * step) // 2
    r0, cx = 250, 1190
    D.ellipse((cx - r0, mid - r0, cx + r0, mid + r0), fill=INK)
    for k, (w, ff) in enumerate((('One', serif(150)), ('donor', serif(150)))):
        D.text((cx, mid - 66 + 134 * k), w, font=ff, fill=PAPER, anchor='mm')
    ax2 = mx + 620
    D.rounded_rectangle((mx, mid - r0, ax2, mid + r0), 26, fill=ACC)
    D.text(((mx + ax2) // 2, mid - 70), 'Anthropic', font=serif(112), fill='white', anchor='mm')
    D.text(((mx + ax2) // 2, mid + 50), 'shares, invested', font=sans(56, 600), fill='white', anchor='mm')
    D.text(((mx + ax2) // 2, mid + 122), 'in May 2021', font=sans(56, 600), fill='white', anchor='mm')
    arrow(cx - r0 - 14, mid, ax2 + 18, mid, ACC, 26)
    arrow(cx + r0 + 14, mid, gx - 24, mid, INK, 26)
    z = para(mx, ly + 14, 'Grants go out through the fund Coefficient Giving. Most of the money it has given away came from Moskovitz and Cari Tuna.', sans(48, 400), 1480, INK, 60)
    z = para(mx, z + 10, 'August 26, 2026, on the new money from AI: Good Ventures', sans(48, 700), 1480, ACCT, 60)
    para(mx, z, '"' + WAVE + '".', sans(48, 700), 1480, INK, 60)
    # ---- panel 3, three voices
    top = ly + 420
    title(top, '3  What they say about it')
    who = {'Max Tegmark': ('MIT professor, on Pod Save America', 'On Anthropic and "the opposition":'),
           'Dan Hendrycks': ('Center for AI Safety, on X', 'On "numerous" groups that agreed:'),
           'Holden Karnofsky': ('once head of the fund, now at Anthropic', "On taking the fund's money:")}
    gap = 60
    w = (W - 2 * mx - 2 * gap) // 3
    end = 0
    for k, r in enumerate(said):
        x = mx + k * (w + gap)
        y = top + 132
        D.text((x, y), r['who'], font=sans(60, 700), fill=INK)
        D.text((x, y + 78), who[r['who']][0], font=sans(48, 400), fill=SEC)
        D.text((x, y + 142), day(r['day']), font=sans(48, 400), fill=SEC)
        D.text((x, y + 226), who[r['who']][1], font=sans(48, 600), fill=ACCT)
        end = max(end, para(x, y + 300, '"' + r['words_on_the_card'] + '"', serif(86, 600), w, INK, 96))
        if k:
            D.line((x - gap // 2, y + 8, x - gap // 2, y + 670), fill=HAIR, width=4)
    # ---- the foot
    y = end + 44
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    k = len(lines(FOOT, sans(46, 400), W - 2 * mx))
    if k > 5:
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
