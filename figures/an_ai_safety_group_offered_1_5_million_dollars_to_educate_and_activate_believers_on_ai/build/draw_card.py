"""Draws CARD.png and three previews: a line of the call as printed, the six grants of the post, the other ten."""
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

    P = table('projects_16')
    for r in P:
        r['n'] = int(r['dollars recommended'])
    six, ten = [[r for r in P if r['in the text'] == k] for k in ('yes', 'no')]
    total, s6, s10 = [sum(r['n'] for r in g) for g in (P, six, ten)]
    need((len(P), len(six), len(ten)) == (16, 6, 10) and s6+s10 == total, 'the projects')

    def crop(name, x, y, width):
        with Image.open(ROOT/'build/crops'/name) as z:
            z = z.convert('RGB')
        need(z.width+46 == width, 'crop width '+name)
        h = z.height+40
        d.rectangle((x, y, x+width, y+h), fill='#bdb6a6')
        d.rectangle((x+3, y+3, x+width-3, y+h-3), fill='#ffffff')
        im.paste(z, (x+23, y+20))
        return y+h

    t(L, 200, 'An AI safety group offered $1.5 million', 196, 600, serif=True, width=RR-L)
    t(L, 408, 'to “educate and activate” believers', 196, 600, RUST, serif=True, width=RR-L)
    t(L, 520, 'The Future of Life Institute’s call for religious projects, December 2025, and the 16 projects picked.', 58, 450, SEC, width=RR-L)
    d.line((L, 566, RR, 566), fill=INK, width=4)
    t(L, 660, '1  What the money could buy, cut out of the call', 66, 780)
    y0 = 700
    y1 = crop('organizations.png', L, y0, 2426)
    x = 2610
    t(x, y0+52, 'On offer, up to', 54, 550, SEC)
    t(x, y0+222, '$1.5 million', 172, 650, RUST, serif=True, width=RR-x)
    d.line((x, y0+310, RR, y0+310), fill=RULE, width=3)
    t(x, y0+416, 'Recommended', 54, 550, SEC)
    t(x, y0+596, f'${total:,}', 172, 650, serif=True, width=RR-x)
    t(x, y0+690, 'for 16 projects', 54, 550, SEC)
    y = y1+22
    for n in ('recruitment', 'events', 'activate'):
        y = crop(n+'.png', L, y, RR-L)+22
    y += 14
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+92, f'2  Six of the 16 projects: ${s6:,}', 66, 780)
    y += 128
    bx, full = 2010, 1090
    for i, r in enumerate(six):
        if i:
            d.line((L, y, RR, y), fill=RULE, width=3)
        t(L, y+66, r['name on the card'], 62, 750, width=bx-L-40)
        t(L, y+130, r['line on the card'], 56, 450, SEC, width=bx-L-40)
        w = round(full*r['n']/six[0]['n'])
        d.rectangle((bx, y+38, bx+w, y+114), fill=RUST)
        t(bx+w+24, y+101, f"${r['n']:,}", 74, 650, serif=True)
        y += 156
    y += 10
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+92, f'3  The other ten: ${s10:,}', 66, 780)
    y += 122
    half = 1640
    for i, r in enumerate(ten):
        x, yy = L+(i//5)*(half+120), y+(i % 5)*78
        z = t(x, yy+54, r['name on the card'], 50, 650)
        t(x+z+22, yy+54, r['line on the card'], 50, 450, SEC, width=half-z-300)
        t(x+half, yy+54, f"${r['n']:,}", 54, 650, a='r', serif=True)
        if i % 5 < 4:
            d.line((x, yy+75, x+half, yy+75), fill=RULE, width=2)
    y += 5*78+22
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, col in (('The institute says that each group decides on its own red lines, and the money can’t go to lobbying or candidates. The call and its results are public.', SEC),
                   ('The people of Project Imago Dei are Christians themselves. The amounts are recommended. That they were paid isn’t shown.', SEC),
                   ('Source: Future of Life Institute, call of December 2025 with its list of recipients, read on Dec. 30, 2026. The marks are ours.', MUTE)):
        y += 66
        t(L, y, s, 51, 450, col, width=RR-L)
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
