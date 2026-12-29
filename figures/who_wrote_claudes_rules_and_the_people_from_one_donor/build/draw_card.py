"""Draws CARD.png out of the tables the_six_names, one_report_of_september_2020 and the_13_people, the fonts and the crop in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#cfc9ba'
W, H = 3600, 5200
mx = 110
KICK = "ANTHROPIC, AND THE DONOR GROUP OF ITS EARLY INVESTOR DUSTIN MOSKOVITZ"
HEAD = ("4 of 6 people behind Claude's", 'rules had ties to one donor.')
SUB = "The donor group was called Open Philanthropy, today it's Coefficient Giving. Claude's constitution says what Claude should value and what it may never do."
SIX = (('Joe Carlsmith', 'lead author in January and December 2026', "on the donor's staff until October 31, 2025"), ('Holden Karnofsky', 'significant contributions', 'co-founded it and helped to run it until July 2023'),
       ('Chris Olah', 'significant contributions', 'technical adviser in 2016'), ('Jared Kaplan', 'significant contributions', '$55,000 for research, and an expert for its report of 2020'),
       ('Amanda Askell', 'lead author, wrote most of January\'s version', "no tie in the donor's lists"), ('Harvey Lederman', 'significant contributions', "no tie in the donor's lists"))
FOOT = ("The six: the two lead authors and the four with \"significant contributions\" in Anthropic's own credits of December 2026. On the cover of January 2026 it was four of five. Anthropic says that more than 100 people from outside gave feedback on the constitution. Kaplan's grant went to Johns Hopkins University. Karnofsky is married to Daniela Amodei, Anthropic's president. "
        "13 people: with papers for both sides; there may be more. OpenAI had $30 million from the same donor in 2017, and Karnofsky joined its board with it. The donor printed most of these ties itself. No paper shows that a tie got anybody a job. Moskovitz: \"Our Anthropic shares are entirely in our foundation - no personal benefit.\"")
SOURCES = "Sources: Anthropic, Claude's constitution of January and December 2026, and its prospectus; Open Philanthropy, report of September 11, 2020, team pages and grants; the people's own pages; Vox; the New York Times in the Indian Express."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    six, people, report = (table(n + '.tsv') for n in ('the_six_names', 'the_13_people', 'one_report_of_september_2020'))
    tied = {r['name'] for r in six if not r['tie_to_open_philanthropy'].startswith('none')}
    if (len(six), len(tied), len(people), len(report)) != (6, 4, 13, 7) or {a for a, _, c in SIX if not c.startswith('no tie')} != tied or {a for a, *_ in SIX} != {r['name'] for r in six}:
        raise ValueError('the numbers of the card')
    return people, report


def draw():
    from PIL import Image, ImageDraw, ImageFont
    people, report = numbers()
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

    D.text((mx, 80), KICK, font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    z = 236
    while max(D.textlength(t, font=serif(z)) for t in HEAD) > W - 2 * mx:
        z -= 2
    D.text((mx, 200), HEAD[0], font=serif(z), fill=INK)
    D.text((mx, 200 + round(z * 1.08)), HEAD[1], font=serif(z), fill=ACCT)
    y = para(mx, 200 + round(z * 2.28), SUB, sans(54, 400), W - 2 * mx, SEC, 72)
    # 1 the six names
    top = y + 34
    title(top, "1  The six names in Anthropic's credits, and the donor")
    y = top + 134
    gap = 36
    bw, bh = (W - 2 * mx - 2 * gap) // 3, 306
    for i, (a, b, c) in enumerate(SIX):
        x, yy = mx + (i % 3) * (bw + gap), y + (i // 3) * (bh + gap)
        hot = not c.startswith('no tie')
        D.rectangle((x, yy, x + bw, yy + bh), fill=ACC if hot else '#efebdf')
        ink, sub = ('#ffffff', '#fbe9e0') if hot else (INK, SEC)
        D.text((x + 32, yy + 24), a, font=sans(62, 700), fill=ink)
        D.text((x + 32, yy + 104), b, font=sans(46, 500), fill=sub)
        para(x + 32, yy + 172, c, sans(50, 600), bw - 60, ink, 62)
    y += 2 * bh + gap
    # 2 one report
    top = y + 44
    title(top, '2  One report of the donor, September 2020: seven people in it had a role at Anthropic later')
    y0 = top + 136
    lw = 1620
    y = y0
    said = ('wrote it', 'thanked "for prompting the investigation"', 'thanked as an outside expert', 'thanked for "help and discussion"', 'thanked for "comments"', 'thanked for "comments"', 'thanked for "comments"')
    for r, t, s in zip(report, ("now lead author of Claude's rules", 'four months later co-founder and CEO', 'four months later co-founder', 'in 2023 one of the first trustees', 'in 2023 one of the first trustees', 'on the board until May 2024', 'on the staff since January 2025'), said, strict=True):
        D.rectangle((mx, y + 6, mx + 14, y + 112), fill=ACC)
        D.text((mx + 44, y), r['name'], font=sans(52, 700), fill=INK)
        D.text((mx + 44, y + 62), t, font=sans(46, 500), fill=ACCT)
        D.text((mx + 850, y + 6), s, font=sans(40, 500), fill=SEC)
        y += 130
    with Image.open(O / 'build' / 'crops' / 'thanks_2020.png') as f:
        c = f.convert('RGB')
    cw = W - 2 * mx - lw - 70
    c = c.resize((cw, round(c.height * cw / c.width)), Image.LANCZOS)
    cx = mx + lw + 70
    im.paste(c, (cx, y0 + 4))
    D.rectangle((cx - 3, y0 + 1, cx + cw + 2, y0 + c.height + 6), outline=GREY, width=4)
    q = y0 + c.height + 18
    D.text((cx, q), "The report's own thanks, September 11, 2020", font=sans(42, 500), fill=MUT)
    y = max(y, q + 62)
    # 3 the 13
    top = y + 20
    title(top, '3  13 people with a role at both')
    y = top + 128
    c1, c2, c3 = mx, mx + 760, mx + 2050
    for x, t in ((c1, 'Name'), (c2, 'At Open Philanthropy'), (c3, 'At Anthropic')):
        D.text((x, y), t, font=sans(44, 600), fill=MUT)
    y += 64
    for r in people:
        D.line((mx, y, W - mx, y), fill=HAIR, width=3)
        D.text((c1, y + 9), r['name'], font=sans(46, 700), fill=INK)
        for x, k, f in ((c2, 'at_open_philanthropy', SEC), (c3, 'at_anthropic', ACCT)):
            z = 44
            lim = (c3 if x == c2 else W - mx) - x - 30
            while D.textlength(r[k], font=sans(z, 500)) > lim:
                z -= 1
            D.text((x, y + 10), r[k], font=sans(z, 500), fill=f)
        y += 70
    y += 16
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
