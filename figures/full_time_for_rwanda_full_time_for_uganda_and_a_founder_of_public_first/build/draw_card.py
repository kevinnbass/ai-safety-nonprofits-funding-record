"""Draws CARD.png out of tables/the_six_forms.tsv, twelve_former_members.tsv, the_firms_20_forms.tsv, money_by_half_year.tsv and officers_2025.tsv, the five cuts and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, GREY, ACC, ACCT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#cfc9ba', '#c96442', '#9a3e20'
W, H = 3600, 4180
mx = 110
SUB = 'Chris Stewart, a former congressman, on forms for the Justice Department.'
MONEY = "Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its money can't be used to influence elections."
FOOT = "What is fair: A tick on a form isn't a time sheet, and one employee of the firm ticked full time for all five clients. A second Rwanda form, of June 25, has the same tick. Such work is legal once it's registered, and this work was registered. No paper that we read says that a foreign client paid Public First Action or steered it. The return is for 2025, before Anthropic's money and before the full-time forms."
SOURCES = "Sources: Justice Department, register no. 7404 and 11 forms at other firms; Form 990-EZ of the group for 2025; Anthropic, Feb. 12 and July 21, 2026."
STRIP = '12 former members of Congress, one such form each, 2026'
ROWS = (('Turkey', 'Turkey', 'turkey'), ('Azerbaijan', 'Azerbaijan', 'azerbaijan'), ("Taiwan's office in Washington", "Taiwan's office", 'taiwan'), ('Rwanda', 'Rwanda', 'rwanda'), ('Uganda', 'Uganda', 'uganda'))
MARK = {'full time basis': (238, 80, 712, 164), 'part time basis': (1437, 80, 1922, 164)}  # the yellow in the cuts
MONTH = ['', 'Jan.', 'Feb.', 'Mar.', 'Apr.', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    """day and tick of the first form for each client, the money by client, the hours of the treasurer"""
    F = table('the_six_forms.tsv')
    first = {}
    for r in F:
        first.setdefault(r['client'], (r['day'], r['item_13']))
    if len(F) != 6 or [first[c][1] for c, *_ in ROWS] != ['part time basis'] * 3 + ['full time basis'] * 2 or [r['item_13'] for r in F if r['client'] == 'Rwanda'] != ['full time basis'] * 2:
        raise ValueError('the ticks')
    M = table('money_by_half_year.tsv')
    cash = {c: sum(int(r[c]) for r in M) for c in ('Azerbaijan', 'Turkey', "Taiwan's office in Washington", 'Rwanda')}
    if sum(cash.values()) != sum(int(r['total_as_printed']) for r in M):
        raise ValueError('the money')
    t = [r for r in table('officers_2025.tsv') if r['office'] == 'Treasurer']
    if len(t) != 1 or t[0]['name'] != 'Chris Stewart':
        raise ValueError('the treasurer')
    N = [r['item_13'] for r in table('twelve_former_members.tsv')]
    full = [r['name'] for r in table('twelve_former_members.tsv') if r['item_13'] == 'full time basis']
    if len(N) != 12 or N.count('part time basis') != 11 or full != ['Chris Stewart']:
        raise ValueError('the twelve')
    G = table('the_firms_20_forms.tsv')
    if not any(len({r['client'] for r in G if r['who'] == w}) == 5 and {r['item_13'] for r in G if r['who'] == w} == {'full time basis'} and {r['item_9_connection_with_the_firm'] for r in G if r['who'] == w} == {'employee'} for w in {r['who'] for r in G}):
        raise ValueError('no employee with full time for all five clients')
    return first, cash, N, int(t[0]['average_hours_a_week_devoted_to_position']), int(t[0]['compensation'])


def draw():
    from PIL import Image, ImageChops, ImageDraw, ImageFont
    first, cash, twelve, hours, pay = numbers()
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

    def rule(y, title):
        D.line((mx, y, W - mx, y), fill=INK, width=5)
        D.text((mx, y + 26), title, font=sans(66, 700), fill=INK)

    D.text((mx, 80), 'A FOUNDER OF PUBLIC FIRST ACTION AND THE FOREIGN AGENTS REGISTER', font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    for z, q, c, size in (('Full time for Rwanda. Full time for Uganda.', 204, INK, 160), ("Then there's AI.", 388, ACCT, 236)):
        if D.textlength(z, font=serif(size)) > W - 2 * mx:
            raise ValueError('the headline is too wide')
        D.text((mx, q), z, font=serif(size), fill=c)
    D.text((mx, 676), SUB, font=sans(66, 400), fill=SEC)
    # ---- panel 1, the five cuts
    y = 804
    rule(y, '1  Question 13: how much of your time?')
    y += 164
    cx, cw = 900, W - mx - 900
    for client, name, file in ROWS:
        day, tick = first[client]
        full = tick == 'full time basis'
        c = Image.open(O / 'build' / f'line13_{file}.png').convert('RGB')
        m = Image.new('RGB', c.size, 'white')
        ImageDraw.Draw(m).rectangle(MARK[tick], fill='#ffe27a')
        c = ImageChops.multiply(c, m).resize((cw, round(c.size[1] * cw / c.size[0])), Image.LANCZOS)
        h, up = 212, (212 - c.size[1]) // 2
        D.rectangle((cx, y, cx + cw, y + h), fill='white')
        if full:
            D.rectangle((mx, y, mx + 16, y + h), fill=ACC)
        im.paste(c, (cx, y + up + 2))
        D.rectangle((cx, y, cx + cw, y + h), outline=ACC if full else HAIR, width=6 if full else 3)
        x = mx + (44 if full else 0)
        D.text((x, y - (24 if full else 14)), name, font=serif(112 if full else 96), fill=ACCT if full else INK)
        t = tick.replace(' basis', '').capitalize()
        D.text((x, y + 116), t, font=sans(64, 700), fill=ACCT if full else SEC)
        D.text((x + D.textlength(t, font=sans(64, 700)) + 26, y + 126), f'{MONTH[int(day[5:7])]} {int(day[8:])}, {day[:4]}', font=sans(52, 400), fill=SEC)
        y += h + 38
    # ---- the strip, twelve squares
    y += 20
    rule(y, STRIP)
    y += 134
    side, step = 160, 178
    x1 = mx + 11 * step + 70
    for k, t in enumerate(sorted(twelve, key=lambda t: t[0] == 'f')):
        a = mx + k * step if t[0] == 'p' else x1
        D.rectangle((a, y, a + side, y + side), fill=GREY if t[0] == 'p' else ACC)
    y += side + 14
    D.text((mx, y), f"{twelve.count('part time basis')} ticked part time", font=serif(104), fill=INK)
    D.text((x1, y), f"{twelve.count('full time basis')} ticked full time: Stewart", font=serif(104), fill=ACCT)
    if x1 + D.textlength('1 ticked full time: Stewart', font=serif(104)) > W - mx:
        raise ValueError('the strip is too wide')
    # ---- panel 2, the money
    y += 176
    total = sum(cash.values())
    rule(y, f'2  What the firm reported: ${total:,} in two years')
    y += 138
    x, wide = mx, W - 2 * mx
    look = {'Azerbaijan': ('#4a4843', 'white'), 'Turkey': ('#8d887c', 'white'), "Taiwan's office in Washington": (GREY, INK), 'Rwanda': (ACC, None)}
    for k, (c, v) in enumerate(cash.items()):
        e = W - mx if k == len(cash) - 1 else x + round(wide * v / total)
        fill, ink = look[c]
        D.rectangle((x, y, e - 5, y + 190), fill=fill)
        if ink:
            D.text((x + 28, y + 22), c.replace(' in Washington', ''), font=sans(56, 600), fill=ink)
            D.text((x + 28, y + 92), f'${v:,}', font=sans(62, 700), fill=ink)
        else:
            t = f'{c} ${v:,}'
            D.text((W - mx - D.textlength(t, font=sans(56, 700)), y + 206), t, font=sans(56, 700), fill=ACCT)
        x = e
    D.text((mx, y + 208), "June 2024 to May 2026, by Skyline Capitol. Uganda isn't in it: that work began in July 2026.", font=sans(52, 400), fill=SEC)
    # ---- panel 3, the hours
    y += 334
    rule(y, '3  And the group for which Anthropic announced $40 million')
    y += 136
    big = f'{hours} hours a week'
    D.text((mx, y), big, font=serif(230), fill=ACCT)
    bx = mx + round(D.textlength(big, font=serif(230))) + 90
    D.text((bx, y + 58), 'Chris Stewart, treasurer', font=sans(66, 700), fill=INK)
    D.text((bx, y + 142), f'Pay: ${pay}. By the tax return of Public First', font=sans(56, 400), fill=SEC)
    D.text((bx, y + 208), 'Action for 2025 (typeset from its data file)', font=sans(56, 400), fill=SEC)
    y = para(mx, y + 316, MONEY, sans(60, 400), W - 2 * mx, INK, 80)
    # ---- the foot
    y += 34
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 26, FOOT, sans(48, 400), W - 2 * mx, SEC, 64) + 6
    y = para(mx, y, SOURCES, sans(48, 600), W - 2 * mx, SEC, 60)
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
