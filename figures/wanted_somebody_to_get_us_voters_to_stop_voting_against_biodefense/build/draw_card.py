"""Draws CARD.png and three previews: a planner's page on US voters, cut out and marked, its money, and the ten projects beside it."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14'
MONTHS = 'Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.'.split()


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

    def para(x, y, s, size, width, w=450, c=SEC, lh=1.3):
        line = ''
        for z in s.split():
            if line and d.textlength(line+' '+z, font=font(size, w)) > width:
                t(x, y, line, size, w, c)
                y, line = y+round(size*lh), ''
            line = (line+' '+z).strip()
        t(x, y, line, size, w, c)
        return y+round(size*lh)

    def crop(name, x, y, width, scale):
        with Image.open(ROOT/'build/crops'/(name+'.png')) as z:
            z = z.convert('RGB')
            z = z.resize((round(z.width*scale), round(z.height*scale)), Image.Resampling.LANCZOS)
        need(z.width+52 <= width, 'cut-out too wide: '+name)
        h = z.height+44
        d.rectangle((x, y, x+width, y+h), fill='#bdb6a6')
        d.rectangle((x+3, y+3, x+width-3, y+h-3), fill=z.getpixel((2, 2)))
        im.paste(z, (x+26, y+22))
        return y+h

    A, P = table('awards'), table('ten_projects_counted')
    K = {r['key']: r['exact words'] for r in table('quotations')}
    total = sum(int(r['dollars awarded']) for r in A)
    hit = [r['project'] for r in P if int(r['times: voters'])]
    need(len(A) == 5 and len(P) == 10 and hit == ['US Public Support for Biodefense'], 'the tables')
    low, high = [int(v.strip('$k'))*1000 for v in K['seed'].split()[-1].split('\u2013')]
    days = K['decision'].split()[-2]

    t(L, 200, 'Wanted: somebody to get US voters to', 204, 600, serif=True, width=RR-L)
    t(L, 412, '“stop voting against” biodefense', 204, 600, RUST, serif=True, width=RR-L)
    t(L, 526, 'From a project page of BlueDot Impact, a school on AI and pandemics in San Francisco. Read on December 30, 2026.', 58, 450, SEC, width=RR-L)
    d.line((L, 572, RR, 572), fill=INK, width=4)

    t(L, 672, '1  What the page says about your vote', 72, 780)
    y = crop('voters', L, 716, 2360, .912)
    x = 2540
    t(x, 844, f'${total/1e6:.0f} million', 172, 700, RUST, serif=True, width=RR-x)
    yy = para(x, 930, 'in five awards to BlueDot from 2022 to 2025, on the list of Coefficient Giving as of Sept. 11, 2026. Dustin Moskovitz, an early investor in Anthropic, launched the charity with Cari Tuna.', 58, RR-x)
    d.line((x, yy-14, RR, yy-14), fill=RULE, width=3)
    t(x, yy+118, f'${low:,} to ${high:,}', 120, 700, serif=True, width=RR-x)
    yy = para(x, yy+196, f'is what a founder can apply for to start a project like this. The average decision takes {days} days.', 58, RR-x)
    need(yy < y+60, 'the money is longer than the page')
    y += 52
    d.line((L, y, RR, y), fill=INK, width=4)

    t(L, y+98, '2  The right messenger, for the right audience', 72, 780)
    top, x2, w1, k = y+142, 1840, 1660, .6
    t(L, top+50, 'Who should run it', 52, 700, RUST)
    a = crop('owner', L, top+76, w1, k)
    t(L, a+76, 'What has to be worked out', 52, 700, RUST)
    a = crop('questions', L, a+102, w1, k)
    t(x2, top+50, 'What it should look like within a year', 52, 700, RUST)
    b = crop('goal', x2, top+76, w1, k)
    t(x2, b+76, 'The foot of the page, and the five listed awards to the school', 52, 700, RUST)
    b = crop('funded', x2, b+102, w1, k)
    b += 22
    step = max(62, (a-b)/5)
    big = max(int(r['dollars awarded']) for r in A)
    for i, r in enumerate(A):
        yy, m = b+step*i+step*.68, r['day'].split('-')
        t(x2, yy, MONTHS[int(m[1])-1]+' '+m[0], 46, 500, SEC)
        n = int(r['dollars awarded'])
        e = x2+290+max(6, round(n/big*960))
        d.rectangle((x2+290, yy-36, e, yy+4), fill=RUST)
        t(e+20, yy, f'${n:,}', 46, 600)
    y = int(max(a, b+5*step))+40
    d.line((L, y, RR, y), fill=INK, width=4)

    t(L, y+98, '3  Ten projects are looking for a founder. One is about voters.', 72, 780, width=RR-L)
    y += 186
    for i, r in enumerate(P):
        x, yy, on = (L, x2)[i//5], y+(i % 5)*74, r['project'] in hit
        if on:
            d.rectangle((x-14, yy-52, x+w1, yy+18), fill='#f3d5ca')
        t(x, yy, r['project'], 52, 750 if on else 450, RUST if on else INK, width=w1-20)
    y += 4*74+52
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, c in (('Against us: it’s a plan that is looking for a founder, and the page doesn\'t say that anybody has started it. Being ready for a bioweapon is a good idea.', SEC),
                 ('The page wants to “better inform” people and praises Operation Warp Speed under Trump. The awards are general support, not money for this project.', SEC),
                 ('Sources: BlueDot Impact, read on Dec. 30, 2026; Coefficient Giving’s list of awards, as of Sept. 11, 2026; Good Ventures; Anthropic. The marks are ours.', MUTE)):
        y += 68
        t(L, y, s, 48, 450, c, width=RR-L)
    need(y+56 <= W*1.2, f'too tall: {y+56}')
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
