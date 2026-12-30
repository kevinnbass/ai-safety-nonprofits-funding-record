"""Draws CARD.png and three previews: a sentence out of a forum post of AE Studio's people, the political views in its survey, and two passages on money."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GRAY = '#faf9f5', '#141413', '#4a4843', '#6f6b62', '#e1dcd0', '#b23a14', '#aaa496'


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
        """a cut-out of the post in a thin frame; returns its lower edge"""
        with Image.open(ROOT/'build/crops'/name) as z:
            z = z.convert('RGB')
            z = z.resize((width-56, round(z.height*(width-56)/z.width)), Image.Resampling.LANCZOS)
        h = z.height+48
        d.rectangle((x, y, x+width, y+h), fill='#bdb6a6')
        d.rectangle((x+3, y+3, x+width-3, y+h-3), fill='#ffffff')
        im.paste(z, (x+28, y+24))
        return y+h

    V = table('political_views')
    total, V = V[-1], V[:-1]
    need(sum(int(r['together']) for r in V) == int(total['together']), 'the answers together')
    right = sum(int(r['together']) for r in V if 'conservative' in r['political view'])

    t(L, 200, '“Kinda pretending to be” conservative:', 200, 600, serif=True, width=RR-L)
    t(L, 412, 'AI safety’s problem with Republicans', 200, 600, RUST, serif=True, width=RR-L)
    t(L, 522, 'What the AI company AE Studio told the AI safety movement on the forum LessWrong on November 15, 2024', 58, 450, SEC, width=RR-L)
    d.line((L, 572, RR, 572), fill=INK, width=4)
    t(L, 672, '1  Its advice on who should talk to Republican lawmakers', 76, 780)
    y = crop('advice.png', L, 716, RR-L)
    y += 54
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+102, '2  It had asked the movement for its politics', 76, 780)
    top = y+150
    # left: the number; right: one dot a person
    t(L, top+330, str(right), 440, 650, RUST, serif=True)
    t(L+290, top+210, 'of about 375', 88, 700, RUST, serif=True)
    t(L+290, top+318, 'people', 88, 700, RUST, serif=True)
    for k, s in enumerate(('called themselves', 'conservative.')):
        t(L, top+436+k*78, s, 68, 650)
    e, a = int(total['effective altruists']), int(total['AI safety researchers'])
    for k, s in enumerate(('One dot is one person,', f'{int(total["together"])} answers that the', 'company published:', f'{e} effective altruists,', f'{a} safety researchers.')):
        t(L, top+626+k*68, s, 54, 450, SEC)
    x0, xn, xd, step, r = 1010, 1960, 2010, 32.4, 13
    y = top
    for v in V:
        n = int(v['together'])
        c = RUST if 'conservative' in v['political view'] else GRAY
        per = 46
        rows = (n-1)//per+1
        h = max(rows*34, 56)+58
        mid = y+h/2
        name = v['political view'].replace('Something else, in their own words', 'Something else, own words')
        t(x0, mid+20, name, 58, 700 if c == RUST else 550, c if c == RUST else INK)
        t(xn, mid+20, str(n), 62, 750, c if c == RUST else INK, 'r')
        for i in range(n):
            cx, cy = xd+r+(i % per)*step, mid+(i//per-(rows-1)/2)*34
            d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=c)
        y += h
        if v is not V[-1]:
            d.line((x0, y, RR, y), fill=RULE, width=3)
    y = max(y, top+626+4*68)+44
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+102, '3  It wanted government money for the kind of work it does', 76, 780, width=RR-L)
    y += 150
    for name, label in (('money.png', ('The post, on what', 'Washington should do')), ('footnote.png', ('The post’s footnote', 'on that kind of work'))):
        b = crop(name, 1010, y, RR-1010)
        for k, z in enumerate(label):
            t(L, (y+b)//2-12+k*76, z, 62, 600, SEC)
        y = b+30
    y += 24
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, col in (('The post warns against “feigning allegiance”, and its authors call themselves “conservative-leaning”. It names nobody who pretended.', SEC),
                   ('People volunteered for the survey, so it isn’t a fair sample. Most of the effective altruists hadn’t really engaged with AI safety.', SEC),
                   ('Sources: AE Studio’s people on LessWrong, Nov. 15 and May 3, 2024, and the survey answers that the company published. The marks are ours.', MUTE)):
        y += 68
        t(L, y, s, 50, 450, col, width=RR-L)
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
