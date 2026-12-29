"""Draws CARD.png and two previews: what one seat in Congress would bring, by one post of October 20, 2025, three sums to one scale and four marked passages."""
import csv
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
    S = {r['sum']: int(r['dollars']) for r in table('the_sums')}
    F = {r['who']: int(r['dollars'].replace('$', '').replace(',', '')) for r in table('first_day')}
    O = [int(r['number']) for r in table('the_odds')]
    day = sum(F.values())
    need((S['85000'], S['50 million a year'], S['1 billion'], day, F['the AI safety world'], O) == (85000, 50000000, 1000000000, 1478472, 488340, [20, 5, 30]), 'the numbers')
    t(L, 200, 'One seat in Congress:', 210, 600, serif=True, width=RR-L)
    t(L, 405, '$50 million a year for AI safety.', 210, 600, RUST, serif=True, width=RR-L)
    t(L, 505, 'On October 20, 2025 AI safety researcher Eric Neyman asked readers to give to Alex Bores, a new candidate for', 58, 450, SEC, width=RR-L)
    t(L, 577, 'Congress in Manhattan. The post has his guess of what the seat could bring the field from the federal budget.', 58, 450, SEC, width=RR-L)
    d.line((L, 625, RR, 625), fill=INK, width=4)
    t(L, 722, 'Three sums, drawn to one scale', 66, 760, RUST)
    full = RR-L
    rows = (('$85,000', 'more on the first day raises the chance to win by one point, he guessed', S['85000'], INK), ('$1.5 million', 'is what named givers gave Bores that day, a third from people in the AI safety world', day, INK), ('$50 million a year', 'is what he expected for AI safety research if Bores won', S['50 million a year'], RUST))
    y = 842
    for big, small, v, c in rows:
        n = t(L, y, big, 92, 800, c)
        t(L+n+34, y, small, 56, 520, SEC, width=RR-L-n-34)
        d.rectangle((L, y+34, L+max(6, round(full*v/S['50 million a year'])), y+122), fill=c)
        y += 270
    y -= 56
    t(L, y, 'The $1 billion he thought one member “could plausibly” put into the budget: a bar 20 times as long.', 52, 620, width=RR-L)
    y += 60
    d.line((L, y, RR, y), fill=INK, width=4)
    mid = 1800
    x2 = mid+30
    cells = (((L, mid-L-60, 'The gift', '$85,000 for one point', 'neyman_odds.png'), (x2, RR-x2, 'The prize', '$1 billion in the budget', 'neyman_billion.png')),
             ((L, mid-L-60, 'The law', 'A big law: “more scared” people or a new president', 'neyman_scared.png'), (x2, RR-x2, 'The sum', '$50 million a year for safety work', 'neyman_fifty.png')))
    for pair in cells:
        top, low = y, 0
        for x, wd, k, head, name in pair:
            t(x, y+96, head, 66, 760, RUST, width=wd)
            c = Image.open(ROOT/'images'/name).convert('RGB')
            c = c.resize((wd-4, round(c.height*(wd-4)/c.width)), Image.Resampling.LANCZOS)
            d.rectangle((x, y+130, x+wd, y+134+c.height), fill=RULE)
            im.paste(c, (x+2, y+132))
            low = max(low, y+134+c.height)
        d.line((mid-15, top+40, mid-15, low), fill=RULE, width=3)
        y = low+20
    y += 30
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+92, 'What the effort did for Bores, by Neyman’s words of June 26, 2026', 66, 760, RUST, width=RR-L)
    x0, bw = L+560, 1500
    for k, (lab, v) in enumerate((('before', O[1]), ('after', O[2]))):
        yy = y+142+k*104
        t(L, yy+60, f'{lab}: {v}%', 62, 760, INK if k else SEC)
        d.rectangle((x0, yy, x0+bw, yy+76), fill=RULE)
        d.rectangle((x0, yy, x0+round(bw*v/100), yy+76), fill=RUST if k else GRAY)
    t(x0+bw+60, y+202, 'chance to win, out of 100', 52, 620, width=RR-x0-bw-60)
    t(x0+bw+60, y+306, 'Bores lost in June 2026.', 52, 760, width=RR-x0-bw-60)
    y += 392
    d.line((L, y, RR, y), fill=INK, width=4)
    for k, line in enumerate(('One person’s guesses, written “in my personal capacity”. In December 2026 he put the effect of one member lower and stood by the post.',
                              'No paper found says that he or an employer would get any of the money, or that Bores promised that sum.')):
        t(L, y+66+k*62, line, 50, 500, SEC, width=RR-L)
    t(L, y+204, 'Sources   Eric Neyman’s blog, Oct. 20, 2025, the marks are ours; his comment on LessWrong, June 26, 2026; report of Alex Bores for NY to the FEC, no. 1958064.', 44, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, int(y+250)))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
