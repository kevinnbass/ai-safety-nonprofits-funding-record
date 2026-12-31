"""Draws CARD.png and two previews: 14 acts of AI policy and who says that it had a part in each, and one donor's AI awards added up by day beside what it said of its own impact."""
import csv
import sys
from datetime import date
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
CH = 625
PAPER, INK, SEC, MUTE, RULE, RUST, FILL = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#ecd3c8'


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


def money(n):
    if n >= 10**9:
        return f'${n/10**9:.2f} billion'
    return f'${n/10**6:.1f} million' if n >= 10**6 else f'${n:,}'


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def quote(x, y, lines, mark, size, a='l'):
        """Words of a paper in large type; the words in mark get a colored ground."""
        for n, line in enumerate(lines):
            b = y+n*round(size*1.24)
            f = font(size, 520, True)
            x0 = x-(d.textlength(line, font=f) if a == 'r' else 0)
            for m in mark:
                if m in line:
                    u = x0+d.textlength(line[:line.index(m)], font=f)
                    d.rectangle((u-6, b-size*0.80, u+d.textlength(m, font=f)+6, b+size*0.26), fill='#f3d9a0')
            t(x0, b, line, size, 520, serif=True)

    def disc(x, y, kind):
        d.ellipse((x-21, y-21, x+21, y+21), fill=RUST if kind == 'yes' else PAPER, outline=RUST if kind != 'none shown' else '#a9a294', width=5)
        if kind == 'its sister charity':
            d.pieslice((x-21, y-21, x+21, y+21), 90, 270, fill=RUST)

    R, A, Q = table('who_claims_a_part_in_14_acts'), table('ai_awards_added_up_day_by_day'), table('the_donor_on_its_own_impact')
    acts = list(dict.fromkeys(r['act'] for r in R))
    need(len(acts) == 14 and len(R) == 26, 'the 14 acts')
    t(L, 180, 'AI safety claims a “major impact”', 198, 600, serif=True)
    t(L, 364, 'on “approximately all” big AI policy.', 198, 600, RUST, serif=True)
    t(L, 474, 'Luke Muehlhauser, who leads the AI governance grants at Coefficient Giving, a big donor of AI safety, thinks so. Who claims a part?', 58, 480, SEC, width=RR-L)
    d.line((L, 506, RR, 506), fill=INK, width=4)

    # 1 the acts
    XW, XQ, XM = 900, 1790, 2985
    y = 586
    t(L, y, '1  Every one of 14 big acts has somebody who claims a part', 66, 780)
    t(L, y+66, 'My list, 14 acts. Trump’s order of June 2026 is on it. His other orders on AI, the end of the diffusion rule on chips and the sale', 50, 600)
    t(L, y+126, 'of H200 chips to China aren’t: nothing here says that anybody from AI safety claims them.', 50, 600)
    y += 206
    for x, s in ((L, 'The act'), (XW, 'Who claims a part'), (XQ, 'In their own words'), (XM, 'Paid by this donor before')):
        t(x, y, s, 46, 650, SEC, width=RR-x)
    y += 20
    rh = 70
    for act in acts:
        rows = [r for r in R if r['act'] == act]
        d.line((L, y, RR, y), fill=RULE, width=4)
        y += 5
        h = max(len(rows)*rh, 109)
        t(L, y+53, act, 57, 760, width=XW-L-30)
        t(L, y+100, rows[0]['day on the card']+', '+rows[0]['what it is'], 45, 480, SEC, width=XW-L-30)
        off = (h-len(rows)*rh)//2
        for k, r in enumerate(rows):
            b = y+off+k*rh+53
            m = r['had this donor paid it before']
            hot = m == 'yes'
            t(XW, b, r['who claims a part'], 53, 700 if hot else 550, width=XQ-XW-36)
            w = r['its words on the card']
            w = w if w.startswith('the “') else '“'+w+'”'
            z = t(XQ, b, w, 59, 520, serif=True, width=XM-XQ-30)
            if r['note on the card']:
                t(XQ+z+22, b, r['note on the card'], 46, 480, SEC, width=XM-XQ-z-50)
            n = int(r['dollars paid before'])
            if m in ('works at this donor', 'not counted'):
                t(XM, b, 'works at this donor' if m == 'works at this donor' else 'paid, see CHIPS Act', 48, 480, SEC)
                continue
            disc(XM+22, b-18, m)
            t(XM+60, b, money(n) if n else 'none shown', 51, 720 if n else 480, RUST if n else SEC)
            if m == 'its sister charity':
                need(money(n).endswith('million'), 'the charity')
        y += h+5
    y += 4
    d.line((L, y, RR, y), fill=RULE, width=4)
    y += 62
    x = L
    for kind, s in (('yes', 'this donor had paid the group before the act'), ('its sister charity', 'only its sister charity had been paid'), ('none shown', 'the returns show no payment by this donor')):
        disc(x+22, y-16, kind)
        x += 60+t(x+60, y, s, 47, 550, SEC)+70
    y += 34
    d.line((L, y, RR, y), fill=INK, width=4)

    # 2 the awards
    y += 82
    last = int(A[-1]['all AI awards up to here'])
    t(L, y, '2  In 2017 the donor saw no “tangible impact” yet. By now it has awarded '+money(last)+' for AI.', 66, 780, width=RR-L)
    t(L, y+62, 'All its awards for AI, added up day by day', 48, 500, SEC)
    x0, x1, top, base = L, 3230, y+36, y+CH
    a, z = date(2015, 7, 1).toordinal(), date(2026, 12, 31).toordinal()

    def px(s):
        return x0+(x1-x0)*(date.fromisoformat(s).toordinal()-a)/(z-a)

    def py(v):
        return base-(base-top)*v/last

    pts, v = [(x0, base)], 0
    for r in A:
        x = px(r['day of the award'])
        pts.append((x, py(v)))
        v = int(r['all AI awards up to here'])
        pts.append((x, py(v)))
    pts.append((x1, py(v)))
    d.polygon(pts+[(x1, base)], fill=FILL)
    d.line(pts, fill=RUST, width=9, joint='curve')
    d.line((x0, base, x1, base), fill=INK, width=4)
    for yr in range(2016, 2027):
        x = px(f'{yr}-01-01')
        d.line((x, base, x, base+16), fill=INK, width=4)
        t((x+px(f'{yr}-12-31'))/2, base+56, str(yr), 46, 500, SEC, a='m')
    q = {r['day']: r for r in Q}
    dot = {k: (px(k), py(int(r['AI awards by that day']))) for k, r in q.items()}

    def said(k, lines):
        full = ' '.join(lines).strip('“”')
        need(full in q[k]['the whole sentence'], 'the words of '+k)

    def mark(k):
        x, w = dot[k]
        d.ellipse((x-22, w-22, x+22, w+22), fill=INK, outline=PAPER, width=5)

    # the talk, 2026: its line ends at the words and stays above the block of 2024
    k = '2026-08-17'
    x, w = dot[k]
    lines = ('“I think approximately all of them the AI safety communities had a major impact in, in one form or another.”',)
    said(k, lines)
    r0 = 2775
    t(r0, w+18, 'August 2026, '+money(int(q[k]['AI awards by that day']))+': Luke Muehlhauser', 52, 740, a='r')
    d.line((r0+24, w, x, w), fill=INK, width=4)
    quote(r0, w+88, lines, ('approximately all', 'major impact'), 56, 'r')
    mark(k)
    # 2024: the words stand left of their line
    k = '2024-03-27'
    x, w = dot[k]
    yy = dot['2026-08-17'][1]+180
    t(x-30, yy, 'March 2024, '+money(int(q[k]['AI awards by that day']))+': the donor', 52, 740, a='r')
    lines = ('“policymakers', 'would have been slower to act”')
    said(k, lines)
    quote(x-30, yy+66, ('Without its efforts, '+lines[0], lines[1]), ('slower to act',), 56, 'r')
    d.line((x, yy-40, x, w), fill=INK, width=4)
    mark(k)
    # 2017
    k = '2017-03-14'
    x, w = dot[k]
    yy = dot['2026-08-17'][1]+290
    t(x+30, yy, 'March 2017, '+money(int(q[k]['AI awards by that day']))+': the donor', 52, 740, width=1000)
    lines = ('“we don’t think we can point to', 'tangible impact of our work yet”')
    said(k, lines)
    quote(x+30, yy+68, lines, ('tangible impact',), 56)
    d.line((x, yy-40, x, w), fill=INK, width=4)
    mark(k)
    t(x1+24, top+50, money(last).split()[0], 78, 800, RUST)
    t(x1+24, top+112, 'billion', 62, 760, RUST)
    t(x1+24, top+166, 'by Nov. 12,', 46, 500, SEC)
    t(x1+24, top+218, '2026', 46, 500, SEC)
    y = base+88
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, wt, col in (('Muehlhauser meant all AI safety communities, not only groups that this donor pays.', 600, INK),
                       ('On the ban on state laws, Muehlhauser said, “the child safety coalition was more important than the AI safety coalition”.', 600, INK),
                       ('Claims, not proof. We looked mostly at AI safety groups. The CHIPS Act, the Action Plan and the order of June 2026 came onto the list because of the claims.', 480, SEC),
                       ('Not all of RAND’s money was for AI. The $3.8 million is the same money three times. CSET speaks of controls on chip machines, it doesn’t claim the rule of Oct. 7, 2022.', 480, SEC),
                       ('Muehlhauser sat on Anthropic’s board until May 2024 and wrote: “I’ve never held any Anthropic equity”. The podcast’s host said that this donor funds it.', 480, SEC),
                       ('Paid: tax returns of Good Ventures, the donor’s foundation. Awarded: the donor’s own list, Dec. 23, 2026. An award isn’t a payment. S. 6088: as of Dec. 29, 2026.', 480, SEC)):
        y += 60
        t(L, y, s, 48, wt, col, width=RR-L)
    return im.crop((0, 0, W, int(y+48)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size, round(p.height/p.width, 3))
