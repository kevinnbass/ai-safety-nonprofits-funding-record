"""Draws CARD.png and three previews: two tasks cut out of a job ad of the Alliance for Secure AI, the pay, and the group's ad for unions beside it."""
import csv
import re
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, BLUE, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2b4a6f', '#f6df8e'
YELLOW = ('patriotic Americans', 'civil rights', 'narrative', 'storytelling', 'sovereignty', 'pro-worker')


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
    said = [r['exact words'] for r in table('quotations')]

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def wrap(s, f, width):
        lines, line = [], ''
        for z in s.split():
            if line and d.textlength(line+' '+z, font=f) > width:
                lines.append(line)
                line = z
            else:
                line = (line+' '+z).strip()
        return lines+[line]

    def quote(x, y, s, width, size=80, lh=94):
        """exact words of an ad in quotation marks; the words in YELLOW are marked where they stand on one line"""
        need(any(s in k for k in said), 'not in the table: '+s)
        f = font(size, 480, True)
        for i, line in enumerate(wrap('“'+s+'”', f, width)):
            for m in YELLOW:
                k = line.find(m)
                if k >= 0:
                    x1 = x+d.textlength(line[:k], font=f)
                    d.rectangle((x1-8, y+i*lh-size*.8, x1+d.textlength(m, font=f)+8, y+i*lh+size*.27), fill=MARK)
            d.text((x, y+i*lh), line, fill=INK, font=f, anchor='ls')
        return y+i*lh

    def crop(name, y, x2):
        """a cut-out of the saved page, in a frame from the left edge to x2"""
        with Image.open(ROOT/'build/crops'/name) as z:
            z = z.convert('RGB')
            k = (x2-L-60)/z.width
            z = z.resize((round(z.width*k), round(z.height*k)), Image.Resampling.LANCZOS)
        h = z.height+52
        d.rectangle((L, y, x2, y+h), fill='#bdb6a6')
        d.rectangle((L+3, y+3, x2-3, y+h-3), fill=z.getpixel((2, 2)))
        im.paste(z, (L+30, y+26))
        return y+h

    pay = next(r['exact words'] for r in table('quotations') if r['exact words'].startswith('$'))
    low, high = pay.split('–')
    m, day, year = re.search(r'(\d\d)/(\d\d)/(\d{4})', next(s for s in said if s.startswith('Date Posted'))).groups()
    need(m == '07', 'the month')

    t(L, 208, 'Veterans, cops, firefighters:', 216, 600, serif=True, width=RR-L)
    t(L, 418, 'an AI group was hiring to line them up', 216, 600, RUST, serif=True, width=RR-L)
    t(L, 530, 'Two tasks out of a job ad of the Alliance for Secure AI, an AI safety group in Washington.', 60, 450, SEC, width=RR-L)
    d.line((L, 574, RR, 574), fill=INK, width=4)

    x2, x = 2420, 2500
    t(L, 662, 'Whom to recruit', 62, 750, RUST)
    y = crop('posts.png', 692, x2)
    t(L, y+90, 'A task for when there is news about AI', 62, 750, RUST)
    y = crop('letters.png', y+120, x2)
    t(x, 860, 'The pay in the ad', 62, 550, SEC)
    big = 196
    while d.textlength('to '+high, font=font(big, 700, True)) > RR-x:
        big -= 1
    t(x, 1050, low, big, 700, serif=True)
    t(x, 1240, 'to '+high, big, 700, serif=True)
    t(x, 1335, 'a year', 62, 550, SEC)
    d.line((x, 1500, RR, 1500), fill=RULE, width=4)
    t(x, 1650, 'The ad was posted', 62, 550, SEC)
    t(x, 1845, f'July {int(day)},', big, 700, serif=True, width=RR-x)
    t(x, 2035, year, big, 700, serif=True, width=RR-x)

    y += 56
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+100, 'On the same day the same group posted an ad for unions, too', 80, 780, width=RR-L)
    y += 130
    c1, c2, w1, w2 = 600, 2080, 1400, RR-2080
    t(c1, y+70, 'The ad for veterans, cops, firefighters', 60, 750, RUST, width=w1)
    t(c2, y+70, 'The ad for unions', 60, 750, BLUE, width=w2)
    y += 100
    d.line((L, y, RR, y), fill=RULE, width=4)
    for r in table('two_ads_side_by_side'):
        t(L, y+92, r['what'], 56, 700, SEC, width=c1-L-30)
        a = quote(c1, y+94, r['the ad for veterans, police and firefighters'], w1)
        b = quote(c2, y+94, r['the ad for unions'], w2)
        y = max(a, b)+48
        d.line((L, y, RR, y), fill=RULE, width=3)
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, col in (('The ad doesn’t say that anybody writes the letters for the veterans. They may mean every word, and advocacy groups often organize letters.', SEC),
                   ('The ad is from July 2026, so the job is probably filled. Other words for other people are normal, and both ads want “secure AI”.', SEC),
                   ('Sources: two ads of the Alliance for Secure AI on the job board of the Public Affairs Council, read December 30, 2026. Marks are ours.', MUTE)):
        y += 70
        t(L, y, s, 52, 450, col, width=RR-L)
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
