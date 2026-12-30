"""Draws CARD.png and two previews: 17 episodes, the words of the hosts, what they disclosed, and who funds the Tarbell Center."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GREEN, SAND, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2f6b4a', '#e9b79f', '#ffe27a'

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

    def para(x, y, s, size, width, w=450, c=INK, lh=1.28, serif=True, mark=''):
        """words in lines no wider than width; the words of mark stand on yellow"""
        words, f, line, lines = s.split(), font(size, w, serif), [], []
        a = b = -1
        if mark:
            m = mark.split()
            hits = [i for i in range(len(words)) if words[i:i+len(m)] == m]
            need(len(hits) == 1, 'mark: '+mark)
            a, b = hits[0], hits[0]+len(m)
        for i, z in enumerate(words):
            if line and d.textlength(' '.join(words[line[0]:i+1]), font=f) > width:
                lines.append(line)
                line = []
            line.append(i)
        for line in lines+[line]:
            on = [i for i in line if a <= i < b]
            if on:
                x1 = x+d.textlength(' '.join(words[line[0]:on[0]])+(' ' if on[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]), font=f)
                d.rectangle((x1-8, y-size*.86, x2+8, y+size*.28), fill=MARK)
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    EP, M, G, S = [table(n) for n in ('the_17_episodes', 'money_on_record', 'the_two_grants', 'the_sentences')]
    q = {r['key']: r['its words'] for r in S}
    THANK, MO, CG, SAYS = 'credits thank the Tarbell Center', 'times Moskovitz is named', 'times Coefficient Giving or Open Philanthropy is named', 'says who funds Tarbell'
    col = [[r[THANK] == 'yes' for r in EP], [int(r[MO])+int(r[CG]) > 0 for r in EP], [r[SAYS] != 'no' for r in EP]]
    n = [sum(c) for c in col]
    need((len(EP), n) == (17, [16, 2, 0]), 'the episodes')
    cg, rest = int(M[0]['dollars']), sum(int(r['dollars']) for r in M[1:])
    need((M[0]['who gave'], cg, rest) == ('Coefficient Giving', 22101930, 2565043), 'the money')
    show, team = [int(r['dollars']) for r in G]
    need((show, team) == (480000, 250000), 'the two grants')

    def quote(x, y, key, piece, size, width, mark, c=INK, lh=1.2, w=520):
        need(all(z in q[key] for z in piece.replace('”', '').replace('“', '').split(' … ')), 'words of '+key)
        return para(x, y, '“'+piece+'”', size, width, w, c, lh, mark=mark)

    t(L, 220, 'NPR’s AI podcast praised a billionaire', 212, 600, serif=True, width=RR-L)
    t(L, 424, 'who backs one of its funders', 212, 600, RUST, serif=True, width=RR-L)
    para(L, 546, f'On Oct. 5, 2026, the Tarbell Center announced ${show+team:,}: ${show:,} for the show and ${team:,} for a team at NPR. Tarbell’s largest donor on record is Coefficient Giving, mainly funded by Dustin Moskovitz and Cari Tuna.', 80, RR-L, 540, SEC, 1.22, serif=False)
    d.line((L, 784, RR, 784), fill=INK, width=4)

    # 1: every episode, one dot each
    y = 890
    z = t(L, y, '1  What the transcripts of 17 episodes say', 92, 780, width=RR-L)
    t(L, y+92, 'One dot is one episode', 66, 560, SEC)
    x0, step, rad = 1590, 114, 46
    xs = [x0+i*step for i in range(17)]
    top, rh = y+136, 220
    for i, r in enumerate(EP):
        if col[1][i]:
            d.rectangle((xs[i]-step//2+2, top-56, xs[i]+step//2-2, top+3*rh), fill='#fbe0cf')
            m, dd = r['day'].split(',')[0].split(' ')
            t(xs[i], top-74, f'{m[:3]}. {dd}', 66, 720, INK, a='m')
    for k, (v, lab, c) in enumerate(zip(n, ('thank Tarbell in the credits', 'name Moskovitz or Coefficient Giving', 'say who funds Tarbell'), (GREEN, INK, RUST))):
        yy = top+k*rh
        if k:
            d.line((L, yy, RR, yy), fill=RULE, width=4)
        t(L+140, yy+178, str(v), 240, 640, c, a='m', serif=True)
        if d.textlength(lab, font=font(80, 660)) > x0-L-390:
            a, b = ('name Moskovitz', 'or Coefficient Giving') if k == 1 else ('thank Tarbell', 'in the credits') if k == 0 else (lab, '')
            t(L+330, yy+98, a, 80, 660, c, width=x0-L-370)
            t(L+330, yy+190, b, 80, 660, c, width=x0-L-370)
        else:
            t(L+330, yy+140, lab, 80, 660, c)
        for x, on in zip(xs, col[k]):
            cy = yy+rh//2
            if on:
                d.ellipse((x-rad, cy-rad, x+rad, cy+rad), fill=c)
            else:
                d.ellipse((x-rad+6, cy-rad+6, x+rad-6, cy+rad-6), outline='#c9c2b2', width=6)
    y = top+3*rh+30
    d.line((L, y, RR, y), fill=INK, width=4)

    # 2: the words
    wl, X2 = 1690, 1910
    wd = RR-X2
    y0 = y+108
    y = y0
    t(L, y, '2  Praise, then a question', 92, 780, width=wl)
    t(L, y+112, 'Nov. 20, host Casey Newton on Moskovitz', 68, 700, SEC, width=wl)
    y = quote(L, y+224, 'praise', 'Dustin is a really smart and thoughtful guy … He is a very farsighted individual.', 104, wl, 'a very farsighted individual.”', lh=1.17)
    t(L, y+36, 'Dec. 16, Kevin Roose, leading into a question', 68, 700, SEC, width=wl)
    y = quote(L, y+148, 'question', 'You spent a long time at Coefficient Giving … They have come under a lot of scrutiny from people who are criticizing the ties between effective altruism and Anthropic and the various EA-linked donors out there.', 92, wl, 'criticizing the ties', lh=1.17)
    y = para(L, y-6, 'Effective altruism, EA for short, is a movement about how to give. Roose has linked Moskovitz to it.', 62, wl, 560, SEC, 1.2, serif=False)
    low1 = y-30

    # 3: they know how
    y = y0
    t(X2, y, '3  They know how to disclose', 92, 780, width=wd)
    y += 112
    for day, rows in (('Said on Nov. 20', ((1, 'Newton’s personal tie to Anthropic'),)), ('Said on Dec. 16', ((1, 'The guest is Newton’s friend'), (1, 'NPR got an OpenAI Foundation grant'))), ('In neither transcript', ((0, 'Who funds Tarbell'),))):
        t(X2, y, day, 68, 700, SEC, width=wd)
        y += 104
        for on, z in rows:
            c = GREEN if on else RUST
            if on:
                d.line((X2+6, y-28, X2+30, y-4, X2+76, y-60), fill=c, width=15, joint='curve')
            else:
                d.line((X2+10, y-62, X2+68, y-4), fill=c, width=17)
                d.line((X2+68, y-62, X2+10, y-4), fill=c, width=17)
            t(X2+110, y, z, 82 if on else 100, 560 if on else 800, INK if on else RUST, width=wd-110)
            y += 108
        y += 24
    y += 26
    d.line((X2, y-70, RR, y-70), fill=INK, width=4)
    t(X2, y+30, 'NPR’s newsroom named the donor on Sept. 26', 68, 700, SEC, width=wd)
    y = quote(X2, y+140, 'newsroom', 'supported by the Tarbell Center for AI Journalism, which is a grantee of Coefficient Giving.', 104, wd, 'which is a grantee of Coefficient Giving.”', lh=1.17)
    low2 = y-60
    d.line((1850, y0-60, 1850, max(low1, low2)), fill=RULE, width=4)

    # 4: the money, one bar
    y = max(low1, low2)+34
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 104
    t(L, y, f'4  Who funds Tarbell: ${(cg+rest)/1e6:.1f} million on public record', 92, 780, width=RR-L)
    y += 46
    k = (RR-L)/(cg+rest)
    xm = L+round(cg*k)
    d.rectangle((L, y, xm-5, y+200), fill=RUST)
    d.rectangle((xm+5, y, RR, y+200), fill=SAND)
    z = t(L+44, y+142, f'${cg/1e6:.1f} million', 130, 640, PAPER, serif=True)
    t(L+44+z+50, y+134, 'awarded by Coefficient Giving', 84, 640, PAPER, width=xm-L-z-140)
    t((xm+RR)//2+2, y+90, f'${rest/1e6:.1f} million', 56, 760, INK, a='m', width=RR-xm-24)
    t((xm+RR)//2+2, y+162, 'six others', 56, 600, INK, a='m')
    y += 236
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 10
    for s, c, z in (('Tarbell says its donors have “no editorial control”. No document we have traces a dollar from Moskovitz to the show. He had just criticized Anthropic when Newton praised him. The hosts own the show; NPR licenses it.', INK, 80),
                    ('We read the show’s transcripts, which are made by AI, and didn’t hear the audio. The Dec. 4 transcript ends without credits. Quotations are typeset, the yellow is ours. All addresses are on the page.', SEC, 64)):
        y = para(L, y+z*1.14, s, z, RR-L, 540 if c == INK else 480, c, lh=1.2, serif=False)-z*1.2+20
    need(y+50 <= 1.2*W, f'too high: {y+50}')
    return im.crop((0, 0, W, int(y+50)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
