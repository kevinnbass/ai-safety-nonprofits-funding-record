"""Draws CARD.png and three previews: the offer cut out of the forum page, the reason, who called themselves conservative, and one group that was there already."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, DOT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#c9c2b2'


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

    def crop(name, x, y, width):
        with Image.open(ROOT/'build/crops'/name) as z:
            z = z.convert('RGB')
            k = (width-46)/z.width
            z = z.resize((round(z.width*k), round(z.height*k)), Image.Resampling.LANCZOS)
        d.rectangle((x, y, x+width, y+z.height+40), fill='#bdb6a6')
        d.rectangle((x+3, y+3, x+width-3, y+z.height+37), fill='#ffffff')
        im.paste(z, (x+23, y+20))
        return y+z.height+40

    def line(y, c=INK, w=4):
        d.line((L, y, RR, y), fill=c, width=w)

    t(L, 200, 'AI safety’s biggest donor had “millions”', 206, 600, serif=True, width=RR-L)
    t(L, 412, 'for new groups on the right', 206, 600, RUST, serif=True)
    t(L, 526, 'Open Philanthropy, now Coefficient Giving. The head of its AI policy grants, Luke Muehlhauser, on a public forum in November 2024.', 58, 450, SEC, width=RR-L)
    line(572)
    t(L, 664, '1  The offer, cut out of the forum page', 66, 780)
    y = crop('offer.png', L, 704, RR-L)
    t(L, y+150, '“millions (maybe tens of millions)”', 150, 650, RUST, serif=True)
    t(RR, y+84, '“AI GCR mitigation” is work', 52, 550, SEC, a='r')
    t(RR, y+150, 'against an AI disaster', 52, 550, SEC, a='r')
    y += 210
    line(y)

    x2, w1 = 1900, 1660
    t(L, y+92, '2  The reason: the field leans left', 66, 780)
    low = crop('reason.png', L, y+132, w1)
    S = [r for r in table('what_was_counted') if r['kind'] == 'survey']
    six, all_ = sum(int(r['number']) for r in S), sum(int(r['out of']) for r in S)
    z = t(x2, y+158, str(six), 170, 700, RUST, serif=True)
    t(x2+z+30, y+92, f'of {all_} answers to two surveys of the movement', 58, 650, width=RR-x2-z-30)
    t(x2+z+30, y+158, 'were conservative', 58, 650, RUST, width=RR-x2-z-30)
    yy = y+220
    for r in S:
        n, k = int(r['out of']), int(r['number'])
        t(x2, yy+36, f'{k} of {n} in the survey of {r["what"]}', 48, 550, SEC)
        yy += 66
        for i in range(n):
            a, b = x2+(i % 50)*32, yy+(i//50)*36
            d.ellipse((a, b, a+25, b+25), fill=RUST if i < k else DOT)
        yy += -(-n//50)*36+26
    t(x2, yy+30, 'One dot is one answer. Surveys of February and March 2024.', 44, 450, MUTE)
    y = max(low, yy+30)+50
    line(y)

    t(L, y+92, '3  The corporation behind one group led by a Republican was there already: the Alliance for Secure AI', 66, 780, width=RR-L)
    t(L, y+166, 'Its first tax return begins on August 20, 2024; the Alliance dates its founding to 2025. From that return, and what came after:', 52, 450, SEC, width=RR-L)
    y += 196
    A = table('the_alliance_at_its_start')
    for i in range(0, len(A), 2):
        for x, r in zip((L, x2), A[i:i+2]):
            wd = w1 if x == L else RR-x2
            t(x, y+58, r['line'], 48, 600, MUTE)
            s = r['what it is']
            if s.startswith('$'):
                m, rest = s.split(' ', 1)
                z = t(x, y+168, m, 100, 700, RUST, serif=True)
                t(x+z+24, y+168, rest, 58, 600, width=wd-z-24)
            else:
                t(x, y+136, s, 68, 600, serif=True, width=wd)
        y += 206 if s.startswith('$') else 180
        if i+2 < len(A):
            line(y, RULE, 3)
    line(y)
    t(L, y+92, '4  Whose name is on the check matters, the charity wrote in October 2025', 66, 780, width=RR-L)
    y = crop('funders.png', L, y+130, 2700)+46
    line(y)
    for s, col in (('It was an open offer on a public forum, and nobody was promised a grant. The money is that of donors whom the charity advises.', SEC),
                   ('The corporation behind the Alliance didn’t come out of this offer: it is older. The charity says that it welcomes proposals “from across the political spectrum”.', SEC),
                   ('The survey was filled in by volunteers from two forums, so it is no random sample. The marks in the cut-outs are ours.', SEC),
                   ('Sources: Effective Altruism Forum, Nov. 14 and 19, 2024; Open Philanthropy, Oct. 2025; AE Studio, May 2024; tax returns for 2024 and 2025. Addresses on the page.', MUTE)):
        y += 66
        t(L, y, s, 48, 450, col, width=RR-L)
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
