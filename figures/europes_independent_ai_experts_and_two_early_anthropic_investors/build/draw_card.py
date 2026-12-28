"""Draws CARD.png out of the tables the_55, the_forms and the_chair, the cut paper.png and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#dedacd'
YELLOW = '#ffe27a'
W, H = 3600, 4400
mx = 110
HEAD = ("Europe's AI chair also works for", "an Anthropic investor's grant-makers.")
SUB = "Seán Ó hÉigeartaigh, a professor at Cambridge, chairs the European Union's expert panel on AI and is also an adviser at the company that runs the grants of Jaan Tallinn's fund."
MORATORIUM = ('Ideally, I mean, I would say', 'we need a moratorium at this point.')
WANT = 'limiting and, if necessary, pausing frontier AI capability growth'
G = ('should be paused as soon as possible', 'My p(doom)=85%', 'Collaborator, Pause AI Poland', "one of the key contributors to the panel's opinion")
FOOT = ("The chair names the job in the paper, and the company names the chair on its website. Second jobs and grants are legal. No paper that we have says that Tallinn "
        "asked for the opinion. It's advice, it was adopted by a majority, it names Anthropic's own CEO among those who call for limits, and they would hit Anthropic, too. Growiec isn't one of the 18. The fund has other donors, too.")
SOURCES = "Sources: Cambridge Forum on Technology and Global Affairs, Dec. 11, 2026; The Generalist, Oct. 8, 2026; Survival and Flourishing Corp and Fund; European Commission, the panel's page, opinion and file of the experts; the EU's climate board; Growiec's website; Coefficient Giving."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    people = table('the_55.tsv')
    forms = [r for r in table('the_forms.tsv') if r['on_the_list_of_55'] == 'yes']
    if [int(r['place']) for r in people] != list(range(1, 56)):
        raise ValueError('the list')
    hot = sum(r['on_a_list'] == 'yes' for r in people)
    if (hot, len(forms)) != (18, 5):
        raise ValueError('the counts of the card')
    return people, hot, len(forms)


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

    def marked(x, y, t, f, width, lh, h):
        for line in wrap(t, f, width):
            D.rectangle((x - 6, y + 4, x + D.textlength(line, font=f) + 6, y + h), fill=YELLOW)
            D.text((x, y), line, font=f, fill=INK)
            y += lh
        return y

    def box(x, y, x2, y2, a, b, fill, ink, size=60):
        D.rectangle((x, y, x2, y2), fill=fill)
        yy = para(x + 34, y + 24, a, sans(size, 700), x2 - x - 60, ink, size + 14) + 6
        para(x + 34, yy, b, sans(50, 400), x2 - x - 60, ink, 62)

    def arrow(pts, fill):
        D.line(pts, fill=fill, width=10, joint='curve')
        (xa, ya), (xb, yb) = pts[-2], pts[-1]
        s = 26
        if xa == xb:
            q = 1 if yb > ya else -1
            D.polygon((xb - s, yb - q * 6, xb + s, yb - q * 6, xb, yb + q * 38), fill=fill)
        else:
            q = 1 if xb > xa else -1
            D.polygon((xb - q * 6, yb - s, xb - q * 6, yb + s, xb + q * 38, yb), fill=fill)

    D.text((mx, 80), 'WHO POLICES AI IN EUROPE? A PANEL OF "INDEPENDENT" EXPERTS', font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    s = 172
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    D.text((mx, 212), HEAD[0], font=serif(s), fill=INK)
    D.text((mx, 212 + round(s * 1.1)), HEAD[1], font=serif(s), fill=ACCT)
    para(mx, 640, SUB, sans(56, 400), W - 2 * mx, SEC, 74)
    # ---- panel 1: the two jobs and what each side wants
    top = 850
    title(top, '1  Two jobs, and what each side wants')
    L1, L2, R1, R2 = mx, mx + 1200, W - mx - 1200, W - mx
    c1, c2 = L2 + 230, R1 - 230
    box(c1, 1010, c2, 1290, 'The chair', 'Seán Ó hÉigeartaigh', ACC, 'white', 66)
    box(L1, 1010, L2, 1290, 'Survival and Flourishing Corp', '"Our primary client is philanthropist Jaan Tallinn." The chair "advises on AI policy and strategy".', '#efc9ba', INK)
    box(R1, 1010, R2, 1290, "The EU's expert panel on AI", '"60 world-class independent AI experts" who can raise the alarm on ChatGPT, Claude and Grok', INK, 'white')
    arrow([(c1, 1130), (L2 + 44, 1130)], ACC)
    D.text((L2 + 120 - D.textlength('adviser', font=sans(46, 700)) / 2, 1054), 'adviser', font=sans(46, 700), fill=ACCT)
    D.text((L2 + 120 - D.textlength('part-time', font=sans(46, 700)) / 2, 1156), 'part-time', font=sans(46, 700), fill=ACCT)
    arrow([(c2, 1130), (R1 - 44, 1130)], INK)
    D.text((c2 + 115 - D.textlength('chair', font=sans(46, 700)) / 2, 1054), 'chair', font=sans(46, 700), fill=INK)
    arrow([((L1 + L2) // 2, 1290), ((L1 + L2) // 2, 1400)], ACC)
    D.text(((L1 + L2) // 2 + 50, 1312), 'runs the grants of', font=sans(50, 700), fill=ACCT)
    arrow([((R1 + R2) // 2, 1290), ((R1 + R2) // 2, 1400)], INK)
    D.text(((R1 + R2) // 2 + 50, 1312), 'adopted Nov. 22, 2026', font=sans(50, 700), fill=INK)
    half = 1600
    D.text((mx, 1462), "Tallinn, who led Anthropic's first big round, Oct. 8, 2026:", font=sans(54, 700), fill=INK)
    D.text((mx, 1564), '"' + MORATORIUM[0], font=serif(80, 560), fill=INK)
    yl = marked(mx, 1674, MORATORIUM[1] + '"', serif(104), half, 128, 112)
    x3 = W - mx - half
    D.text((x3, 1462), 'What the panel wants tools for:', font=sans(54, 700), fill=INK)
    yy = marked(x3, 1556, '"' + WANT + '"', serif(104), half, 128, 112)
    # ---- panel 2: the paper
    top = max(yl, yy) + 50
    title(top, "2  Where the job stands: a paper by the chair and others, Dec. 11, 2026")
    with Image.open(O / 'build/paper.png') as f:
        cut = f.convert('RGB')
    w = W - 2 * mx
    h = round(cut.size[1] * w / cut.size[0])
    im.paste(cut.resize((w, h), Image.LANCZOS), (mx, top + 124))
    D.rectangle((mx, top + 124, mx + w, top + 124 + h), outline=HAIR, width=4)
    y = para(mx, top + 124 + h + 24, "In the EU's own biography of the chair the job isn't mentioned.", sans(56, 700), w, ACCT, 70)
    # ---- panel 3: another expert, panel 4: all 55
    top = y + 36
    x2 = mx + 1600
    title(top, '3  Another expert on the panel', mx, x2)
    y3 = para(mx, top + 124, 'Jakub Growiec, economist in Warsaw. To Brussels, in the application, on the most advanced AI:', sans(50, 400), x2 - mx, SEC, 64) + 10
    f = serif(74, 600)
    y3 = marked(mx, y3, '"' + G[0] + '"', f, x2 - mx, 92, 84) + 14
    y3 = para(mx, y3, "On Growiec's own website:", sans(50, 400), x2 - mx, SEC, 64) + 10
    for q in G[1:]:
        y3 = marked(mx, y3, '"' + q + '"', f, x2 - mx, 92, 84) + 14
    title(top, '4  All 55 experts', x3, W - mx)
    y4 = top + 138
    cw, ch, gap = 92, 92, 14
    order = sorted(people, key=lambda r: r['on_a_list'] != 'yes')
    for k, r in enumerate(order):
        a, b = x3 + (k % 15) * (cw + gap), y4 + (k // 15) * (ch + gap)
        D.rectangle((a, b, a + cw, b + ch), fill=ACC if r['on_a_list'] == 'yes' else GREY)
    y4 += 4 * (ch + gap) + 12
    y4 = para(x3, y4, f"{hot} of 55 have a tie to the grants of Tallinn's fund or of Dustin Moskovitz, another early investor in Anthropic.", sans(54, 700), half, INK, 70) + 20
    y4 = para(x3, y4, f"{forms} of 55 have their form on jobs and grants in the EU's file. The chair's isn't there. The EU's climate board has all 15 online, and its newest member joined on Dec. 11.", sans(54, 400), half, INK, 70)
    y = max(y3, y4) + 30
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
