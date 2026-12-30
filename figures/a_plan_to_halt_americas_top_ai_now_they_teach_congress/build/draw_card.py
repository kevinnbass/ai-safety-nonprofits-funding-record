"""Draws CARD.png and three previews: a think tank's plan to halt AI, its chapter for Congress, and the class it gives the staff of Congress."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, MARK = '#faf9f5', '#141413', '#4a4843', '#6b675e', '#e1dcd0', '#b23a14', '#f6df8e'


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

    def para(x, y, s, size, width, w=480, c=INK, lh=1.2, mark=''):
        """words in lines no wider than width; the words of mark stand on yellow"""
        words, f, line, lines = s.split(), font(size, w, True), [], []
        a = b = -1
        if mark:
            m = mark.split()
            hits = [i for i in range(len(words)) if words[i:i+len(m)] == m]
            need(len(hits) == 1, 'mark: '+mark)
            a, b = hits[0], hits[0]+len(m)
        for i in range(len(words)):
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

    def load(name, scale):
        with Image.open(ROOT/'build/crops'/(name+'.png')) as z:
            z = z.convert('RGB')
        return z.resize((round(z.width*scale), round(z.height*scale)), Image.Resampling.LANCZOS)

    def box(x, y, x2, y2, fill):
        d.rectangle((x, y, x2, y2), fill='#bdb6a6')
        d.rectangle((x+3, y+3, x2-3, y2-3), fill=fill)

    K = {r['key']: r['exact words'] for r in table('quotations')}
    N = {r['what']: int(r['number']) for r in table('what_was_counted')}
    B = table('class_and_memos')

    def said(key, words):
        need(words in K[key], 'not in the table: '+words)
        return '“'+words.replace("'", '’')+'”'

    t(L, 204, 'A plan to halt America’s top AI.', 214, 600, serif=True, width=RR-L)
    t(L, 424, 'Now they teach Congress.', 214, 600, RUST, serif=True)
    t(L, 534, 'The Institute for AI Policy and Strategy, a think tank, teaches staff of the House and Senate on January 22 and 23, 2027.', 58, 450, SEC, width=RR-L)
    d.line((L, 580, RR, 580), fill=INK, width=4)

    t(L, 672, '1  Part 2 of the plan says what Congress should pass', 70, 780)
    y = 712
    z = load('plan_bill', (RR-L-40)/3306)
    h = load('plan_title', .74)
    box(L, y, L+h.width+40, y+h.height+30, '#ffffff')
    im.paste(h, (L+20, y+20))
    x, y2 = L+h.width+110, y+h.height+44
    bottom = y2+z.height+26
    box(L, y2, RR, bottom, '#ffffff')
    im.paste(z, (L+20, y2+13))
    a = t(x, y+180, f"${N['Dollars awarded in May 2026']/1e6:.1f} million", 176, 700, RUST, serif=True, width=RR-x)
    t(x, y+254, 'awarded to the institute in May 2026 by', 50, 550, SEC, width=RR-x)
    t(x, y+318, 'Coefficient Giving, one of its donors.', 50, 550, SEC, width=RR-x)
    t(x, y+382, 'General support, not for the class.', 50, 550, SEC, width=RR-x)
    y = bottom+20

    x2, w1 = 1840, 1700
    ROWS = ((('The most powerful models', 'page 7, called “covered” in the plan', said('stop', 'If a model is covered, work on it must stop immediately.'), 'must stop immediately.”'),
             ('The stock market', 'page 14, the second of two options', said('markets', 'to keep markets temporarily closed'), '“to keep markets temporarily closed”')),
            (('Models in use', 'page 10', said('offline', 'covered models should be taken offline'), 'taken offline”'),
             ('Criminal penalties', 'page 26, for willful violation', said('criminal', 'apply to executives who direct the conduct'), '“apply to executives')))
    for row in ROWS:
        low = y
        for x, (head, at, s, m) in zip((L, x2), row):
            a = t(x, y+70, head, 66, 800, RUST)
            t(x+a+26, y+70, at, 46, 500, MUTE)
            low = max(low, para(x, y+146, s, 64, w1, mark=m))
        y = low-28
        if row is not ROWS[-1]:
            d.line((L, y, RR, y), fill=RULE, width=3)
            y += 6
    y += 8
    d.line((L, y, RR, y), fill=INK, width=4)

    t(L, y+92, '2  All five memos for Congress have their subject in the class, in the same order', 70, 780, width=RR-L)
    y += 164
    t(L, y, 'The class: all seven topics', 54, 700, SEC)
    t(x2+60, y, 'The memos for the new Congress, Nov. 23, 2026: all five', 54, 700, SEC, width=RR-x2-60)
    y += 24
    ks, km = .65, .485
    for i, r in enumerate(B, 1):
        z = load(f'class{i}', ks)
        rh = max(z.height, 106)+8
        box(L, y, L+1640, y+rh, '#ffffff')
        im.paste(z, (L+16, round(y+(rh-z.height)/2)))
        mid = round(y+rh/2)
        if r['title of the memo'] == 'none':
            t(x2+60, mid+18, 'No memo', 54, 500, MUTE)
        else:
            m = load(f'memo{i}', km)
            box(x2+60, y, RR, y+rh, '#ffffff')
            need(m.width < RR-x2-70, 'memo too wide')
            im.paste(m, (x2+76, round(mid-m.height/2)))
            d.line((L+1640, mid, x2+60, mid), fill=RUST, width=8)
        y += rh+11
    y += 10
    d.line((L, y, RR, y), fill=INK, width=4)

    t(L, y+86, '3  And it’s off the record', 70, 780)
    y = round(y+112)
    q, z = load('record_q', .7), load('record_a', .81)
    h = q.height+z.height+20
    box(L, y, L+1640, y+h, q.getpixel((3, 3)))
    im.paste(q, (L+20, y+10))
    im.paste(z, (L+20, y+10+q.height))
    x = x2
    a = t(x, y+122, '25 to 30', 150, 700, serif=True)
    t(x+a+30, y+122, 'staff members', 62, 600, SEC)
    t(x, y+206, 'Only House and Senate staff can apply.', 54, 500, SEC, width=RR-x)
    t(x, y+276, 'Free, lunch offered. Applications close on January 7.', 54, 500, SEC, width=RR-x)
    y += max(h, 300)+18
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, col in (('The plan is for a crisis, and the halt is temporary. Courts would review it, and the broadest powers would end after 18 to 24 months.', SEC),
                   ('The class calls itself educational and the institute nonpartisan. Plan and memos are public. The page of the class mentions neither.', SEC),
                   ('No document we have shows that the plan is taught in the class. The institute says that a publication gives its authors’ views, not its own.', SEC),
                   ('Sources: the institute’s plan of Dec. 15, 2026, and its pages, read on Dec. 30, 2026; Coefficient Giving’s list of grants. Cut out of the real pages, marks ours.', MUTE)):
        y += 68
        t(L, y, s, 52, 450, col, width=RR-L)
    return im.crop((0, 0, W, int(y+40)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
