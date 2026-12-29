"""Draws CARD.png and two previews: a House form, two letters printed in the same hearing, and the days of a board seat."""
import csv
import sys
from datetime import date
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H, L, R = 3000, 4200, 86, 2914
paper, ink, sec, muted, rule = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0'
rust, yellow = '#9a3e20', '#ffe66b'
title = ['Congress asked. Anthropic’s', 'co-founder answered “N/A”.']


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def need(ok, what):
    if not ok:
        raise ValueError(what)


@lru_cache(None)
def font(n, w, serif):
    f = ImageFont.truetype(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2'), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def draw():
    im = Image.new('RGB', (W, H), paper)
    g = ImageDraw.Draw(im)

    def text(x, y, s, n, w=550, c=ink, serif=False, align='l', limit=None):
        while limit and g.textlength(s, font=font(n, w, serif)) > limit:
            n -= 1
        need(n >= 38, 'too small: '+s)
        g.text((x, y), s, font=font(n, w, serif), anchor=align+'s', fill=c)
        return g.textlength(s, font=font(n, w, serif))

    def line(y, c=ink, width=4):
        g.line((L, y, R, y), fill=c, width=width)

    def crop(name, x, y, wide, marks=()):
        """a piece of the real page, marked in yellow, nothing else changed"""
        p = Image.open(ROOT/'build/crops'/name).convert('RGB')
        for m in marks:
            z = Image.new('RGB', p.size, 'white')
            ImageDraw.Draw(z).rectangle(m, fill=yellow)
            p = ImageChops.multiply(p, z)
        p = p.resize((wide, round(p.height*wide/p.width)), Image.Resampling.LANCZOS)
        im.paste(p, (x, y))
        return y+p.height

    text(L, 160, title[0], 170, 650, ink, True, limit=R-L)
    text(L, 332, title[1], 170, 650, rust, True, limit=R-L)
    text(L, 416, 'Jack Clark, a co-founder, testified for Anthropic in 2024 and in 2025. The House asked the same question twice: “N/A”, then “NO”.', 52, 500, sec, limit=R-L)
    line(450)
    # the two forms
    y = 512
    text(L, y, 'House science committee, February 6, 2024', 50, 700, rust)
    y = crop('form.png', L, y+24, R-L, ((1056, 22, 1370, 78), (562, 82, 1558, 138), (56, 238, 160, 304)))
    g.rectangle((L, 536, R, y), outline=rule, width=4)
    y += 66
    text(L, y, 'House committee on China, June 20, 2025, signed by Clark', 50, 700, rust)
    top = y+24
    y = crop('form_2025.png', L, top, R-L, ((1178, 14, 1512, 62), (928, 72, 1814, 120), (94, 128, 284, 176), (930, 232, 1028, 286)))
    g.rectangle((L, top, R, y), outline=rule, width=4)
    y += 98
    text(L, y, 'Clark was SeedAI’s secretary in 2024. It had signed two letters for the first hearing’s program.', 70, 730, limit=R-L)
    text(L, y+62, 'The program is the National AI Research Resource. Clark told the committee that it’s “critical that the United States invests ambitiously” in it.', 46, 520, sec, limit=R-L)
    y += 84
    mid, wide = 1500, 1390
    ends = []
    for x, day, upper, names, m1, m2 in ((L, 'July 19, 2023: to the leaders of the same committee', 'july_top.png', 'july_names.png', ((60, 60, 870, 154), (60, 340, 870, 426)), ((60, 562, 232, 614),)),
                                         (mid+24, 'Nov. 15, 2023: for the bill that Clark spoke for', 'nov_top.png', 'nov_names.png', ((60, 14, 1000, 66),), ((60, 578, 244, 630),))):
        text(x, y+56, day, 50, 700, rust, limit=wide)
        a = crop(upper, x, y+80, wide, m1)
        g.rectangle((x, a, x+wide, a+26), fill='white')
        a += 13
        b = crop(names, x, a+13, wide, m2)
        ends.append((x, a, b))
    low = max(b for *_, b in ends)
    for x, a, b in ends:
        g.rectangle((x, y+80, x+wide, low), outline=rule, width=4)
        for k in range(x+30, x+wide-30, 40):
            g.line((k, a, k+20, a), fill=muted, width=3)
    y = low+92
    # the days
    text(L, y, 'Among SeedAI’s 38 funders: Anthropic, and a donor backed by an early Anthropic investor.', 70, 730, limit=R-L)
    text(L, y+62, 'Dustin Moskovitz and Cari Tuna are the main funders of Coefficient Giving. Dots: its awards, the first partly for a “policy shop” for policymakers’ requests.', 46, 520, sec, limit=R-L)
    y += 96
    a, b = date(2021, 1, 1), date(2027, 1, 1)
    at = lambda d: L+20+(date.fromisoformat(d)-a).days/(b-a).days*(R-L-40)
    base = y+306
    seat = sorted(r['year'] for r in table('seedai_board_by_returns') if r['name'].upper() == 'JACK CLARK' and r['title'].upper() == 'SECRETARY')
    need(seat == ['2021', '2022', '2023', '2024'], 'four returns')
    x1, x2, x3 = at('2021-09-15'), at('2024-12-31'), at('2025-06-11')
    g.rectangle((x1, base-44, x2, base+44), fill=rust)
    for k in range(int(x2)+8, int(x3), 22):
        g.rectangle((k, base-44, min(k+11, x3), base+44), fill=rust)
    text(x1+24, base+16, 'Clark, secretary of SeedAI', 44, 680, '#ffffff', limit=at('2023-07-19')-x1-40)
    text(x3+36, base+16, 'June 11, 2025: still on SeedAI’s page', 42, 600, rust)
    for yr in range(2021, 2027):
        x = at(f'{yr}-01-01')
        g.line((x, base+58, x, base+80), fill=muted, width=4)
        text(x+10, base+100, str(yr), 44, 560, sec)
    g.line((L, base+58, R, base+58), fill=muted, width=3)
    days = {r['day']: r for r in table('the_days')}
    for d, s, up, al in (('2021-05-28', 'Moskovitz invests in Anthropic', 150, 'l'), ('2023-07-19', 'letter', 90, 'r'), ('2023-11-15', 'letter', 150, 'r'), ('2024-02-06', 'Clark’s form: “N/A”', 214, 'r'), ('2025-06-20', '“NO”', 100, 'l')):
        need(d in days, d)
        x, bold = at(d), d in ('2024-02-06', '2025-06-20')
        g.line((x, base-up, x, base+44), fill=ink, width=8 if bold else 4)
        text(x+(14 if al == 'l' else -14), base-up+34, s, 50 if bold else 44, 760 if bold else 560, ink, align=al)
    top = 1884282
    awards = [(r['day'], int(r['dollars'])) for r in table('the_days') if r['dollars']]
    need([v for _, v in awards] == [1500000, 1610178, 1884282], 'three awards')
    for d, v in awards:
        x, r = at(d), 62*(v/top)**.5
        g.ellipse((x-r, base-170-r, x+r, base-170+r), fill='#1d4e6b')
        g.line((x, base-170+r, x, base-46), fill='#1d4e6b', width=4)
        text(x+r+14, base-176, f'${v:,}', 48, 740, '#1d4e6b')
        text(x+r+14, base-128, date.fromisoformat(d).strftime('%B %Y'), 42, 540, sec)
    y = base+140
    line(y)
    text(L, y+62, 'The forms don’t say what counts as an interest. The seat was unpaid and stood on SeedAI’s page in June 2025. No paper ties Clark to the awards.', 47, 640, limit=R-L)
    text(L, y+118, 'Clark isn’t on SeedAI’s return for 2025, so we can’t say if the seat lasted to June 20. Dashed lines: pages cut and joined.', 45, 520, sec, limit=R-L)
    text(L, y+170, 'Sources   the two House committees; printed hearing, pages 196 to 199; SeedAI’s tax returns and page; Coefficient Giving; Anthropic.', 43, 500, muted, limit=R-L)
    end = y+200
    need(end <= H, 'too high '+str(end))
    return im.crop((0, 0, W, end))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__':
    if '--write' in sys.argv:
        for n, i in pictures():
            i.save(ROOT/n)
            print(n, i.size)
