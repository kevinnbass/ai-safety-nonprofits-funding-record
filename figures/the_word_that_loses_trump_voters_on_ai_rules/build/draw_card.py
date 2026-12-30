"""Draws CARD.png and three previews: a cut-out of the memo, and one question with three words, by 2024 vote."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GRAY, GHOST = '#faf9f5', '#141413', '#4a4843', '#6f6b62', '#e1dcd0', '#b23a14', '#8d887c', '#ece7db'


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

    R = {r['group']: r for r in table('three_words_by_group') if r['asked'] == 'US adults'}
    trump, harris, everybody = R['Trump 2024 voters'], R['Harris 2024 voters'], R['All']
    G, S, B = 'guardrails, % yes', 'regulations, % yes', 'a slowdown, % yes'
    gap = int(trump[G])-int(trump[B])
    need(gap == int(trump['guardrails minus slowdown, points']), 'the gap')

    t(L, 250, 'The word that loses', 240, 600, serif=True)
    t(L, 484, 'Trump voters on AI rules', 240, 600, RUST, serif=True, width=RR-L)
    t(L, 656, f'Change one word, and {gap} points are gone.', 122, 720, width=RR-L)
    y = 722
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+100, '1  The memo says whom that word loses', 78, 780)
    t(L, y+176, 'Athena Insights, founded by a former spokesperson for Nancy Pelosi. Memo of December 11, 2026.', 58, 480, SEC, width=RR-L)
    y += 216
    with Image.open(ROOT/'build/crops/memo.png') as z:
        z = z.convert('RGB')
        k = (RR-L-60)/z.width
        z = z.resize((round(z.width*k), round(z.height*k)), Image.Resampling.LANCZOS)
    d.rectangle((L, y, RR, y+z.height+48), fill='#bdb6a6')
    d.rectangle((L+3, y+3, RR-3, y+z.height+45), fill=z.getpixel((2, 2)))
    im.paste(z, (L+30, y+24))
    y += z.height+48+60
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+100, '2  One question, three words. How many said yes?', 78, 780)
    x = L
    y += 192
    x += t(x, y, '“How much would you support or oppose the federal government imposing ', 76, 480, serif=True)
    d.line((x, y+8, x+400, y+8), fill=RUST, width=8)      # the place of the word
    x += 400+t(x+400, y, ' on the', 76, 480, serif=True)
    need(x <= RR, 'question')
    t(L, y+90, 'development and release of new AI technology to ensure it’s done safely?”', 76, 480, serif=True)
    y += 150
    x0, x1, bar = 1010, 3500, 150      # 0 and 100 percent
    for r, name, dark, light, big in ((trump, 'Trump voters', RUST, '#dd9f88', True), (harris, 'Harris voters', '#5d594f', '#a9a498', False)):
        top = y+30
        t(L, y+104, name, 90, 800, dark)
        y += 146
        for word, key in (('“guardrails”', G), ('“regulations”', S), ('“a slowdown”', B)):
            v = int(r[key])
            t(x0-40, y+102, word, 88, 700, INK, a='r')
            d.rectangle((x0, y, x1, y+bar), fill=GHOST)
            xe = x0+round((x1-x0)*v/100)
            d.rectangle((x0, y, xe, y+bar), fill=dark if key == B else light)
            t(xe-34, y+112, f'{v}%', 112, 800, '#ffffff' if key == B else INK, a='r')
            if key == B:
                xg = x0+round((x1-x0)*int(r[G])/100)
                for q in range(y-2*(bar+22), y+bar, 26):
                    if q > y-2*(bar+22)+bar:
                        d.line((xg, q, xg, min(q+14, y+bar)), fill=dark, width=5)
                n = int(r[G])-v
                d.line((xe+6, y+bar//2, xg-4, y+bar//2), fill=dark, width=7)
                for e, s in ((xe+6, 1), (xg-4, -1)):
                    d.line((e+s*20, y+bar//2-20, e, y+bar//2, e+s*20, y+bar//2+20), fill=dark, width=7, joint='curve')
                t(xg+26, y+(116 if big else 99), f'{n} points', 118 if big else 70, 800, dark, width=RR-xg-40)
            y += bar+22
        y += 24
        if big:
            d.line((L, y, RR, y), fill=RULE, width=3)
            y += 6
    y += 14
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 8
    for s, c, w in (('A slowdown isn’t the same thing as a guardrail, so maybe Trump voters just know the difference. Most of them still said yes to it.', INK, 600),
                    (f'Among all adults “guardrails” ({everybody[G]}%) and “regulations” ({everybody[S]}%) did about the same. The 18 points are 77 minus 59, the memo’s own number is 15.', SEC, 480),
                    ('The other side has a list, too: a guide for conservatives who like AI, by Independent Women’s Voice, drops “anti-regulation” and adds “guardrails”.', SEC, 480),
                    ('Ipsos asked 2,148 US adults, November 4 to 13, 2026. Each got one of the three words, by chance. Yes: strongly or somewhat support. Voters: by 2024 vote.', MUTE, 480)):
        y += 74
        t(L, y, s, 54, w, c, width=RR-L)
    return im.crop((0, 0, W, int(y+60)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
