"""draw_card.py CARD.png: draws the card from tables/card_rows.tsv and tables/the_28_dates.tsv. The same files always give the same picture."""
import csv, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'build'))
from bigcard import font, curl, W, L, R, PAPER, INK, SEC, RULE, RUST, GRAY
TITLE = ['The survey on AI doom missed', 'a math contest by *24 years*']
SUB = 'When would AI match the best at math? Hollow: the year they named. Full: the day it happened.'
FOOT = ['Named year: when AI researchers saw an even chance. 45 answered on the Putnam in 2016. Olympiad: a tournament, six experts.',
        'The 28 are 15 tasks. "Not there yet": by the ruling of judges in June 2023. A second reader also counts 26 misses, out of 29.',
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
        t(A-20, m-14, r['task'], font(76, 680))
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
    n = {k: sum(r['result'] == k for r in D) for k in ('sooner', 'not yet', 'on time')}
    f = font(84, 650, True)
    t(L, y, f'{len(D)} of its dates are judged here. ', f)
    t(L+f.getlength(f'{len(D)} of its dates are judged here. '), y, f"{n['sooner']+n['not yet']} missed by more than a year.", f, RUST)
    y += 100
    d, gap, sep = 66, 14, 96
    room = (R-L-2*sep-len(D)*d)/(len(D)-3)
    gap = min(room, 24)
    x = L
    for k, name in (('sooner', 'AI came sooner'), ('not yet', 'Not there yet'), ('on time', 'On time')):
        s = x
        for _ in range(n[k]):
            g.ellipse((x, y-d/2, x+d, y+d/2), fill=RUST if k == 'sooner' else GRAY if k == 'on time' else INK)
            x += d+gap
        t(s, y+104, f'{name}: {n[k]}', font(62, 620))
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
