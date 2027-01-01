"""Draws CARD.png and the previews: the $6 million that came in, what two super PACs spent for one candidate day by day, and the $6 million that went out, all on one scale."""
import csv
import sys
from datetime import date
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 4320, 110, 3490
PAPER, INK, SEC, MUTE, RULE, RUST, BLUE, SAND, MARK = '#faf9f5', '#141413', '#4a4843', '#6a665d', '#dcd6c8', '#b23a14', '#1f5f99', '#c4bba8', '#ffe27a'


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
        need(size >= 46, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=480, c=INK, lh=1.24, serif=False, a='l'):
        f, line, lines = font(size, w, serif), '', []
        for z in s.split():
            if line and d.textlength(line+' '+z, font=f) > width:
                lines.append(line)
                line = z
            else:
                line = (line+' '+z).strip()
        for line in lines+[line]:
            d.text((x, y), line, fill=c, font=f, anchor=a+'s')
            y += size*lh
        return y

    A, S, V, P = [table(n) for n in ('spending_for_carrick_flynn_day_by_day', 'the_6_million_in_and_out', 'the_primary_of_may_17_2022', 'who_paid_when')]
    hmp = [r for r in A if r['who paid'] == 'House Majority PAC']
    own = [r for r in A if r['who paid'].startswith('Protect Our Future PAC')]
    need(len(hmp) == 3 and len(own) == 28 and len(hmp)+len(own) == len(A), 'the days of spending')
    need([r['dollars'] for r in S] == ['6000000', '6000000'] and [r['day'] for r in S] == ['2022-04-04', '2024-11-22'], 'the $6 million')
    end_h, end_o = (float(r[-1]['dollars so far']) for r in (hmp, own))

    t(L, 220, 'The House Democrats’ PAC took', 212, 600, serif=True)
    t(L, 438, 'Bankman-Fried’s $6 million.', 212, 600, serif=True)
    t(L, 656, 'The Marshals got it.', 212, 600, RUST, serif=True)
    t(RR, 582, 'All dollars drawn to one scale,', 60, 480, SEC, a='r')
    t(RR, 656, 'as reported to the election commission', 60, 480, SEC, a='r')
    d.line((L, 742, RR, 742), fill=INK, width=4)

    # one chart, one scale of dollars, a break in time
    top, base, peak = 880, 2800, 11_000_000
    X0, X1, d0, d1 = 300, 2230, date(2022, 2, 21), date(2022, 5, 22)
    Y = lambda v: base-(base-top)*float(v)/peak
    X = lambda s: X0+(X1-X0)*((date.fromisoformat(s) if isinstance(s, str) else s)-d0).days/(d1-d0).days
    for m in range(0, 11, 2):
        y = Y(m*1e6)
        d.line((X0, y, X1, y), fill=RULE, width=3)
        d.line((2930, y, RR, y), fill=RULE, width=3)
        t(X0-24, y+18, f'${m}M' if m else '$0', 54, 560, SEC, a='r')

    def steps(rows, col):
        pts, v = [(X(rows[0]['date of public distribution, as reported']), base)], 0
        for r in rows:
            x = X(r['date of public distribution, as reported'])
            pts += [(x, Y(v)), (x, Y(r['dollars so far']))]
            v = r['dollars so far']
        x = X('2022-05-17')
        d.polygon(pts+[(x, Y(v)), (x, base)], fill=col)
    steps(own, SAND)
    steps(hmp, BLUE)
    BW = 116
    xa, xb = X('2022-04-04'), 3290
    for x in (xa, xb):
        d.rectangle((x-BW/2-5, Y(6e6)-5, x+BW/2+5, base), fill=PAPER)
        d.rectangle((x-BW/2, Y(6e6), x+BW/2, base), fill=RUST)
    # the day of the primary
    xp = X('2022-05-17')
    d.line((xp, 820, xp, base), fill=INK, width=5)
    # axis
    d.line((X0, base, X1, base), fill=INK, width=5)
    d.line((2930, base, RR, base), fill=INK, width=5)
    for s, n in (('2022-03-01', 'March 1'), ('2022-04-04', 'April 4'), ('2022-05-01', 'May 1')):
        d.line((X(s), base, X(s), base+20), fill=INK, width=5)
        t(X(s), base+82, n, 56, 760 if s == '2022-04-04' else 560, RUST if s == '2022-04-04' else INK, a='m')
    t(xp+6, base+82, 'May 17', 56, 760, a='m')
    t((X0+X1)/2, base+160, '2022', 66, 760, a='m')
    d.line((xb, base, xb, base+20), fill=INK, width=5)
    t(xb, base+82, 'Nov. 22', 56, 760, RUST, a='m')
    t(xb, base+160, '2024', 66, 760, a='m')

    # labels
    r0 = xa-BW/2-34
    y = Y(6e6)
    t(r0, y-196, '$6 million', 132, 640, RUST, a='r', serif=True)
    para(r0, y-116, 'from Sam Bankman-Fried to House Majority PAC', 58, 760, 620, a='r')
    xh = X('2022-04-11')
    d.line((xh, Y(8.95e6), xh, Y(4.98e6)), fill=INK, width=4)
    xl = 760
    d.rectangle((xl-20, Y(10.6e6), 1790, Y(8.7e6)), fill=PAPER)
    t(xl, Y(10.15e6), 'April 11: word gets out that House', 62, 760, width=1010)
    t(xl, Y(10.15e6)+76, 'Majority PAC backs Flynn, too.', 62, 760, width=1010)
    t(xl, Y(10.15e6)+152, 'Six of his eight rivals protest.', 62, 480)
    t(xp-44, Y(3.9e6), f'${end_o/1e6:.1f} million', 100, 640, INK, a='r', serif=True)
    para(xp-44, Y(3.9e6)+76, 'Bankman-Fried’s own super PAC, for the newcomer Carrick Flynn', 58, 740, 560, a='r')
    t(xp-44, Y(.52e6), f'${end_h/1e6:.1f} million', 54, 760, '#ffffff', a='r')
    t(xp-44, Y(.52e6)+52, 'House Majority PAC for Flynn', 50, 640, '#ffffff', a='r')
    # the primary, right of its line
    xv = xp+30
    sal, fly = (int(r['votes']) for r in V)
    need((sal, fly) == (26101, 13052), 'votes')
    yv = para(xv, 880, 'The voters pick somebody else.', 62, 650, 780)
    k = 560/sal
    for n, v, col in (('Andrea Salinas', sal, INK), ('Carrick Flynn', fly, MUTE)):
        t(xv, yv+30, n, 56, 620)
        d.rectangle((xv, yv+52, xv+v*k, yv+116), fill=col)
        t(xv+v*k-16, yv+103, f'{v:,}', 54, 740, '#ffffff', a='r')
        yv += 164
    t(xv, yv+10, 'votes in the primary', 50, 480, SEC)
    # the break
    gx = 2340
    yg = 1500
    for a, b in (('Nov. 2022', 'Bankman-Fried’s exchange FTX goes bankrupt.'), ('Dec. 2022', 'House Majority PAC says it will return about $6 million.'), ('2023', 'A jury convicts Bankman-Fried of fraud.'), ('July 2024', 'Prosecutors ask for more time. PACs get longer to claim the money in court.')):
        t(gx, yg, a, 58, 780)
        yg = para(gx, yg+70, b, 54, 430 if a == 'Nov. 2022' else 540, 480, SEC)+38
    need(yg < base+10, f'break {yg}')
    for dx in (0, 34):
        d.line((2262+dx, base+34, 2300+dx, base-34), fill=INK, width=6)
        d.line((2872+dx, base+34, 2910+dx, base-34), fill=INK, width=6)
    t((2300+2890)/2, base+82, 'two and a half years', 54, 560, SEC, a='m')
    t(RR, Y(6e6)-196, '$6 million', 132, 640, RUST, a='r', serif=True)
    para(RR, Y(6e6)-116, 'from House Majority PAC to the U.S. Marshals', 58, 700, 620, a='r')

    # the report's own line
    y = base+240
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+92, 'House Majority PAC’s own report has one word for that payment', 76, 780)
    b0 = y+136
    d.rectangle((L, b0, RR, b0+300), fill='#ffffff', outline='#a39c8d', width=4)
    r = P[0]
    need((r['super PAC'], r['paid to, as printed'], r['purpose, as printed'], r['dollars']) == ('House Majority PAC', 'U.S. MARSHALS SERVICE', 'DISGORGEMENT', '6000000'), 'the report')
    yy, mm, dd = r['day'].split('-')
    for x, h, s in ((L+50, 'PAID TO', r['paid to, as printed']), (1420, 'DAY', f'{mm}/{dd}/{yy}'), (1920, 'AMOUNT', f"${int(r['dollars']):,}"), (2560, 'PURPOSE', r['purpose, as printed'])):
        t(x, b0+96, h, 48, 620, MUTE)
        if h == 'PURPOSE':
            n = d.textlength(s, font=font(100, 800))
            d.rectangle((x-18, b0+128, x+n+18, b0+254), fill=MARK)
            t(x, b0+226, s, 100, 800, width=RR-40-x)
        else:
            t(x, b0+222, s, 84, 700)
    y = b0+300+88
    t(L, y, 'In law, disgorgement means giving up money that came from wrongdoing.', 64, 700)
    y += 92
    for s, n, w, c in ((f'The reports don’t say that the gift was for Flynn. The PAC called supporting him “a step towards” a Democratic House majority. It paid all $6 million at once; the big Senate super PACs of both parties paid later, and in parts.', 54, 500, SEC),
                       (f'Spending for Flynn by reported day of public distribution. The two $6 million bars are wider than a day. The report’s line is set in our type. Sources: FEC files; OPB, April 11, 2022; Salon, April 19, 2022; The Center Square, Dec. 2022; Cointelegraph, July 26, 2024; Second Circuit, No. 24-961; Cornell Law School.', 48, 460, MUTE)):
        y = para(L, y, s, n, RR-L, w, c)+14
    return im.crop((0, 0, W, int(y+20)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
