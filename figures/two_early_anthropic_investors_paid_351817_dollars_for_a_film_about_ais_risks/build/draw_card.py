"""Draws CARD.png and three previews: what the makers of a film about AI want to do with it, who paid $351,817 for it, and whether it is a warning."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, BLUE = '#faf9f5', '#141413', '#4a4843', '#6f6b62', '#e1dcd0', '#b23a14', '#2b4a6f'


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
    Q = {r['what']: r['exact words'] for r in table('quotations')}
    film, game, tallinn = table('payments')
    a, b, c = [int(r['dollars']) for r in (film, game, tallinn)]
    need(film['receiver'] == 'Nice Light' and game['receiver'] == 'Faculty' and tallinn['receiver'] == 'Technology Strategy Roleplay', 'the receivers')

    def t(x, y, s, size=54, w=550, c=INK, serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor='ls')
        return d.textlength(s, font=font(size, w, serif))

    def crop(name, x, y, right, height=0):
        with Image.open(ROOT/'build/crops'/name) as z:
            z = z.convert('RGB')
            k = (right-x-70)/z.width
            z = z.resize((round(z.width*k), round(z.height*k)), Image.Resampling.LANCZOS)
        h = height or z.height+60
        need(h >= z.height+40, 'box too low: '+name)
        d.rectangle((x, y, right, y+h), fill='#bdb6a6')
        d.rectangle((x+3, y+3, right-3, y+h-3), fill='#ffffff')
        im.paste(z, (x+35, int(y+(h-z.height)/2)))
        return y+h

    def rule(y):
        d.line((L, y, RR, y), fill=INK, width=4)

    t(L, 200, f'Two early Anthropic investors paid ${a+b+c:,}', 206, 600, serif=True, width=RR-L)
    t(L, 400, 'for a film about AI’s risks', 206, 600, RUST, serif=True, width=RR-L)
    t(L, 512, '“Intelligence Rising”, 2026: generals, philosophers and scientists play a war game about the next ten years of AI.', 60, 450, SEC, width=RR-L)
    rule(560)
    t(L, 656, '1  What its makers want to do with it, cut out of their donation page', 66, 780, width=RR-L)
    right, x2 = 2500, 2580
    low = crop('act.png', L, 704, right)
    t(x2, 850, f'${a+b+c:,}', 216, 700, RUST, serif=True, width=RR-x2)
    t(x2, 930, 'from two early Anthropic investors:', 54, 600, SEC, width=RR-x2)
    d.line((x2, 972, RR, 972), fill=RULE, width=4)
    t(x2, 1092, f'${a+b:,}', 112, 700, serif=True)
    t(x2, 1162, 'the nonprofit of Dustin Moskovitz', 54, 550, SEC, width=RR-x2)
    t(x2, 1298, f'${c:,}', 112, 700, serif=True)
    t(x2, 1368, 'Jaan Tallinn', 54, 550, SEC)
    y = crop('goal.png', L, max(low, 1390)+34, RR)+50
    rule(y)
    t(L, y+96, '2  Who paid whom, and for what', 66, 780, width=RR-L)
    y += 134
    k = (RR-L-10)/(a+b)

    def bar(x, y, n, col, label):
        w = round(n*k)
        d.rectangle((x, y, x+w, y+150), fill=col)
        t(x+30, y+106, f'${n:,}', 92, 700, '#ffffff', serif=True)
        for i, (s, wt, cc) in enumerate(label):
            t(x+2, y+218+i*66, s, 52, wt, cc, width=(w if n != c else RR-x)-20)
        return x+w

    e = L+t(L, y+62, 'The nonprofit of Dustin Moskovitz', 66, 780, BLUE)
    t(e+40, y+62, 'He put money into Anthropic’s first big round, 2021.', 52, 500, MUTE)
    e = bar(L, y+92, a, BLUE, (('to Nice Light, the film company: “AI Documentary”', 550, INK),))
    bar(e+10, y+92, b, BLUE, (('to Faculty, an AI company: “Wargame for AI Documentary”', 550, INK),))
    t(L+2, y+376, 'Purpose of both on the tax return: “documentary about the potential risks of advanced artificial intelligence”', 52, 450, SEC, width=RR-L)
    y += 424
    d.line((L, y, RR, y), fill=RULE, width=3)
    t(L, y+82, 'Jaan Tallinn', 66, 780, RUST)
    t(L+440, y+82, 'He led that round. He is in the film’s cast, too.', 52, 500, MUTE)
    e = bar(L, y+112, c, RUST, ())
    t(e+50, y+176, 'to the charity behind the war game,', 52, 550, INK)
    t(e+50, y+246, '“for the rough cut of the documentary production”', 52, 550, INK, width=RR-e-50)
    y += 316
    rule(y)
    t(L, y+96, '3  Is it a warning?', 66, 780)
    m = 2230
    t(L, y+176, 'The British Council’s page on the film', 54, 600, SEC)
    t(m, y+176, 'The makers’ donation page', 54, 600, SEC)
    z = crop('stark.png', L, y+206, m-50)
    crop('not_warning.png', m, y+206, RR, z-y-206)
    y = z+48
    rule(y)
    for s, col in (('The makers say it is no warning. Tallinn paid the charity behind the game, not the film company. The tax return names no film and no receiver, only', SEC),
                   (f'“Europe”; the receivers are from the nonprofit’s list, which has ${int(game["dollars on the nonprofit"+chr(39)+"s list"]):,} for Faculty.', SEC),
                   ('Sources: tax return for 2024, the nonprofit’s list of grants, Tallinn’s list of donations, Anthropic, SXSW London, both pages above, Dec. 30, 2026. The marks are ours.', MUTE)):
        y += 72
        t(L, y, s, 52, 450, col, width=RR-L)
    need('the rough cut of the documentary production' in Q['what Tallinn paid for'] and film['purpose in the document'] == game['purpose in the document'] == Q['what the group paid for, twice'], 'the purposes')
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
