"""Draws CARD__v2.png out of the tables the_14 and the_gifts and the fonts in build.
python3 -IB build/draw_card__v2.py          draws the card again and compares every pixel with CARD__v2.png, the last line is "card: PASS"
python3 -IB build/draw_card__v2.py --write  writes CARD__v2.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#cfc9ba'
YELLOW = '#ffe27a'
W, H = 3600, 4600
mx = 110
KICK = 'ELIEZER YUDKOWSKY, CO-AUTHOR OF "IF ANYONE BUILDS IT, EVERYONE DIES"'
HEAD = ('14 politicians took his money.', '11 of them wrote AI bills.')
SUB = 'His gifts to politicians since October 2025, $62,787 to eight Republicans and six Democrats, out of the reports of their campaigns and PACs. The bills are from 2023 to 2026.'
MONTH = dict(zip(('01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12'), ('Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.')))
GROUPS = (('the bill', '1  The bill came first, then his money: 8'), ('the money', '2  His money came first, then the first AI bill: 3'), ('no bill', '3  No AI bill of their own: 3'))
MORE = {'Ted Lieu': '. Later: AI Kill Switch Act, July 23, 2026', 'George Whitesides': '. Then: Self-Improving AI Monitoring Act, Aug. 27, 2026'}
ZERO = "Whitesides had signed no House bill with AI or chips in its title in almost 16 months. The first came two days after the gift, and by Christmas it was 15. Of the 166 members who stood at zero that day, nobody else signed that many; the next one had 7."
SHORT = {'Artificial General Intelligence Steering Committee': 'a bill for an Artificial General Intelligence Steering Committee', 'AI Threat Output and Monitoring Incident Containment Act': 'a bill to test AI for nuclear dangers', "RAISE Act, New York's AI law": "RAISE Act, New York's AI law"}
QUESTION = ('A reader on the forum LessWrong, April 6, 2023', '"Suppose China and Russia accepted the Yudkowsky\'s initiative. But the USA is not. Would you support to bomb a American data center?"')
ANSWER = ('Eliezer Yudkowsky, April 9, 2023', '"If diplomacy failed, but yes, sure.', "I've previously wished out loud for China to sabotage US AI projects in retaliation for chip export controls, in the hopes that if all the countries sabotage all the other countries' AI projects, maybe Earth as a whole can \"uncoordinate\" to not build AI even if Earth can't coordinate.\"")
FOOT = ("It's his own money, it's legal, and nothing shows that a gift had to do with a bill. The bill in panel 1 and 2 is one that the politician brought in, by its title; Moran and Maloy had signed AI bills of other people before, and Whitesides had written to the Pentagon against its ultimatum to Anthropic in February 2026. "
        "In the sums: $5,000 to Whitesides's PAC, $1,000 to Schiff's PAC, $1,000 to McCormick's PAC, Wittman's joint fund, and $3,500 that Bores's campaign sent back in August 2026, after a lost primary. The reader's question was for everybody on the forum. Yudkowsky means governments, after a treaty, and is against violence by anybody else.")
SOURCES = "Sources: 16 reports to the Federal Election Commission; Congress's records on all House bills since January 2025; New York State Assembly; LessWrong, April 2023."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def dollars(t):
    return int(t.strip('$').replace(',', ''))


def day(d):
    y, m, x = d.split('-')
    return MONTH[m] + ' ' + str(int(x)) + ', ' + y


def members():
    lines = [x.split('\t') for x in (O / 'data/every_member.tsv').read_text(encoding='utf-8').rstrip('\n').split('\n')][1:]
    zero = sorted((int(c) for _, b, c in lines if b == '0'), reverse=True)
    who = next(x for x in lines if 'Whitesides' in x[0])
    if (len(zero), zero[0], zero[1], who[1], who[2]) != (166, 15, 7, '0', '15'):
        raise ValueError('the count of the members')


def numbers():
    members()
    people, gifts = table('the_14.tsv'), table('the_gifts.tsv')
    sums = {}
    for r in gifts:
        sums[r['politician']] = sums.get(r['politician'], 0) + dollars(r['dollars'])
    first = [sum(r['which_first'] == g for r in people) for g, _ in GROUPS]
    if (len(people), len(gifts), sum(sums.values()), first, [r['party'] for r in people].count('R'), {r['name']: dollars(r['dollars']) for r in people} == sums) != (14, 20, 62787, [8, 3, 3], 8, True):
        raise ValueError('the numbers of the card')
    for r in people:
        if r['bill'] != '-' and (r['bill_day'] < r['first_gift']) != (r['which_first'] == 'the bill'):
            raise ValueError('what came first: ' + r['name'])
    return people


def draw():
    from PIL import Image, ImageDraw, ImageFont
    people = numbers()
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

    D.text((mx, 80), KICK, font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    s = 172
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    D.text((mx, 212), HEAD[0], font=serif(s), fill=ACCT)
    D.text((mx, 212 + round(s * 1.1)), HEAD[1], font=serif(s), fill=INK)
    para(mx, 640, SUB, sans(56, 400), W - 2 * mx, SEC, 74)
    top = 830
    xm, xb = mx + 1010, mx + 1690
    for g, t in GROUPS:
        title(top, t)
        y = top + 118
        if g == 'the bill':
            D.text((xb, top + 40), 'first gift', font=sans(46, 600), fill=MUT)
            D.text((xb + 440, top + 40), 'a bill that the politician brought in', font=sans(46, 600), fill=MUT)
        for r in people:
            if r['which_first'] != g:
                continue
            hot = g == 'the money'
            D.ellipse((mx, y, mx + 60, y + 60), outline=MUT, width=4)
            w = D.textlength(r['party'], font=sans(40, 700))
            D.text((mx + 30 - w / 2, y + 6), r['party'], font=sans(40, 700), fill=SEC)
            D.text((mx + 84, y - 4), r['name'], font=sans(54, 700), fill=INK)
            x = mx + 84 + D.textlength(r['name'], font=sans(54, 700)) + 20
            D.text((x, y + 5), r['state'], font=sans(44, 400), fill=MUT)
            b = max(8, round(dollars(r['dollars']) / 10000 * 360))
            D.rectangle((xm, y + 8, xm + b, y + 52), fill=ACC if hot else GREY)
            D.text((xm + b + 18, y), r['dollars'], font=sans(48, 700), fill=ACCT if hot else INK)
            d = day(r['first_gift'])
            if r['bill'] == '-':
                D.text((xb, y + 2), d, font=sans(46, 400), fill=SEC)
                y += 84
                continue
            name = SHORT.get(r['bill'], r['bill'])
            t1 = name + ', ' + day(r['bill_day']) + MORE.get(r['name'], '')
            D.text((xb, y + 2), d, font=sans(46, 400), fill=SEC)
            y = max(y + 84, para(xb + 440, y, t1, sans(46, 600 if hot else 400), W - mx - xb - 440, ACCT if hot else INK, 58) + 24)
        if g == 'the money':
            y = para(mx + 84, y + 2, ZERO, sans(50, 600), W - 2 * mx - 84, INK, 64) + 14
        top = y + 16
    title(top, '4  What he once said yes to')
    y = top + 124
    half = (W - 2 * mx - 100) // 2
    D.text((mx, y), QUESTION[0], font=sans(46, 600), fill=MUT)
    y1 = para(mx, y + 70, QUESTION[1], serif(66, 500), half, INK, 84)
    D.text((mx + half + 100, y), ANSWER[0], font=sans(46, 600), fill=MUT)
    y2 = marked(mx + half + 100, y + 66, ANSWER[1], serif(84, 640), half, 104, 96)
    y2 = para(mx + half + 100, y2 + 8, ANSWER[2], serif(56, 500), half, SEC, 70)
    y = max(y1, y2) + 34
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 28, FOOT, sans(46, 400), W - 2 * mx, MUT, 59) + 6
    y = para(mx, y, SOURCES, sans(46, 600), W - 2 * mx, SEC, 59)
    print('the last line ends at', round(y), 'of', H)
    if y + 50 > H:
        raise ValueError(f'the card is too long: {y}')
    return im.crop((0, 0, W, round(y) + 50))


def difference(im):
    """how many pixels of CARD__v2.png are not as drawn"""
    from PIL import Image, ImageChops
    with Image.open(O / 'CARD__v2.png') as f:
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
        card.save(O / 'CARD__v2.png')
        print('card written')
    else:
        n = difference(card)
        print(n, 'pixels differ')
        print('card: FAIL' if n else 'card: PASS')
        sys.exit(1 if n else 0)
