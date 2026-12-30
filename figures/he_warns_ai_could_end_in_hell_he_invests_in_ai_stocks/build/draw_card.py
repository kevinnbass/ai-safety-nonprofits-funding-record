"""Draws CARD.png and three previews: the sentence on the stocks, the curve as Shapira describes it, Elmore's answer."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, L, RR = 3600, 110, 3490
PAPER, INK, SEC, MUTE, RUST, GREEN = '#faf9f5', '#141413', '#4a4843', '#6a665d', '#b23a14', '#2f6b4a'
UPTINT, DOWNTINT = '#e3ebe0', '#f3dfd5'
# every quotation on the card; count.py looks each one up in the table
QUOTED = ['I even invest in AI stocks like Google', 'fly higher and higher for a while', 'and then do a 180', 'go down into hell',
          'I do think investing in them is really playing with fire.', 'the Icarus graph',
          'morally corrupting to be invested in the bad future in some way.']


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


@lru_cache(None)
def font(s, w=550, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def bezier(p, n=2400):
    out = []
    for i in range(n+1):
        t = i/n
        k = ((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3)
        out.append((sum(a*q[0] for a, q in zip(k, p)), sum(a*q[1] for a, q in zip(k, p))))
    return out


def draw():
    H = 4400
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        if size < 40:
            raise ValueError('too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')

    def para(x, y, s, size, width, w=450, c=INK, lh=1.28, serif=False):
        f, line = font(size, w, serif), ''
        for z in s.split():
            if line and d.textlength(line+' '+z, font=f) > width:
                d.text((x, y), line, fill=c, font=f, anchor='ls')
                y, line = y+size*lh, z
            else:
                line = (line+' '+z).strip()
        d.text((x, y), line, fill=c, font=f, anchor='ls')
        return y+size*lh

    t(L, 262, 'He warns AI could end in hell.', 262, 600, serif=True, width=RR-L)
    t(L, 516, 'He invests in AI stocks.', 262, 600, RUST, serif=True, width=RR-L)
    y = para(L, 664, 'Liron Shapira says he is a member of PauseAI US, which wants a pause in building the most advanced AI. On his podcast, half in jest, he told the head of the group:', 84, RR-L, 560, INK, 1.26)
    d.line((L, y-40, RR, y-40), fill=INK, width=4)
    t(L, y+148, '“I even invest in AI stocks like Google”', 186, 620, serif=True, width=RR-L)

    # the curve: a drawing of his words, no data
    top, floor = int(y+250), int(y+250)+1560
    peak = (2270, top+190)
    up = bezier([(L+17, floor-330), (1380, floor-330), (1800, top+190), peak])
    down = bezier([peak, (2560, top+190), (2640, floor-700), (2790, floor)])
    k = 2
    big = Image.new('RGB', (W*k, (floor-top+60)*k), PAPER)
    b = ImageDraw.Draw(big)
    at = lambda p: [(round(u*k), round((v-top)*k)) for u, v in p]
    b.polygon(at(up)+at([(peak[0], floor), (L+17, floor)]), fill=UPTINT)
    b.polygon(at(down)+at([(peak[0], floor)]), fill=DOWNTINT)
    for part, c in ((down, RUST), (up, GREEN)):
        q = at(part)
        r = 17*k
        for u, v in q:
            b.ellipse((u-r, v-r, u+r, v+r), fill=c)
    im.paste(big.resize((W, floor-top+60), Image.Resampling.LANCZOS), (0, top))
    t(L, top+80, 'What he expects:', 84, 600, INK)
    t(L, top+230, '“fly higher and higher', 150, 620, GREEN, serif=True)
    t(L, top+392, 'for a while”', 150, 620, GREEN, serif=True)
    t(RR, top+110, '“and then do a 180”', 150, 620, INK, 'r', serif=True)
    t(peak[0]-90, floor-250, 'Here he expects', 96, 700, GREEN, 'r')
    t(peak[0]-90, floor-130, 'to profit.', 96, 700, GREEN, 'r')
    t(2850, floor-300, '“go down', 150, 620, RUST, 'l', serif=True)
    t(2850, floor-140, 'into hell”', 150, 620, RUST, 'l', serif=True)
    y = para(L, floor+110, 'My drawing of what he said. There is no data in it. He calls it “the Icarus graph”.', 82, RR-L, 540, SEC, 1.24)
    d.line((L, y-30, RR, y-30), fill=INK, width=4)

    y += 90
    t(L, y, 'Holly Elmore, the head of PauseAI US, answered:', 84, 600, INK)
    t(L, y+190, '“I do think investing in them is', 200, 620, RUST, serif=True)
    t(L, y+400, 'really playing with fire.”', 200, 620, RUST, serif=True)
    t(L, y+565, 'She called it', 84, 600, INK)
    t(L, y+715, '“morally corrupting to be invested in the bad future in some way.”', 130, 620, RUST, serif=True, width=RR-L)
    y += 800
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+110, 'On air in February 2026 he put his odds of doom at 50%. What he owns today isn’t known.', 86, 560, INK, width=RR-L)
    y += 217
    y = para(L, y+4, 'Source: Doom Debates, episode of June 30, 2026, from 1:11:40, in the transcript that the show publishes.', 71, RR-L, 500, SEC, 1.22)
    return im.crop((0, 0, W, int(y+4)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
