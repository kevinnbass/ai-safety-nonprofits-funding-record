"""Draws CARD.png and two previews: the paragraph of the job ad, how one group became two, the same opening for both sides, the three demands with what only one of the two wants, and who paid."""
import csv
import re
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#f6dc86'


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


def same_words(a, b):
    """The words of a and b that stand in both: every run of two or more words, and single words of nine letters or more."""
    A, B = a.split(), b.split()
    p, q = [[re.sub(r'\W', '', w).lower() for w in x] for x in (A, B)]

    def marks(k, o):
        pairs = set(zip(o, o[1:]))
        return [len(w) > 8 and w in o or n > 0 and (k[n-1], w) in pairs or n+1 < len(k) and (w, k[n+1]) in pairs for n, w in enumerate(k)]
    return list(zip(A, marks(p, q))), list(zip(B, marks(q, p)))


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def flow(x, y, width, words, size, lead, w=480, serif=True, c=INK, dry=False):
        """Sets (word, marked) pairs in lines; gives back the last baseline."""
        f = font(size, w, serif)
        sp = d.textlength(' ', font=f)
        lines, line, z = [], [], 0
        for s, m in words:
            n = d.textlength(s, font=f)
            if line and z+n > width:
                lines.append(line)
                line, z = [], 0
            line.append((s, m, z, n))
            z += n+sp
        lines.append(line)
        for i, line in enumerate(lines):
            b = y+i*lead
            if not dry:
                for k, (s, m, z, n) in enumerate(line):
                    if m:
                        e = n+(sp if k+1 < len(line) and line[k+1][1] else 0)
                        d.rectangle((x+z-6, b-round(size*.80), x+z+e+6, b+round(size*.27)), fill=MARK)
                for s, m, z, n in line:
                    d.text((x+z, b), s, fill=c, font=f, anchor='ls')
        return y+(len(lines)-1)*lead

    def plain(s):
        return [(w, False) for w in s.split()]

    ads, op, dem, ev, pay, more = [table(n) for n in ('the_four_ads', 'the_same_opening', 'three_demands', 'from_one_group_to_two', 'who_paid', 'only_humans_first')]
    need(len(ads) == 4 and len(dem) == 4, 'four ads, three demands, one with two passages beside it')
    t(L, 196, 'One founding team.', 206, 600, serif=True)
    t(L, 384, 'One group for conservatives. One for the left.', 206, 600, RUST, serif=True, width=RR-L)
    t(L, 492, 'Both groups fight the big AI companies. The four job ads for the left, read beside the conservative group’s own site.', 62, 450, SEC, width=RR-L)
    d.line((L, 534, RR, 534), fill=INK, width=4)

    # 1 the ad
    y = 624
    t(L, y, '1  The left group’s job ad says it itself', 64, 780)
    p = ads[0]['why the group exists']
    k = p.index('Humans First is now the conservative arm.')
    words = plain('“'+p[:k])+[(w, True) for w in (p[k:]+'”').split()]
    top = y+40
    end = flow(L+60, top+98, RR-L-120, words, 88, 112, 520, dry=True)
    d.rectangle((L, top, RR, end+50), fill='#ffffff', outline='#bdb6a6', width=4)
    flow(L+60, top+98, RR-L-120, words, 88, 112, 520)
    y = end+118
    t(L, y, 'Job ad of a “new org fighting Big A.I.”, May 1, 2026. The same paragraph stands in all four ads, for Michigan, New York and Virginia.', 54, 500, SEC, width=RR-L)

    # 2 one line that splits
    y += 44
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 80
    t(L, y, '2  How one group became two', 64, 780)
    x0, xs, xf = L+12, 1440, 1590
    up = y+78
    mid, lo = up+150, up+300
    d.line((x0, mid, xs, mid), fill=INK, width=14)
    d.line((xs, mid, xf, up, RR, up), fill=INK, width=14, joint='curve')
    d.line((xs, mid, xf, lo, RR, lo), fill=INK, width=14, joint='curve')

    def dot(x, yy):
        d.ellipse((x-24, yy-24, x+24, yy+24), fill=RUST, outline=PAPER, width=6)

    E = {(r['day'], r['side'], r['what']): r['the words'] for r in ev}

    def said(day, side, words):
        need(any(words in v for (a, b, _), v in E.items() if (a, b) == (day, side)), 'words of '+day+': '+words)
        return words
    xt = xf+40
    t(L, mid-62, 'Humans First, for both sides', 58, 760)
    dot(L+30, mid)
    t(L, mid+88, 'Dec. 30, 2025', 54, 720)
    t(L, mid+154, 'earliest ad we found:', 50, 500, SEC)
    t(L, mid+218, '“'+said('2025-12-30', 'one group', 'Coalition Lead (Left)')+'”', 54, 540, serif=True)
    dot(760, mid)
    t(730, mid+88, 'Feb. 19, 2026', 54, 720)
    t(730, mid+154, 'its site:', 50, 500, SEC)
    t(730, mid+218, '“'+said('2026-02-19', 'one group', 'nonpartisan social movement')+'”', 54, 540, serif=True)
    dot(xs, mid)
    t(xs-34, mid-62, 'April 17, 2026', 54, 720, a='r')
    # upper branch
    t(xt, up-28, 'Humans First, conservatives only, chair Amy Kremer', 62, 760, width=RR-xt)
    said('2026-04-17', 'conservatives', 'I wish my friends on the left the best of luck in their efforts, but we conservatives know')
    said('2026-04-17', 'conservatives', 'Humans First will focus solely on organizing conservatives.')
    t(xt, up+74, 'Kremer: “I wish my friends on the left the best of luck in their efforts,', 56, 540, serif=True, width=RR-xt)
    t(xt, up+138, 'but … Humans First will focus solely on organizing conservatives.”', 56, 540, serif=True, width=RR-xt)
    t(xt, up+202, 'Its site in December: “The conservative wing … then took over”', 56, 540, serif=True, width=RR-xt)
    said('2026-12-29', 'conservatives', 'The conservative wing of the organization then took over')
    # lower branch
    dot(xf+70, lo)
    t(xt, lo+84, 'May 1: the new group for the left, no name in its ads', 62, 760, width=RR-xt)
    need({a['where applications go'] for a in ads} == {'a mailbox at humansfirst.com'}, 'the mailbox')
    t(xt, lo+154, 'Its four ads use a mailbox at humansfirst.com. That may be a leftover.', 58, 540, serif=True, width=RR-xt)

    # 3 the same opening
    y = lo+200
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 88
    a, b = same_words(op[0]['the words'], op[1]['the words'])
    t(L, y, '3  Two weeks apart: one opening, worded for each side', 64, 780)
    d.rectangle((RR-640, y-44, RR-590, y+8), fill=MARK)
    t(RR-570, y, 'the same words in both', 54, 540, SEC, width=570)
    cw, x2, cr = 1500, 1640, 1860
    y += 78
    t(L, y, 'For conservatives: Amy Kremer, April 17', 54, 740)
    t(x2, y, 'For the left: the job ads, May 1', 54, 740)
    y += 78
    q = [('“'+a[0][0], a[0][1])]+a[1:-1]+[(a[-1][0]+'”', a[-1][1])]
    r = [('“'+b[0][0], b[0][1])]+b[1:-1]+[(b[-1][0]+'”', b[-1][1])]
    e1 = flow(L, y, cw, q, 58, 74)
    e2 = flow(x2, y, cr, r, 58, 74)
    y = max(e1, e2)+56
    d.line((L, y, RR, y), fill=INK, width=4)

    # 4 the demands
    y += 80
    t(L, y, '4  Three core demands for the left. Something close to each for conservatives', 64, 780, width=RR-L)
    y += 24
    kl, kr = [c for c in dem[0] if c.startswith(('the new', 'Humans First'))]
    c1, c2 = 490, 2140
    y += 52
    t(c1, y, 'The left group’s job ads, May 1', 52, 700, SEC)
    t(c2, y, 'Humans First’s own site, Dec. 29, 2026', 52, 700, SEC)
    y += 28
    for name in dict.fromkeys(r['subject'] for r in dem):
        rows = [r for r in dem if r['subject'] == name]
        d.line((L, y, RR, y), fill=RULE, width=4)
        t(L, y+66, name.replace('Superintelligent', 'Super-smart'), 54, 740, width=c1-L-30)
        e = flow(c1, y+66, c2-c1-40, plain('“'+rows[0][kl]+'”'), 56, 64, 500)
        z = y+66
        for r in rows:
            f = flow(c2, z, RR-c2, plain('“'+r[kr]+'”'), 56, 64, 500)
            z = f+70
        y = max(e, f)+30
    d.line((L, y, RR, y), fill=RULE, width=4)
    M = {r['subject']: r[kr] for r in more}
    t(L, y+66, 'Only Humans', 54, 740, RUST)
    t(L, y+128, 'First', 54, 740, RUST)
    t(c1, y+66, '“'+M['The AI race']+'”', 57, 540, serif=True, width=RR-c1)
    t(c1, y+130, '“'+M['Voting']+'” for voting, and “'+M['Jobs']+'”. The ads for the left have none of it.', 57, 540, serif=True, width=RR-c1)
    y += 130+34
    d.line((L, y, RR, y), fill=INK, width=4)

    # 5 the money
    y += 80
    t(L, y, '5  Who paid? Half an answer', 64, 780)
    P = {(r['group'], r['question']): r['the words'] for r in pay}
    need('declined to state how much' in P['Humans First', 'How much'] and 'incubated by the Center' in P['Humans First', 'What else the lender did'] and 'plans to accelerate' in P['Humans First', 'Paid back by August 13, 2026?'], 'the loan')
    y += 78
    for x, h, ls in ((L, 'Humans First: a loan from the Center for AI Safety', ('The center also incubated the group. In August Kremer planned', 'to repay it, but “declined to state how much the loan is for.”')),
                     (x2, 'The new group: “real funding, serious backers”', ('So says the ad for its director, at $250,000 to $300,000 a year.', 'None of the five ads that we read says who the backers are.'))):
        t(x, y, h, 56, 740, width=cw)
        for i, s in enumerate(ls):
            t(x, y+72+i*66, s, 57, 500, serif=True, width=cw)
    y += 72+66+46
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 76
    t(L, y, 'The split wasn’t secret: Humans First announced it, and it names the lender on its own site.', 62, 640, width=RR-L)
    y += 68
    t(L, y, 'Sources: the five job ads, Humans First’s site and release, Jobs That Are Left, NBC News, Transformer. All on the page.', 50, 480, SEC, width=RR-L)
    return im.crop((0, 0, W, int(y+52)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size, round(p.height/p.width, 3))
