"""Draws CARD.png and two previews: the 20 research groups, think tanks and charities on the list of Britain's AI summit with the dollars that one donor had awarded them, all 120 names, who led the report, and what one group and the donor wrote."""
import collections
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, BLUE, PALE, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2b4a6f', '#d8d2c4', '#f6df8e'


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def need(ok, what):
    if not ok:
        raise ValueError(what)


@lru_cache(None)
def font(s, w=550, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=450, c=INK, lh=1.28, serif=True, mark=''):
        """words in lines no wider than width; the words of mark stand on yellow"""
        words, f, line, lines = s.split(), font(size, w, serif), [], []
        a = b = -1
        if mark:
            m = mark.split()
            hits = [i for i in range(len(words)) if words[i:i+len(m)] == m]
            need(len(hits) == 1, 'mark: '+mark)
            a, b = hits[0], hits[0]+len(m)
        for i, z in enumerate(words):
            if line and d.textlength(' '.join(words[line[0]:i+1]), font=f) > width:
                lines.append(line)
                line = []
            line.append(i)
        for line in lines+[line]:
            on = [i for i in line if a <= i < b]
            if on:
                x1 = x+d.textlength(' '.join(words[line[0]:on[0]])+(' ' if on[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]), font=f)
                d.rectangle((x1-8, y-size*.86, x2+8, y+size*.28), fill=MARK)
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    R, G, C = table('the_20_groups'), table('all_120_names'), table('lines_of_the_tax_returns')
    N, S, Y, O = "group as Britain's list prints it", 'dollars awarded before November 1, 2023', "had the donor's money", 'other funders found, second hand left out'
    P = 'dollars paid by tax returns that match no award on the list'
    nine = [r for r in R if r[Y] == 'yes']

    def lines(g):
        return sum(int(c['dollars']) for c in C if c[N] == g and c['paid or approved for later'].startswith('paid') and c["an award of the same sum on the donor's list"] == 'no')

    total = sum(int(r[S] or 0) for r in R)
    need((len(R), len(nine), len(G)) == (20, 9, 120) and total == sum(int(r['dollars awarded']) for r in table('the_30_awards')), 'the tables')

    def crop(name, x, y, width):
        y = int(y)
        with Image.open(ROOT/'build/crops'/name) as z:
            z = z.convert('RGB')
            h = round(z.height*width/z.width)
            z = z.resize((width-6, h-6), Image.Resampling.LANCZOS)
        d.rectangle((x, y, x+width, y+h), fill='#bdb6a6')
        im.paste(z, (x+3, y+3))
        return y+h

    t(L, 190, 'One donor had funded 9 of 20 groups', 196, 600, serif=True, width=RR-L)
    t(L, 384, 'at Britain’s AI summit.', 196, 600, RUST, serif=True)
    t(L, 492, 'The first world summit on AI safety, November 2023. The donor: the group of Facebook co-founder Dustin Moskovitz and Cari Tuna, Open Philanthropy.', 56, 450, SEC, width=RR-L)
    d.line((L, 536, RR, 536), fill=INK, width=4)
    XB, XO, XE, full = 1010, 1740, 2190, 370
    y = 624
    t(L, y, '1  Of 20 research groups, think tanks and charities', 64, 780, width=XE-L)
    t(L, y+76, '    on the list, by our count, 9 had the donor’s money', 64, 780, width=XE-L)
    y += 160
    t(XB, y, 'Awarded by the donor', 46, 720, RUST)
    t(XB, y+50, 'before November 1, 2023', 40, 500, SEC)
    t(XO, y, 'Other funders', 46, 720, SEC)
    t(XO, y+50, 'not a complete list', 40, 500, SEC)
    y += 76
    top = max(int(r[S] or 0) for r in R)
    SHORT = {'Mila – Quebec Artificial Intelligence Institute': 'Mila, Quebec AI Institute'}

    def row(r, y, h):
        has = r[Y] == 'yes'
        t(L, y+70, SHORT.get(r[N], r[N]), 52, 740 if has else 520, INK if has else SEC, width=XB-L-24)
        if r[S]:
            n = int(r[S])
            z = max(6, round(full*n/top))
            more = int(r[P] or 0)
            d.rectangle((XB, y+22, XB+z, y+84), fill=RUST)
            z += 18+t(XB+z+18, y+70, f'${n:,}', 48, 740)
            if more:
                need(more == lines(r[N]), 'tax returns, '+r[N])
                t(XB+z+16, y+70, f'and ${more:,} paid', 40, 500, SEC, width=XO-XB-z-40)
        elif has:
            paid = int(r[P])
            need(paid == lines(r[N]), 'the ninth')
            d.rectangle((XB, y+22, XB+6, y+84), fill=RUST)
            z = t(XB+24, y+70, f'${paid:,}', 48, 740)
            t(XB+24+z+16, y+70, 'paid, no award listed', 40, 500, SEC, width=XO-XB-z-60)
        else:
            t(XB, y+70, '–', 52, 500, MUTE)
        words, two = (r[O] or '–').split(), ['']
        for v in words:
            if two[-1] and d.textlength(two[-1]+' '+v, font=font(42, 500)) > XE-XO:
                two.append('')
            two[-1] = (two[-1]+' '+v).strip()
        need(len(two) < 3, 'other funders')
        for i, v in enumerate(two):
            t(XO, y+(70 if len(two) == 1 else 40+44*i), v, 42, 500, SEC if r[O] else MUTE)
        d.line((L, y+h, XE, y+h), fill=RULE, width=2)
        return y+h

    y += 70
    t(L, y, 'Had the donor’s money: 9', 60, 780, RUST)
    y += 18
    for r in nine:
        y = row(r, y, 100)
    y += 76
    t(L, y, 'No money of this donor shown before the summit: 11', 60, 780, SEC, width=XE-L)
    y += 18
    for r in R[len(nine):]:
        y = row(r, y, 100)
    low = y+30

    x, rw = 2290, RR-2290
    y = 624
    d.line((2240, 580, 2240, low), fill=RULE, width=4)
    t(x, y, '2  The donor was on the list, too', 64, 780, width=rw)
    k = [r['name as printed'] for r in G].index('Open Philanthropy')
    y += 40
    d.rectangle((x, y, x+rw, y+330), fill='#bdb6a6')
    d.rectangle((x+3, y+3, x+rw-3, y+327), fill='#ffffff')
    for i in (k-1, k, k+1):
        y += 92
        s = G[i]['name as printed']
        if i == k:
            d.rectangle((x+84, y-56, x+104+d.textlength(s, font=font(58, 500)), y+20), fill='#f8d5c9')
        d.ellipse((x+42, y-28, x+58, y-12), fill=INK)
        t(x+94, y, s, 58, 500, width=rw-120)
    y += 54+76
    t(x, y, 'The British government’s list, October 31, 2023', 44, 500, SEC, width=rw)
    y += 60
    d.line((x, y, RR, y), fill=INK, width=4)
    y += 88
    t(x, y, '3  All 120 names on that list', 64, 780, width=rw)
    y += 86
    KIND = {'one of the 9 groups': RUST, 'one of the other 11 groups': '#5b574e', 'the donor itself': PAPER, 'everybody else': '#cfc8b8'}

    def dot(cx, cy, kind):
        d.ellipse((cx-20, cy-20, cx+20, cy+20), fill=KIND[kind])
        if kind == 'the donor itself':
            d.ellipse((cx-20, cy-20, cx+20, cy+20), outline=RUST, width=8)

    step = rw/23
    for h, s in (('Academia and civil society', 'Academia and civil society'), ('Governments', 'Governments'), ('Industry and related organisations', 'Industry'), ('Multilateral organisations', 'Bodies of several states')):
        g = sorted((r['on the card'] for r in G if r['heading on the list'] == h), key=list(KIND).index)
        z = t(x, y, str(len(g)), 50, 780)
        t(x+z+16, y, s, 48, 550)
        y += 46
        for i, c in enumerate(g):
            dot(x+step*(i % 23)+22, y+50*(i//23), c)
        y += 50*((len(g)-1)//23)+88
    y -= 4
    for a, b in ((('one of the 9 groups', 'the 9 groups'), ('one of the other 11 groups', 'the other 11')), (('the donor itself', 'the donor'), ('everybody else', 'everybody else'))):
        for xx, (kind, s) in zip((x+22, x+22+rw//2), (a, b)):
            dot(xx, y-15, kind)
            t(xx+38, y, s, 44, 550)
        y += 58
    y += 14
    d.line((x, y, RR, y), fill=INK, width=4)
    y += 88
    t(x, y, '4  Who led the report on AI’s risks?', 64, 780, width=rw)
    y = para(x, y+98, 'Yoshua Bengio, the founder of Mila, one of the nine.', 76, rw, 600, RUST, lh=1.12)
    y = para(x, y+16, 'In 2017 the donor awarded Mila $2.4 million. $1.6 million of it was for Bengio by name, with co-investigators.', 58, rw, 520, mark='$1.6 million of it was for Bengio by name,', lh=1.24)
    y = para(x, y+10, 'The British government called Bengio “uniquely placed to lead this work.”', 52, rw, 480, lh=1.24)
    y = para(x, y+14, 'The report’s project manager is among the research scholars in the annual report of the Centre for the Governance of AI, another of the nine.', 52, rw, 480, lh=1.24)
    print('right column ends', y, 'left', low) if '--say' in sys.argv else None
    need(y < low+20, 'right column too long')
    y = low+20
    d.line((L, y, RR, y), fill=INK, width=4)
    half = (RR-L-100)//2
    x2 = L+half+100
    t(L, y+80, 'The Centre for the Governance of AI, one of the nine, on 2023', 56, 760, width=half)
    a = crop('moment.png', L, y+112, half)
    a = crop('secondments.png', L, a+24, half)
    a = crop('remarks.png', L, a+24, half)
    t(L, a+60, 'Its annual report, pages 9 and 10', 44, 500, SEC, width=half)
    t(x2, y+80, 'The donor on 2023', 56, 760)
    b = para(x2, y+190, '“Other grantees contributed to many of the year’s other big AI policy events, including the UK’s AI Safety Summit”', 90, half, 480, mark='including the UK’s AI Safety Summit”', lh=1.24)
    b = para(x2, b+40, 'It wrote that it played “a (sometimes modest) role” in some of the year’s big developments. A malaria vaccine stands first.', 66, half, 480)
    t(x2, a+60, 'Open Philanthropy, “Our Progress in 2023”, March 27, 2024', 44, 500, SEC, width=half)
    need(b < a+20, 'donor words too long')
    y = a+108
    d.line((L, y, RR, y), fill=INK, width=4)
    for s in ('No paper here shows that the donor chose a guest or ran the summit. Britain’s own heading has 46 names.',
              f'Awards aren’t payments. They add up to ${total:,}. RAND’s biggest was for biosecurity, Brookings’ for work on China and India.'):
        y += 78
        t(L, y, s, 57, 520, SEC, width=RR-L)
    y += 70
    t(L, y, 'Sources: Britain’s list of guests; the donor’s own list of awards; tax returns of Good Ventures, the foundation of Moskovitz and Tuna.', 50, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
