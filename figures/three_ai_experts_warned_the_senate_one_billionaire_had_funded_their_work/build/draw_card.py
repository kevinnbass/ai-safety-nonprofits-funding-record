"""Draws CARD.png and two previews: the money of one couple in the work of three witnesses of July 25, 2023, on one line of time, and two passages of the record."""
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
    P, V = table('payments_of_good_ventures'), {r['word']: int(r['times']) for r in table('words_in_the_record')}
    berk = {r['year_to'][:4]: 0 for r in P if 'BERKELEY' in r['receiver'].upper()}
    for r in P:
        if 'BERKELEY' in r['receiver'].upper():
            berk[r['year_to'][:4]] += int(r['dollars'])
    cais = sum(int(r['dollars']) for r in P if r['receiver'] == 'CENTER FOR AI SAFETY')
    need((sum(berk.values()), cais, V['Moskovitz'], V['Google']) == (9579968, 9185729, 0, 28), 'the numbers')
    t(L, 190, 'Three AI experts warned the Senate.', 200, 600, serif=True, width=RR-L)
    t(L, 392, 'One billionaire had funded their work.', 200, 600, RUST, serif=True, width=RR-L)
    t(L, 488, 'On July 25, 2023 three witnesses told a Senate subcommittee about the dangers of AI. The money of Facebook co-founder', 58, 450, SEC, width=RR-L)
    t(L, 558, 'Dustin Moskovitz, the foundation Good Ventures and the donor group Open Philanthropy stood in the work of all three.', 58, 450, SEC, width=RR-L)
    d.line((L, 606, RR, 606), fill=INK, width=4)
    x0, x1 = 1120, RR-60

    def X(y, m=1, day=1):
        return x0+(x1-x0)*(y+(m-1)/12+(day-1)/365-2013.8)/(2023.95-2013.8)
    top, bottom = 760, 2010
    for y in range(2014, 2024):
        d.line((X(y), top-20, X(y), bottom), fill=RULE, width=3)
        t(X(y)+(X(2015)-X(2014))/2 if y < 2023 else X(2023, 4), top-44, str(y), 44, 620, MUTE, 'm')
    hx = X(2023, 7, 25)
    for k in range(top-20, bottom, 34):
        d.line((hx, k, hx, k+18), fill=INK, width=7)
    rows = (('Dario Amodei', 'head of Anthropic', ''), ('Stuart Russell', 'Berkeley professor', '$9.6 million paid to the center'), ('Yoshua Bengio', '“godfather of AI”', '$1.6 million awarded'), ('Center for AI Safety', 'its sentence, signed by all three', '$9.2 million in one year'))
    ys = (930, 1240, 1545, 1850)
    for (n, r, s), y in zip(rows, ys):
        t(L, y-22, n, 62, 760, width=x0-L-80)
        t(L, y+38, r, 46, 500, SEC, width=x0-L-80)
        if s:
            t(L, y+102, s, 50, 720, RUST, width=x0-L-60)
        d.line((x0-10, y, RR, y), fill='#cfc9bb', width=5)
    t(L, ys[0]+102, 'paid work, advice, an investment', 50, 720, RUST, width=x0-L-60)

    def dot(x, y, v=None, fill=RUST):
        r = 26 if v is None else max(14, 58*math.sqrt(v/9185729)*1.55)
        d.ellipse((x-r, y-r, x+r, y+r), fill=fill)
        return r
    y = ys[0]
    dot(X(2014), y)
    t(X(2014)-14, y-58, '“recently started paying Dario for work”', 46, 660)
    t(X(2014)-14, y+76, 'out of the foundation’s money, for advice on biology', 42, 500, SEC)
    dot(X(2021, 5, 28), y)
    d.line((X(2020, 9, 11), y-40, X(2020, 9, 11), y+40), fill=RUST, width=6)
    t(hx-30, y+76, 'September 2020: “one of our technical advisors”, on AI', 42, 500, SEC, 'r')
    t(X(2021, 5, 28), y-58, 'Moskovitz invests in Anthropic’s first round', 46, 660, INK, 'm')
    y = ys[1]
    t(X(2016, 8, 29)-20, y-122, '$5.6 million award launches the center', 46, 660)
    d.line((X(2016, 8, 29), y-104, X(2016, 8, 29), y), fill=RUST, width=6)
    for k, v in sorted(berk.items()):
        r = dot(X(int(k), 6, 30), y, v)
        if v > 100000:
            t(X(int(k), 6, 30)-(72 if k == '2023' else 0), y+r+48, f'${v/1e6:.1f}m', 42, 640, INK, 'm')
    d.line((X(2020, 1, 15), y-52, X(2020, 1, 15), y), fill=RUST, width=6)
    t(X(2020, 1, 15)+10, y-70, '$17,000 award for the book’s publicity', 42, 620, INK, 'm')
    y = ys[2]
    r = dot(X(2017, 7), y, 1600000)
    t(X(2017, 7)+r+18, y-30, '“significant overlap between his perspective on AI safety and ours”', 46, 660, width=hx-X(2017, 7)-r-40)
    t(X(2017, 7)+r+18, y+56, 'the donor group on its award of July 2017, for four years', 42, 500, SEC)
    dot(X(2023, 5, 15), y, 50000)
    t(hx-30, y+114, 'May 2023: $50,000 more, for a workshop at Bengio’s institute', 42, 500, SEC, 'r')
    y = ys[3]
    r = dot(X(2023, 6, 1), y, cais)
    t(X(2023, 6, 1)-r-24, y-28, 'May 30, 2023: the sentence on extinction', 46, 660, INK, 'r')
    t(X(2023, 6, 1)-r-24, y+54, 'the money: July 2022 to June 2023', 42, 500, SEC, 'r')
    t(hx+20, bottom+52, 'THE HEARING', 44, 760, INK, 'r')
    y = bottom+96
    d.line((L, y, RR, y), fill=INK, width=4)
    mid = 1800
    y += 92
    t(L, y, 'All three signed it. So did Moskovitz', 66, 760, RUST, width=mid-L-60)
    t(L, y+62, 'Russell’s statement to the senators, page 74 of the record', 46, 500, SEC, width=mid-L-60)
    x2 = mid+30
    t(x2, y, 'A senator asked who controls this technology', 66, 760, RUST, width=RR-x2)
    t(x2, y+62, 'Josh Hawley to Amodei, page 13 of the record', 46, 500, SEC, width=RR-x2)
    ends = []
    for x, wd, name in ((L, mid-L-60, 'russell_statement_page_74.png'), (x2, RR-x2, 'hearing_page_13_hawley.png')):
        c = Image.open(ROOT/'images'/name).convert('RGB')
        c = c.resize((wd-4, round(c.height*(wd-4)/c.width)), Image.Resampling.LANCZOS)
        d.rectangle((x, y+100, x+wd, y+104+c.height), fill=RULE)
        im.paste(c, (x+2, y+102))
        ends.append(y+104+c.height)
    d.line((mid-15, y-60, mid-15, max(ends)+150), fill=RULE, width=3)
    t(L, ends[0]+76, 'Moskovitz’s foundation paid the center behind the sentence.', 50, 620, width=mid-L-60)
    n = t(x2, ends[0]+76, f'Google stands {V["Google"]} times in the record.', 50, 620, width=RR-x2)
    t(x2, ends[0]+142, 'Moskovitz not once, on 88 pages.', 50, 760, RUST, width=RR-x2)
    t(L, ends[0]+142, 'Sam Altman and many others signed it, too.', 50, 620, SEC, width=mid-L-60)
    y = max(ends)+190
    d.line((L, y, RR, y), fill=INK, width=4)
    for k, line in enumerate(('Dots by size: what Good Ventures paid in the year to June 30, by its tax returns. Strokes: a day. Bengio’s dots are awards; if they were paid isn’t shown. Amodei’s have no sum.',
                              'The donor published its awards. Bengio and Russell were famous long before. Nothing here says that money changed what a witness said.',
                              'After the hearing, by June 2025, Good Ventures paid Bengio’s institute $2.9 million.')):
        t(L, y+66+k*60, line, 48, 500, SEC, width=RR-L)
    t(L, y+256, 'Sources   Senate hearing 118–, July 25, 2023; Open Philanthropy’s and GiveWell’s pages of 2014 to 2023; tax returns of Good Ventures; Anthropic, May 28, 2021; Center for AI Safety.'.replace(' 118–,', ' of'), 44, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, int(y+296)))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
