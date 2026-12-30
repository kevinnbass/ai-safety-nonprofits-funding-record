"""Draws CARD.png and two previews: the invitation, the answer on the podcast, and the sign-up form."""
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

    SMALL = 70
    I, C, F, A = [table(n) for n in ('the_invitation', 'the_show_chapter', 'the_sign_up_form', 'what_speaks_against')]
    need((len(I), len(C), len(F)) == (13, 6, 4), 'rows')

    t(L, 216, 'AI-safety group’s CEO on worried people:', 212, 600, serif=True, width=RR-L)
    t(L, 484, '“get them into the system”', 330, 600, RUST, serif=True, width=RR-L)
    t(L, 634, 'Brendan Steinhauser is CEO of the Alliance for Secure AI. It invited actors and musicians to a call on their problem.', 66, 540, SEC, width=RR-L)

    lw, X2 = 1460, 1690
    y = 800
    t(L, y, 'Sept. 17, 2026: the call', 88, 780, GREEN)
    t(X2, y, 'Nov. 3, 2026: the podcast', 88, 780, RUST)
    t(L, y+74, 'The invitation, cut out of the event page', 56, 520, SEC, width=lw)
    t(X2, y+74, 'Steinhauser’s answer, whole, from the show’s transcript', 56, 520, SEC, width=RR-X2)

    # left: the page
    top = y+116
    with Image.open(ROOT/'build/crops/invitation.png') as c:
        need(c.width == lw, 'cut-out')
        im.paste(c.convert('RGB'), (L, top))
        yl = top+c.height

    # left below: the form
    must = [r for r in F if r['required'] == 'yes']
    need(len(must) == 1 and must[0]['the question'] == 'Zip Code', 'the required question')
    yl += 132
    t(L, yl, 'Zip code required, updates optional', 84, 780, GREEN, width=lw)
    t(L, yl+72, 'The four questions on the sign-up form', 56, 520, SEC, width=lw)
    yl += 112
    rh = 152
    for r in F:
        yes = r['required'] == 'yes'
        d.rectangle((L, yl, L+lw, yl+rh-14), fill=GREEN if yes else '#f1eee6')
        t(L+40, yl+92, r['the question'], 62, 760 if yes else 600, PAPER if yes else INK, width=lw-430)
        t(L+lw-40, yl+92, 'required' if yes else 'not required', 58, 760 if yes else 520, PAPER if yes else SEC, a='r')
        yl += rh
    yl = para(L, yl+54, f'From the page’s code as saved on {F[0]["saved on"]}, after the call. The page asks for a full name, too.', 52, lw, 520, SEC, lh=1.25, serif=False)-52*1.25

    # right: the whole answer
    s = C[3]['the words, as the show prints them']
    need(C[3]['who speaks'] == 'Brendan Steinhauser' and C[3]['minute'] == '01:10:57', 'the answer')
    k1, k2 = s.index('But what we are doing'), s.index('“Hey, I know')
    w = RR-X2
    yy = para(X2, top+58, s[:k1].strip(), SMALL, w, 480, lh=1.2, mark='get their contact information, stay in touch with them,')
    yy = para(X2, yy+70, s[k1:k2].strip(), 112, w, 600, RUST, lh=1.12, mark='get them into the system,')
    yy = para(X2, yy-20, s[k2:].strip(), SMALL, w, 480, lh=1.2, mark='steer them toward the, the bigger questions that I think we all care about.')-SMALL*1.2
    print('left', yl, 'right', yy) if '--write' in sys.argv else None

    y = max(yl, yy)+80
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 14
    need('human extinction caused by a novel biological weapon' in A[1]['its words'], 'op-ed')
    need(I[7]['its words'].startswith('Tim Friedlander, President') and 'Copyright Counsel' in I[10]['its words'], 'speakers')
    for s, col, n in (('Steinhauser says it in the open, and collecting contacts is what organizers do. The list of speakers for the call also had a voice actors’ association and a copyright lawyer.', INK, 62),
                      ('“Them” is everybody who cares about AI “in some way”, not only actors. I found no paper that says what became of the sign-ups. X risk, or existential risk: that AI ends mankind. An op-ed by Steinhauser, out by Sept. 1, says that Americans fear “even human extinction caused by a novel biological weapon”.', SEC, 54),
                      ('Sources: Luma event page; Doom Debates, Nov. 3, 2026; op-ed in a reprint by CNAV. All addresses are on the page.', MUTE, 46)):
        y = para(L, y+n*1.14, s, n, RR-L, 600 if col == INK else 480, col, lh=1.2, serif=False)-n*1.2+16
    return im.crop((0, 0, W, int(y+50)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
