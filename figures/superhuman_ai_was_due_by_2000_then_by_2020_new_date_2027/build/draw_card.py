"""Draws CARD.png and three previews: five calendar leaves, two crossed out and three open, and what the people with the dates wanted. All words come out of tables/."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, RULE, RUST = '#faf9f5', '#141413', '#4a4843', '#d3ccbc', '#b23a14'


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


def curly(s):
    return s.replace("'", '’')


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 58, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def lines_of(s, size, width, w, serif):
        out, line = [], ''
        for z in s.split():
            z = z.replace('~', ' ')
            if line and d.textlength(line+' '+z, font=font(size, w, serif)) > width:
                out.append(line)
                line = z
            else:
                line = (line+' '+z).strip()
        return out+[line]

    def para(x, y, s, size, width, w=450, c=INK, lh=1.2, serif=True):
        for z in lines_of(s, size, width, w, serif):
            t(x, y, z, size, w, c, serif=serif)
            y += size*lh
        return y

    C = table('the_calendar')
    X = {r['what for']: r for r in table('other_passages')}
    need([r['state'] for r in C] == ['passed']*2+['open']*3, 'two passed, three open')
    t(L, 226, 'Superhuman AI was due by 2000,', 222, 600, serif=True)
    n = t(L, 452, 'then by 2020.', 222, 600, serif=True)
    need(L+n+56+t(L+n+56, 452, 'New date: 2027.', 222, 600, RUST, serif=True) <= RR, 'the headline is too wide')
    y = para(L, 574, 'Five dates for AI smarter than people, given since the 1960s. Two have passed, three are open.', 74, RR-L, 520, SEC, 1.22, serif=False)
    y -= 34
    tx, step = L+640, 380
    for r in C:
        gone = r['state'] == 'passed'
        d.line((L, y, RR, y), fill=RULE, width=4)
        x1, y1, x2, y2 = L, y+26, L+570, y+step-26
        d.rectangle((x1, y1, x2, y2), fill='#ffffff', outline=INK if gone else RUST, width=6)
        d.rectangle((x1, y1, x2, y1+96), fill=INK if gone else RUST)
        t((x1+x2)/2, y1+73, r['leaf top'], 70, 760, PAPER, 'm')
        t((x1+x2)/2, y2-46, r['leaf year'], 200, 620, INK if gone else RUST, 'm', serif=True)
        if gone:
            for a, b in (((x1+30, y1+116), (x2-30, y2-20)), ((x1+30, y2-20), (x2-30, y1+116))):
                d.line((a, b), fill=INK, width=13)
        base = y+102
        n = t(tx, base, r['who'], 94, 780)
        t(tx+n+30, base, r['said on'], 74, 500, SEC)
        t(RR, base, r['what it was'], 74, 680, INK if gone else RUST, 'r')
        words = '“'+r['its words']+'”'
        if r['number'] == '2':
            words = '“2005-2020”, “peak at 2008-2010”'
            need(words.replace('“', '').replace('”', '').replace(',', '') == r['its words'], 'the poll')
        size = 102
        most = 1 if r['in plain words'] else 2
        while len(lines_of(curly(words), size, RR-tx, 480, True)) > most:
            size -= 1
        need(size >= 82, 'words too long')
        yy = para(tx, base+114, curly(words), size, RR-tx, 480, INK, 1.12)
        if r['in plain words']:
            t(tx, yy-6, r['in plain words'], 74, 500, SEC, width=RR-tx)
        y += step
    d.line((L, y, RR, y), fill=INK, width=6)

    # what they wanted
    gap, mid = 110, (L+RR)/2
    cw = mid-gap/2-L
    ends = []
    for x, head, c, rows in (
            (L, 'THEN: bring it soon', INK, (('then: Good', 'I. J. Good, the 1960s'), ('then: Yudkowsky', 'Eliezer Yudkowsky, an essay begun in 1996'))),
            (mid+gap/2, 'NOW: ban it or pause it', RUST, (('now: Yudkowsky', 'Eliezer Yudkowsky, April 2026'), ('now: the group', 'Kokotajlo and five others, Nov. 2026')))):
        t(x, y+118, head, 94, 780, c, width=cw)
        yy = y+238
        for k, by in rows:
            yy = para(x, yy, '“'+curly(X[k]['its words'])+'”', 82, cw, 480, INK, 1.16)
            t(x, yy+2, by, 66, 560, SEC, width=cw)
            if k == 'then: Good':
                need('extinction' in X['then, later: Good']['its words'], 'Good, later')
                yy += 88
                t(x, yy, 'By 1998 Good suspected “extinction” instead of “survival”.', 66, 680, RUST, width=cw)
            yy += 126
        ends.append(yy)
    d.line((mid, y+50, mid, max(ends)-90), fill=RULE, width=4)
    y = max(ends)-64
    d.line((L, y, RR, y), fill=INK, width=6)

    # how a date is made, and the oldest remark on it
    ends = []
    mid = 2230
    for x, cw, head, k, by in (
            (L, mid-gap/2-L, 'How Kokotajlo got to 2027 in 2023', 'the math', 'Daniel Kokotajlo, Nov. 10, 2023, on human-level AI'),
            (mid+gap/2, RR-mid-gap/2, 'What Vinge noted in 1993', 'the pattern', 'passing on a remark by Charles Platt')):
        t(x, y+112, head, 86, 780, width=cw)
        w = curly(X[k]['its words'])
        w = 'AI enthusiasts “'+w+'”' if k == 'the pattern' else '“'+w+'”'
        yy = para(x, y+224, w, 82, cw, 480, INK, 1.16)
        t(x, yy+2, by, 66, 560, SEC, width=cw)
        ends.append(yy+2)
    d.line((mid, y+50, mid, max(ends)+16), fill=RULE, width=4)
    y = max(ends)+58
    d.line((L, y, RR, y), fill=INK, width=6)
    y = para(L, y+84, 'A date that passed does not prove the next one wrong. The group moved its date closer because AI has been speeding up. ASI: superhuman AI. SAR: an AI as good as the best human AI researchers.', 66, RR-L, 560, INK, 1.22, serif=False)
    y = para(L, y+2, 'This is a choice and not every date ever given. Every quotation is linked on this card’s page.', 60, RR-L, 470, SEC, 1.22, serif=False)
    return im.crop((0, 0, W, int(y-10)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size, round(p.height/p.width, 3))
