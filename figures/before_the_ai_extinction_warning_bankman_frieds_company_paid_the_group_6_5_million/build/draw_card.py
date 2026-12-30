"""Draws CARD.png and three previews: who had paid the group before the warning, the sentence, the donor’s own page, 33 reports, what it doesn’t show."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GREEN, SAND, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2f6b4a', '#e9b79f', '#ffe27a'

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
        """words in lines no wider than width; the words of mark stand on yellow, ~ keeps two words together"""
        words, f, line, lines = [z.replace('~', ' ') for z in s.split()], font(size, w, serif), [], []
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
        lines, y0 = lines+[line], y
        for line in lines:
            on = [i for i in line if a <= i < b]
            if on:
                x1 = x+d.textlength(' '.join(words[line[0]:on[0]])+(' ' if on[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]), font=f)
                d.rectangle((x1-8, y0-size*.82, x2+8, y0+size*.25), fill=MARK)
            y0 += size*lh
        for line in lines:
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    q = {r['key']: r['the words'] for r in table('the_sentences')}
    A, N, Y = table('the_awards'), table('thirty_three_reports'), table('the_payments')

    def said(key, words):
        """words that stand on the card in quotation marks must stand in the table"""
        need(words in q[key], 'not in the table: '+words)
        return words

    t(L, 196, 'Before the AI extinction warning,', 196, 600, serif=True)
    t(L, 392, 'Bankman-Fried’s company paid the group $6.5M', 196, 600, RUST, serif=True, width=RR-L)
    y = para(L, 512, 'The group is the Center for AI Safety, which put out the famous sentence of May 30, 2023. Here is the money to it that we found for 2022 and 2023, and what 33 news reports said.', 70, RR-L, 520, SEC, 1.26, serif=False)
    d.line((L, y-34, RR, y-34), fill=INK, width=4)

    # 1: a time line, two years, one row a giver, area of a dot = dollars
    y += 70
    t(L, y, '1  Two big donors before the warning, both investors in Anthropic', 78, 780, width=RR-L)
    X0, step, top = 1330, (RR-1330)/24, y+190
    day = lambda s: X0+step*((int(s[:4])-2022)*12+int(s[5:7])-1+(int(s[8:10])-1)/30.5)
    size = lambda v: 118*(v/6500000)**.5
    paid = {k: [int(r['dollars']) for r in Y if r['from'] == k and r['to'] == 'Center for AI Safety'] for k in ('FTX', 'OpenAI’s nonprofit')}
    before = sum(int(r['dollars awarded']) for r in A if r['decided before the warning'] == 'yes')
    need((paid, before) == ({'FTX': [6500000], 'OpenAI’s nonprofit': [333333]}, 10618729), 'the sums')
    warn, rows = day('2023-05-30'), (top+4, top+376, top+836, top+1124)
    for m in range(0, 24, 3):
        x = X0+step*m
        d.line((x, top, x, rows[-1]), fill=RULE, width=3)
        t(x+8, top-22, ('Jan', 'Apr', 'Jul', 'Oct')[m//3 % 4]+(' 2022' if m == 0 else ' 2023' if m == 12 else ''), 50, 700 if m % 12 == 0 else 540, INK if m % 12 == 0 else SEC)
    d.line((RR, top, RR, rows[-1]), fill=RULE, width=3)
    for z in rows[1:-1]:
        d.line((L, z, RR, z), fill=RULE, width=4)
    d.line((warn, top-90, warn, rows[-1]), fill=INK, width=10)
    t(warn+26, top-84, 'May 30: the warning', 62, 780)

    def dot(x, yy, v, full, label=None, under=None):
        r = size(v)
        d.ellipse((x-r, yy-r, x+r, yy+r), fill=RUST if full else PAPER, outline=RUST, width=8)
        if label:
            for a, b, z, w in ((yy+158, label, 52, 720), (yy+214, under, 48, 520)):
                h = d.textlength(b, font=font(z, w))/2+6
                d.rectangle((x-h, a-z+4, x+h, a+8), fill=PAPER)
            t(x, yy+158, label, 52, 720, a='m')
            t(x, yy+214, under, 48, 520, SEC, a='m')

    def clear(x, yy, s, size):
        """words on the chart, the thin lines stop behind them"""
        d.rectangle((x-10, yy-size, x+d.textlength(s, font=font(size, 560))+10, yy+16), fill=PAPER)
        t(x, yy, s, size, 560)

    def left(z, name, lines, much, after):
        t(L, z+84, name, 84, 780)
        for i, s in enumerate(lines):
            t(L, z+158+i*68, s, 56, 520, SEC, width=X0-L-60)
        b = z+158+len(lines)*68+34
        w = t(L, b, much, 88, 660, RUST, serif=True)
        t(L+w+24, b, after, 56, 560, width=X0-L-w-70)
        return b

    left(rows[0], 'Sam Bankman-Fried', ('founder of the crypto company FTX, led', 'Anthropic’s $580 million round of April 2022'), 'at least $6.5 million', 'paid')
    yy = rows[0]+186
    d.line((day('2022-05-01'), yy, day('2022-09-30'), yy), fill=RUST, width=14)
    x = (day('2022-05-01')+day('2022-09-30'))/2
    dot(x, yy, paid['FTX'][0], True)
    for i, s in enumerate(('FTX paid it between', 'May and September 2022,', 'say its own lawyers')):
        clear(day('2022-09-30')+30, yy-44+i*64, s, 54)
    left(rows[1], 'Dustin Moskovitz', ('co-founder of Facebook, in Anthropic’s $124', 'million round of May 2021, signed the warning'), f'${before/1e6:.1f} million', 'decided before it')
    t(L, rows[1]+410, 'by Open Philanthropy, a donor group Moskovitz funds', 48, 520, SEC)
    yy = rows[1]+150
    months = {'11': 'Nov.', '02': 'Feb.', '04': 'Apr.', '10': 'Oct.'}
    for r in A:
        s = r['day of the award']
        v = int(r['dollars awarded'])
        dot(day(s), yy, v, r['decided before the warning'] == 'yes', f'${v/1e6:.2f}M', months[s[5:7]]+f' {int(s[8:])}')
    left(rows[2], 'OpenAI’s nonprofit', ('OpenAI’s head signed the warning, too',), f"${paid['OpenAI’s nonprofit'][0]:,}", 'paid in 2023')
    yy = rows[2]+130
    d.line((day('2023-01-01'), yy, RR, yy), fill=RUST, width=6)
    dot(day('2023-07-01'), yy, paid['OpenAI’s nonprofit'][0], False)
    s = 'Its tax return names no day'
    clear(day('2023-01-01')-30-d.textlength(s, font=font(54, 560)), yy+18, s, 54)
    y = rows[-1]+62
    t(L, y, 'The bigger the dot, the more dollars. Hollow: after the warning, or the day isn’t known. A line: some time in these months.', 54, 520, SEC, width=RR-L)
    y += 44
    d.line((L, y, RR, y), fill=INK, width=4)

    # 2 the sentence, 3 the donor's page
    X2, first = 2030, y+94
    t(L, first, '2  The warning, one sentence', 78, 780)
    a = para(L, first+126, '“'+q['sentence']+'”', 108, 1840, 560, lh=1.12, mark='risk of extinction')
    t(X2, first, '3  This grant was on the donor’s website', 78, 780, width=RR-X2)
    d.rectangle((X2, first+44, RR, first+430), fill='#ffffff', outline=MUTE, width=4)
    t(X2+44, first+138, said('grant_for', 'Center for AI Safety — General Support'), 66, 620, serif=True, width=RR-X2-88)
    for i, (k, z) in enumerate((('grant_sum', 'Amount: $5,160,000'), ('grant_month', 'Award Date: November 2022'))):
        w = d.textlength(said(k, z), font=font(80, 600, True))
        if i == 0:
            d.rectangle((X2+34, first+176, X2+54+w, first+282), fill=MARK)
        t(X2+44, first+256+i*118, z, 80, 600, serif=True)
    b = para(X2, first+492, 'There since March 2023. The Internet Archive saved the page on the day of the warning.', 56, RR-X2, 520, SEC, 1.24, serif=False)
    y = max(a-50, b)-16
    d.line((L, y, RR, y), fill=INK, width=4)

    # 4 the reports
    hits = sum(int(r[c]) for r in N for c in ('times FTX or Bankman-Fried', 'times Moskovitz, Tuna or their donor groups', 'times Tallinn'))
    named = [r for r in N if r['names the center'] != 'no']
    need((len(N), hits, len(named)) == (33, 0, 27), 'the reports')
    y += 100
    t(L, y, f'4  Of {len(N)} news reports from the first eight days, {len(named)} name the group. None says who had paid it.', 78, 780, width=RR-L)
    y += 44
    cols, gap, ch = 7, 14, 86
    cw = (RR-L-gap*(cols-1))/cols
    short = {'International Business Times UK': 'IBTimes UK'}
    order = named+[r for r in N if r not in named]
    for i, r in enumerate(order):
        x, z = L+(i % cols)*(cw+gap), y+(i//cols)*(ch+gap)
        on = r in named
        d.rectangle((x, z, x+cw, z+ch), fill='#efe9dd' if on else PAPER, outline=INK if on else MUTE, width=4 if on else 3)
        t(x+cw/2, z+64, short.get(r['outlet'], r['outlet']), 60, 640 if on else 480, INK if on else SEC, a='m', width=cw-56)
    t(L+5*(cw+gap)+20, y+4*(ch+gap)+62, 'White: doesn’t name the group', 54, 540, SEC, width=2*cw-20)
    y += 5*(ch+gap)+22
    d.line((L, y, RR, y), fill=INK, width=4)

    # 5 the limits
    y += 96
    t(L, y, '5  What this doesn’t show', 78, 780)
    half, X3, ends = 1640, 1860, []
    for x, lines in ((L, ('That a donor asked for the sentence. No paper found says so. The center: “'+said('independent', 'created independent of any input from the AI industry')+'”.',
                          'When Moskovitz’s money was paid. The $10.6~million is what the donor had decided.')),
                     (X3, ('That FTX’s money stayed. In December 2023 its lawyers listed a $5.2~million settlement with the center.',
                           'That nobody asked about donors. VentureBeat did on June 1, 2023, but we couldn’t open its page. The 33 don’t include the BBC, CNN or the New York Times.'))):
        b = y+86
        for s in lines:
            d.rectangle((x, b-38, x+26, b-12), fill=GREEN)
            b = para(x+56, b, s, 58, half-56, 520, INK, 1.2, serif=False)+12
        ends.append(b)
    y = max(ends)-32
    d.line((L, y, RR, y), fill=INK, width=4)
    y = para(L, y+66, 'Sources: FTX’s motion of Oct. 25, 2023 and disclosure statement of Dec. 16, 2023; Open Philanthropy’s list of awards; OpenAI’s tax return for 2023; Anthropic’s notices of its Series A and B; the 33 reports. Yellow marks are ours.', 48, RR-L, 480, SEC, 1.25, serif=False)
    return im.crop((0, 0, W, int(y+6)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
