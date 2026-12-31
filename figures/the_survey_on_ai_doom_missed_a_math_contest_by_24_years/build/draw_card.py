"""draw_card.py CARD.png: draws the card from tables/card_rows.tsv and tables/the_28_dates.tsv. The same files always give the same picture."""
import csv, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'build'))
from bigcard import font, curl, W, L, R, PAPER, INK, SEC, RULE, RUST, GRAY
TITLE = ['The survey on AI doom missed', 'a math contest by *24 years*']
TASK = 70                                                       # the size at which the longest task ends left of its dot
SUB = 'When would AI match the best at math? Hollow: the year they named. Full: the day it happened.'
FOOT = ['Named year: an even chance. 45 answered on the Putnam in 2016. Olympiad: a tournament, six experts; it marks 2025 as "projected."',
        'The 28 are 15 tasks. The 9: 3 within a year, 3 not there by June 2023, 3 with a later date. A second reader also has 19, out of 29.',
        'Sources: arXiv 1705.08807, Table S5; arXiv 2401.02843, Figure 2; MathArena; Forecasting Research Institute; Asterisk.']


def rows(n):
    with (ROOT/'tables'/n).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def draw():
    im = Image.new('RGB', (W, 3700), PAPER)
    g = ImageDraw.Draw(im)
    t = lambda x, y, s, f, c=INK, a='ls': g.text((x, y), curl(s), font=f, fill=c, anchor=a)
    y, f = 60, font(196, 650, True)
    for s in TITLE:
        y += 204
        x = L
        for i, part in enumerate(s.split('*')):
            t(x, y, part, f, RUST if i % 2 else INK)
            x += f.getlength(part)
        assert x <= R, s
    y += 104
    f = font(60, 520)
    assert f.getlength(SUB) <= R-L
    t(L, y, SUB, f, SEC)
    A, B = L+30, R-70                                                # 2016 and 2051 on the line of time
    at = lambda year: A+(year-2016)/(2051-2016)*(B-A)
    top = y+80
    C = rows('card_rows.tsv')
    step = 296
    bottom = top+60+step*len(C)
    for yr in (2020, 2030, 2040, 2050):
        g.line((at(yr), top, at(yr), bottom), fill=RULE, width=3)
        t(at(yr), bottom+74, str(yr), font(64, 560), SEC, 'ms')
    g.line((A, bottom, B, bottom), fill=INK, width=5)
    t(A, bottom+74, '2016', font(64, 560), SEC, 'ls')
    for i, r in enumerate(C):
        m = top+60+step*i+step*0.56
        a, b = at(float(r['happened_year'])), at(float(r['named_year']))
        g.rectangle((A-20, m-95, a-60, m+85), fill=PAPER)
        t(A-20, m-14, r['task'], font(TASK, 680))
        t(A-20, m+68, r['asked'], font(66, 520), SEC)
        g.line((a, m, b, m), fill=RUST, width=14)
        g.ellipse((a-34, m-34, a+34, m+34), fill=RUST)
        g.ellipse((b-34, m-34, b+34, m+34), fill=PAPER, outline=INK, width=12)
        big = font(130 if i == 0 else 92, 650, True)
        t((a+b)/2, m-34, r['gap_label'], big, RUST, 'ms')
        hf = font(62, 620)
        t(a-6, m+104, r['happened_label'], hf, RUST, 'ls')
        if float(r['named_year']) > 2045:
            t(b+34, m+104, r['named_label'], hf, INK, 'rs')
        else:
            t(b+58, m+22, r['named_label'], hf, INK, 'ls')
    y = bottom+230
    D = rows('the_28_dates.tsv')
    sooner = sum(r['result'] == 'sooner' for r in D)
    f = font(84, 650, True)
    t(L, y, f'Of {len(D)} of its dates, ', f)
    t(L+f.getlength(f'Of {len(D)} of its dates, '), y, f'{sooner} were more than a year too late.', f, RUST)
    y += 100
    d, gap, sep = 66, 24, 96
    x = L
    for k, color, name in ((sooner, RUST, 'AI came sooner'), (len(D)-sooner, GRAY, 'On time, later or undecided')):
        s = x
        for _ in range(k):
            g.ellipse((x, y-d/2, x+d, y+d/2), fill=color)
            x += d+gap
        assert s+font(62, 620).getlength(f'{name}: {k}') <= R
        t(s, y+104, f'{name}: {k}', font(62, 620))
        x += sep-gap
    y += 170
    f = font(45, 500)
    for s in FOOT:
        y += 60
        assert f.getlength(s) <= R-L, (f.getlength(s), s)
        t(L, y, s, f, SEC)
    return im.crop((0, 0, W, round(y+70)))


if __name__ == '__main__':
    im = draw()
    out = Path(sys.argv[1])
    im.save(out)
    for w in (1000, 390):
        im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS).save(out.with_name(f'preview{w}.png'))
    print('ok', im.size)
