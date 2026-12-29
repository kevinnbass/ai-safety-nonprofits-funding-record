"""Draws CARD.png and two previews: what one foundation paid the employers of three witnesses of September 19, 2023, on one line of time, and two passages."""
import csv
import math
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5000, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GRAY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#9a3e20', '#b9b4a8'


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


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
        need(size >= 32, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))
    P = table('payments_of_good_ventures')
    S = {}
    for r in P:
        k = (r['counted_for'], r['year_to'][:4])
        S[k] = S.get(k, 0)+int(r['dollars'])
    tot = {n: sum(v for (a, _), v in S.items() if a == n) for n in ('CSET', 'RAND', 'CSIS')}
    need(tot == {'CSET': 84860000, 'RAND': 26666667, 'CSIS': 45000}, 'the sums')
    t(L, 190, 'Three experts warned Romney about AI.', 200, 600, serif=True, width=RR-L)
    t(L, 392, 'One donor paid all their employers.', 200, 600, RUST, serif=True, width=RR-L)
    t(L, 488, 'On September 19, 2023 three experts told a Senate subcommittee how dangerous AI could get. The foundation of Facebook', 58, 450, SEC, width=RR-L)
    t(L, 558, 'co-founder Dustin Moskovitz, an early investor in Anthropic, and Cari Tuna had paid their employers more than $100 million.', 58, 450, SEC, width=RR-L)
    d.line((L, 606, RR, 606), fill=INK, width=4)
    x0, x1 = 1120, RR-60

    def X(y, m=1, day=1):
        return x0+(x1-x0)*(y+(m-1)/12+(day-1)/365-2018.9)/(2026.2-2018.9)
    top, bottom = 760, 2010
    for y in range(2019, 2027):
        d.line((X(y), top-20, X(y), bottom), fill=RULE, width=3)
        if y < 2025:
            t(X(y, 7), top-44, str(y), 44, 620, MUTE, 'm')
    hx = X(2023, 9, 19)
    for k in range(top-20, bottom, 34):
        d.line((hx, k, hx, k+18), fill=INK, width=7)
    ys = (930, 1240, 1545, 1850)
    for (n, r, s), y in zip((('Dewey Murdick', 'CSET at Georgetown', '$84.9 million paid'), ('Jeff Alstott', 'RAND', '$26.7 million paid'), ('Gregory Allen', 'CSIS', '$45,000 paid, for a fellow'), ('And then', 'the senators', 'a letter, then a bill')), ys):
        t(L, y-22, n, 62, 760, width=x0-L-80)
        t(L, y+38, r, 46, 500, SEC, width=x0-L-80)
        t(L, y+102, s, 50, 720, RUST, width=x0-L-60)
        d.line((x0-10, y, RR, y), fill='#cfc9bb', width=5)
    for n, y in (('CSET', ys[0]), ('RAND', ys[1]), ('CSIS', ys[2])):
        for (a, k), v in sorted(S.items()):
            if a != n:
                continue
            r = max(12, 92*math.sqrt(v/26666667))
            x = X(int(k), 6, 30)
            d.ellipse((x-r, y-r, x+r, y+r), fill=RUST)
            s = f'${v/1e6:.1f}m' if v > 100000 else f'${v:,}'
            if n == 'CSET':
                t(x-(52 if k == '2023' else 0), y+r+48, s, 44, 660, INK, 'm')
            else:
                t(x-r-20, y+18, s, 44, 660, INK, 'r')
    ax = hx+30
    t(ax, ys[0]-30, '“may exaggerate the threat”', 46, 660, width=RR-ax)
    t(ax, ys[0]+58, 'on chatbots and pandemics', 42, 500, SEC, width=RR-ax)
    t(ax, ys[1]-30, 'until “a lone actor can cause a pandemic”', 46, 660, width=RR-ax)
    t(ax, ys[1]+58, 'unsafe AI “could be held from ... release”', 42, 500, SEC, width=RR-ax)
    t(ax, ys[2]-30, '“a licensing regime”', 46, 660, width=RR-ax)
    t(ax, ys[2]+58, 'for the most advanced AI models', 42, 500, SEC, width=RR-ax)
    y = ys[3]
    for x, a, b, up in ((X(2024, 4, 16), 'April 16, 2024: the letter', 'a license; cites Alstott, RAND, CSET', True), (X(2024, 12, 19), 'Dec. 19, 2024: the bill', 'may stop a release, up to 10 years in prison', False)):
        d.ellipse((x-26, y-26, x+26, y+26), fill=INK)
        if up:
            t(x-26, y-102, a, 46, 660, width=RR-x+26)
            t(x-26, y-48, b, 42, 500, SEC, width=RR-x+26)
        else:
            t(RR, y+78, a, 46, 660, INK, 'r')
            t(RR, y+134, b, 42, 500, SEC, 'r', width=RR-ax)
    t(hx, bottom+52, 'THE HEARING', 44, 760, INK, 'm')
    y = bottom+96
    d.line((L, y, RR, y), fill=INK, width=4)
    mid = 1800
    y += 92
    t(L, y, 'What Mitt Romney told the three', 66, 760, RUST, width=mid-L-60)
    t(L, y+62, 'Page 12 of the record. Romney had come in “more terrified about AI”', 46, 500, SEC, width=mid-L-60)
    x2 = mid+30
    t(x2, y, 'What Romney’s bill had in it', 66, 760, RUST, width=RR-x2)
    t(x2, y+62, 'S. 5616, page 29, with four more senators. It never left the committee', 46, 500, SEC, width=RR-x2)
    ends = []
    for x, wd, name in ((L, mid-L-60, 'hearing_page_12_romney.png'), (x2, RR-x2, 'bill_s5616_page_29_prison.png')):
        c = Image.open(ROOT/'images'/name).convert('RGB')
        k = min((wd-4)/c.width, 470/c.height)
        c = c.resize((round(c.width*k), round(c.height*k)), Image.Resampling.LANCZOS)
        d.rectangle((x, y+100, x+c.width+4, y+104+c.height), fill=RULE)
        im.paste(c, (x+2, y+102))
        ends.append(y+104+c.height)
    d.line((mid-15, y-60, mid-15, max(ends)+30), fill=RULE, width=3)
    t(L, ends[0]+84, 'The donor isn’t in the record, on 52 pages.', 54, 760, RUST, width=mid-L-60)
    t(L, ends[0]+154, 'The same day Anthropic presented its trust, with', 50, 620, width=mid-L-60)
    t(L, ends[0]+218, 'the head of RAND as one of the first trustees.', 50, 620, width=mid-L-60)
    y = max(ends[1]+40, ends[0]+262)
    d.line((L, y, RR, y), fill=INK, width=4)
    for k, line in enumerate(('Dots by size: what Good Ventures paid in the year to June 30, by its tax returns. The donor’s own list dates $10.5 million of RAND’s money October 2, 2023. RAND lives mostly on federal money.',
                              'CSET had named its main funder in public in 2021. The Senate’s rules that we read don’t ask a witness for private donors. No paper found ties the money to what they said.')):
        t(L, y+66+k*60, line, 48, 500, SEC, width=RR-L)
    t(L, y+196, 'Sources   Senate hearing of September 19, 2023; tax returns of Good Ventures; the senators’ letter of April 16, 2024; S. 5616; Anthropic, May 28, 2021, and September 19, 2023.', 44, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, int(y+236)))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
