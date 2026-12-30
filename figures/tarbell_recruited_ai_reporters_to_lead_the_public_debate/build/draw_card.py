"""Draws CARD.png and three previews: what the Tarbell Fellowship told the people it was looking for, from 2022 to August 2026."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, RUST, MARK = '#faf9f5', '#141413', '#4a4843', '#b23a14', '#ffe27a'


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

    def para(x, y, s, size, width, w=450, c=INK, lh=1.28, serif=True, marks=(), dry=False):
        words, f, line, lines, on = s.split(), font(size, w, serif), [], [], set()
        for mark in marks:
            m = mark.split()
            hits = [i for i in range(len(words)) if words[i:i+len(m)] == m]
            need(len(hits) == 1, 'mark: '+mark)
            on |= set(range(hits[0], hits[0]+len(m)))
        for i, z in enumerate(words):
            if line and d.textlength(' '.join(words[line[0]:i+1]), font=f) > width:
                lines.append(line)
                line = []
            line.append(i)
        for line in lines+[line]:
            hot = [i for i in line if i in on]
            if dry:
                y += size*lh
                continue
            if hot:
                x1 = x+d.textlength(' '.join(words[line[0]:hot[0]])+(' ' if hot[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:hot[-1]+1]), font=f)
                d.rectangle((x1-8, y-size*.82, x2+8, y+size*.25), fill=MARK)
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    q = {r['key']: r['its words'] for r in table('the_sentences')}
    copies = table('the_copies')
    fell = [r for r in copies if r['page'] == 'fellowship page']
    n = 'sentences of the section, of 4'
    need([int(r[n]) for r in fell] == [4, 0, 0, 0, 0], 'the copies')
    need(all(r['the words lead the public debate'] == ('yes' if r['day'] == '2026-08-12' else 'no') for r in copies), 'the words')
    menus = {k: [r['entry'] for r in table('the_menus') if r['day'] == k] for k in ('2026-08-12', '2026-12-30')}
    need('Why?' in menus['2026-08-12'] and 'Why?' not in menus['2026-12-30'], 'the menu')
    inner = RR-L-120

    def menu(y, day):
        """the whole menu of the page, in its order"""
        size, gap = 66, 0
        while gap < 40:
            size -= 1
            wide = sum(d.textlength(e, font=font(size, 620)) for e in menus[day])
            gap = min(76, (inner-wide)/(len(menus[day])-1))
        need(size >= 52, 'the menu is too wide')
        x = L+60
        for e in menus[day]:
            wd = d.textlength(e, font=font(size, 620))
            if e == 'Why?':
                d.rectangle((x-14, y-62, x+wd+14, y+22), fill=MARK)
            t(x, y, e, size, 620, INK if e == 'Why?' else SEC)
            x += wd+gap

    def rule(y):
        d.line((L, y, RR, y), fill=INK, width=4)

    def head(y, s, c=INK):
        t(L, y, s, 96, 780, c, width=RR-L)

    def passage(top, s, size, marks, first=0, w=520):
        """a white box with the words of a document; first: room above for the menu"""
        base = top+first+size+22
        end = round(para(L+60, base, s, size, inner, w, INK, 1.22, marks=marks, dry=True)-size*1.22+58)
        d.rectangle((L, top, RR, end), fill='#ffffff', outline='#8d877a', width=4)
        para(L+60, base, s, size, inner, w, INK, 1.22, marks=marks)
        return end

    t(L, 226, 'Tarbell recruited AI reporters', 214, 600, serif=True, width=RR-L)
    t(L, 440, 'to “lead the public debate.”', 214, 600, RUST, serif=True, width=RR-L)
    for name in ('Bloomberg', 'the Guardian', 'NBC News', 'Time Magazine'):
        need(name in q['newsrooms'], name)
    y = para(L, 580, 'The Tarbell Center trains people to cover AI and places them in newsrooms, in 2025 at Bloomberg, the Guardian, NBC News, TIME and others. What it told the people it was looking for:', 74, RR-L, 520, SEC, 1.25, serif=False)
    rule(y-34)

    head(y+88, '1  November 2022: “encourage the adoption of good policies”')
    y = passage(y+134, '“'+q['good_policies']+'”', 88, ('encourage the adoption of good policies,',))
    head(y+130, '2  Call of January 2025: “concerned about the potential risks”')
    y = passage(y+176, '“'+q['call_2025_who']+' ... '+q['call_2025']+'”', 88, ('concerned about the potential risks', 'drive engagement with specific policy proposals'))
    head(y+130, '3  Call of November 2025, for the reporters in newsrooms now')
    need('Sep. 2026 through May 2027' in q['call_2026_when'], 'now')
    y = passage(y+176, '“'+q['call_2026']+'”', 104, ('lead the public debate on AI',), w=540)
    head(y+130, '4  Its own page, August 12, 2026. Gone by October 19.')
    y = passage(y+176, '“'+q['why_4']+'”', 104, ('to lead the public debate on AI',), w=540)
    y = para(L, y+110, 'The next call, of September 2026, gives this goal: “to give newsrooms the capacity they need to cover the most consequential technology of our time.”', 74, RR-L, 560, INK, 1.25, serif=False)
    need('to give newsrooms the capacity they need to cover the most consequential technology of our time.' in q['goal_2026'], 'the goal')

    rule(y-24)
    y -= 8
    for s, col, z in (('Tarbell says that newsrooms have “complete control over everything they publish”, and that it picks people “based on merit and understanding, not ideological alignment.” The page was also updated for new applicants. No document I have says why the section was taken out.', INK, 68),
                      ('1, 2 and 3: posts on the Effective Altruism Forum, a website of the effective altruism movement; 1 is by the group that ran the program then. 4: the last sentence of a section titled “Why?” on tarbellcenter.org. The call of September 2026: Talking Biz News. The yellow is mine.', SEC, 60)):
        y = para(L, y+z*1.1, s, z, RR-L, 520 if col == INK else 470, col, lh=1.24, serif=False)-z*1.24+22
    need('based on merit and understanding, not ideological alignment.' in q['merit'] and 'complete control over everything they publish' in q['control'], 'Tarbell in its words')
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
