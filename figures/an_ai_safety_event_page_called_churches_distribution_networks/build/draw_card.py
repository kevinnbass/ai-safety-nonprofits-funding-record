"""Draws CARD.png and two previews: the event page and what the last lesson asks."""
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

    EV, Q = table('the_event_page'), table('the_requests')
    need([r['part'] for r in EV if r['marked on the card'] == 'yes'] == ['the sentence'], 'the marked sentence')

    t(L, 212, 'An AI-safety event page called', 226, 600, serif=True, width=RR-L)
    t(L, 446, 'churches “distribution networks”.', 226, 600, RUST, serif=True, width=RR-L)
    t(L, 566, 'The page announced a talk by Project Imago Dei, a Christian group, in San Francisco.', 76, 520, SEC, width=RR-L)
    d.line((L, 618, RR, 618), fill=INK, width=4)

    # 1: the page
    y, lw, X2 = 722, 2000, 2190
    t(L, y, '1  What the event page said', 78, 780, width=lw)
    t(L, y+80, 'Luma, for August 1, 2026. The yellow is mine.', 58, 480, SEC)
    with Image.open(ROOT/'build/crops/event_page.png') as c:
        need(c.width == lw, 'the cut-out')
        im.paste(c.convert('RGB'), (L, y+122))
        low = y+122+c.height
    d.rectangle((L, y+122, L+lw, low), outline='#cfc8b8', width=3)

    # 2: the requests
    t(X2, y, '2  What a churchgoer could do', 78, 780, width=RR-X2)
    t(X2, y+80, 'The group’s last lesson, November 2026', 58, 480, SEC, width=RR-X2)
    yy = y+122
    rows = [r for r in Q if r['on the card'] == 'yes']
    need([r['in one word'] for r in rows] == ['Pray', 'Share', 'Contact officials', 'Give'], 'the four requests')
    for r in rows:
        d.line((X2, yy, RR, yy), fill=RULE, width=4)
        t(X2, yy+118, r['in one word'], 112, 640, RUST, serif=True)
        t(RR, yy+114, 'page '+r['page'], 58, 620, SEC, a='r')
        s, m = r['its words'], r['marked on the card']
        yy = para(X2, yy+226, '“'+('' if s[0].isupper() else '… ')+s+'”', 84, RR-X2, 480, lh=1.24, mark=m+('”' if s.endswith(m) else ''))+22
    d.line((X2, yy, RR, yy), fill=RULE, width=4)
    need(low-160 < yy < low+10, f'right column {yy} {low}')

    # the foot
    y = low+64
    d.line((L, y, RR, y), fill=INK, width=4)
    y = para(L, y+104, 'The group is Christian. The page was public and names no author.', 92, RR-L, 700, INK, 1.2, serif=False)
    y = para(L, y+4, 'The lessons came three months later and don’t have this sentence. They are fair in tone, speak openly of extinction risk and say who helped pay.', 80, RR-L, 500, SEC, 1.22, serif=False)
    t(L, y-6, 'Sources: the event page on Luma; “A Message from Mordecai”, pages 33 and 35. Addresses are on the page.', 52, 470, MUTE, width=RR-L)
    y += 44
    need(y <= W*1.2, f'too high {y}')
    return im.crop((0, 0, W, int(y)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
