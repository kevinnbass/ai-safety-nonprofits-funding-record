"""Draws CARD.png and three previews: nine moves, six models on a line true to the days, and two passages."""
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

    M, S, X = [table(n) for n in ('the_moves', 'the_passages', 'the_six_models')]
    need(len(M) == 9 and [r['day'] for r in M] == sorted(r['day'] for r in M), 'the moves')
    need(all(len(r['what, as on the card'].split()) <= 12 for r in M), 'a move is too long')
    need(len(X) == 6 and all(0 < int(r['days after the call']) <= 100 for r in X), 'the six models')
    words = {r['key']: r['its words'] for r in S}
    need({r['key of the passage'] for r in M} <= set(words), 'a move without its passage')
    names = {'09': 'Sept.', '10': 'Oct.', '11': 'Nov.', '12': 'Dec.'}

    def day(s):
        return names[s[5:7]]+' '+str(int(s[8:]))

    t(L, 226, 'Anthropic’s CEO said slow down.', 226, 600, serif=True, width=RR-L)
    t(L, 452, 'Then came a $93.5 billion stock sale.', 226, 600, RUST, serif=True, width=RR-L)
    t(L, 566, 'What happened in 100 days, September 12 to December 21, 2026', 88, 560, SEC, width=RR-L)
    d.line((L, 622, RR, 622), fill=INK, width=4)
    top, step, xl, xt = 744, 222, 660, 770
    d.line((xl, top-26, xl, top+(len(M)-1)*step-26), fill='#a39d8f', width=10)
    last = ''
    for i, r in enumerate(M):
        y = top+i*step
        red = r['key of the passage'] in ('turn', 'close')
        c = RUST if red else INK
        if red:
            d.rectangle((xt-34, y-100, RR, y+112), fill='#f6ddd1')
        if r['day'] != last:
            t(L, y, day(r['day']), 108, 760, c)
        last = r['day']
        z = 44 if red else 27
        d.ellipse((xl-z, y-28-z, xl+z, y-28+z), fill=c, outline=PAPER, width=6)
        t(xt, y-10, r['who'], 82, 780, c, width=RR-xt-20)
        t(xt, y+84, r['what, as on the card'], 84, 480, c, width=RR-xt-20)
    # the six models on a line that is true to the days
    y = top+(len(M)-1)*step+138
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+104, 'Six new models in the 100 days after the call', 88, 760)
    x0, x1, ax = L+40, RR-130, y+392
    at = lambda n: x0+(x1-x0)*n/100
    d.line((x0, ax, x1, ax), fill='#a39d8f', width=10)
    for n, s, a in ((0, 'Sept. 12: the call', 'l'), (67, 'Nov. 18: the stock sale', 'm')):
        d.line((at(n), ax-60, at(n), ax+110), fill=RUST, width=10)
        t(at(n)-(5 if a == 'l' else 0), ax+176, s, 66, 720, RUST, a=a)
    seen = {}
    for i, r in enumerate(X):
        n = int(r['days after the call'])
        k = seen[n] = seen.get(n, -1)+1
        x, up = at(n), ax-k*106
        d.ellipse((x-34, up-34, x+34, up+34), fill=INK, outline=PAPER, width=6)
        short = ' '.join(r['model'].split()[1:3])
        if n == 100:
            t(x-60, up+(-26 if not k else 6), short, 64, 700, a='r')
        else:
            high = i == 1
            if high:
                d.line((x, up-40, x, up-136), fill='#a39d8f', width=5)
            t(x, up-(150 if high else 60), short, 64, 700, a='m')
        if not k:
            t(x+(70 if i == 0 else -70 if i == 1 else 0), ax+92, day(r['day']), 60, 520, SEC, a='r' if i == 0 else 'l' if i == 1 else 'm')
    # the two passages that investors read
    y = ax+222
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+104, 'What the document for investors says, October 26', 88, 760)
    turn = words['turn']
    delay = words['s1delay'].split(' to allow')[0]
    ya = para(L, y+222, '“'+turn+'”', 80, 2060, 460, lh=1.26, mark='does not describe our own model development or release timelines,')
    xr = 2330
    d.line((xr-70, y+150, xr-70, ya-60), fill=RULE, width=5)
    yb = para(xr, y+222, '“'+delay+'”', 80, RR-xr, 460, lh=1.26, mark='chose to delay')
    t(L, ya-6, 'Page 233. “Frontier AI” is the most advanced AI.', 60, 520, SEC)
    t(xr, max(yb, ya)-6, 'Page 51. Pre-training is the big first training.', 60, 520, SEC, width=RR-xr)
    y = max(ya, yb)+46
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 10
    for s, col, n in (('The call was for all leading AI companies, and the law would bind Anthropic, too. The seven founders, Amodei among them, sold about $2 billion of the stock. No document here says that the call was made for the sale.', INK, 68),
                      ('Sources: Amodei’s essays, Anthropic’s SEC filings and release notes, press release, CBS News, CNBC.', SEC, 60)):
        y = para(L, y+n*1.15, s, n, RR-L, 520 if col == INK else 470, col, lh=1.24, serif=False)-n*1.24+18
    return im.crop((0, 0, W, int(y+50)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
