"""Draws CARD.png and three previews: the grant and the meeting as marked cut-outs, the sum, the 77%, and what the partner says."""
import csv
import re
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, MARK = '#faf9f5', '#141413', '#4a4843', '#6f6b62', '#e1dcd0', '#b23a14', '#f6df8e'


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

    def t(x, y, s, size=54, w=550, c=INK, serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor='ls')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=480, c=INK, lh=1.2, serif=True, mark=''):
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

    def said(what, part=''):
        """the exact words out of the table, or a part of them, in quotation marks; capital letters inside a word don't count"""
        s = part or Q[what]
        need(s.casefold() in Q[what].casefold(), 'not in the table: '+s)
        return '“'+s.replace("'", '’')+'”'

    def crop(name, x, y, right):
        with Image.open(ROOT/'build/crops'/name) as z:
            z = z.convert('RGB')
            k = (right-x-60)/z.width
            z = z.resize((round(z.width*k), round(z.height*k)), Image.Resampling.LANCZOS)
        h = z.height+56
        d.rectangle((x, y, right, y+h), fill='#bdb6a6')
        d.rectangle((x+3, y+3, right-3, y+h-3), fill=z.getpixel((2, 2)))
        im.paste(z, (x+30, y+28))
        return y+h

    G = table('gifts_to_pathos_labs')
    total = {k: sum(int(r['dollars']) for r in G if k in r['giver']) for k in ('Soros', 'Omidyar')}
    dollars = re.search(r'\$([\d,]+)\.00', Q['the sum'])[1]
    share = re.search(r'\d+%', Q['the 77%'])[0]
    need('will write their shows differently' in Q['the 77%'], 'the 77%')
    t(L, 200, f'An AI safety group put up ${dollars}', 206, 600, serif=True, width=RR-L)
    t(L, 412, 'to “engage storytellers”', 206, 600, RUST, serif=True, width=RR-L)
    t(L, 526, 'The group is the Future of Life Institute. It wants superintelligent AI prohibited.', 62, 450, SEC, width=RR-L)
    d.line((L, 572, RR, 572), fill=INK, width=4)
    t(L, 668, '1  What the money is for, cut out of the institute’s grant page', 66, 780, width=RR-L)
    x2, right = 2590, 2510
    low = crop('grant.png', L, 716, right)
    t(x2, 880, '$'+dollars, 190, 700, serif=True, width=RR-x2)
    t(x2, 966, '“Amount recommended”, May 12, 2026', 52, 550, SEC, width=RR-x2)
    d.line((x2, 1034, RR, 1034), fill=RULE, width=4)
    t(x2, 1212, share, 190, 700, serif=True, width=RR-x2)
    para(x2, 1294, 'of showrunners and writers say after PopShift’s meetings that they “will write their shows differently”', 52, RR-x2, 550, SEC, 1.22, False)
    y = max(low, 1410)+46
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+96, '2  PopShift sets up private meetings for Hollywood’s TV writers. This one was announced with the institute.', 66, 780, width=RR-L)
    y = crop('meeting.png', L, y+144, RR)+46
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+96, '3  What PopShift and its parent group, Pathos Labs, say on their websites', 66, 780, width=RR-L)
    y += 132
    x3, w1 = 1840, 1660
    ROWS = ((('What moves people', 'Pathos Labs', said('what moves people', 'We now live in a post-truth world, where how we feel likely determines what we believe'), 'post-truth world,'),
             ('Who can watch a meeting', 'PopShift', said('no recordings', 'We do not record our convenings')+' and “making these sessions private”', '“We do not record')),
            (('Step one of the recipe', 'Pathos Labs', said('step one', 'Co-create new strategic narratives'), 'new strategic narratives”'),
             ('Step two of the recipe', 'Pathos Labs', '“catapult these new narratives into mainstream culture so that they reach millions of people”', 'reach millions of people”')),
            (('What sparks creativity', 'PopShift', said('relationships', "it's relationships, not information, that catalyze creativity"), 'relationships, not information,'),
             ('Who gave Pathos Labs money', 'tax returns', f"George Soros’s foundation: ${total['Soros']:,} in 2023|Omidyar Network: ${total['Omidyar']:,} in 2024 and 2025", '')))
    two = (Q['step two']+' '+Q['step two, end']).casefold()
    need('catapult these new narratives into mainstream culture so that they reach millions of people' in two and 'making these sessions private' in Q['no recordings'], 'step two')
    for row in ROWS:
        low = y
        for x, (head, who, s, m) in zip((L, x3), row):
            z = t(x, y+76, head, 72, 800, RUST)
            t(x+z+26, y+76, who, 46, 500, MUTE)
            yy = y+160
            for part in s.split('|'):
                yy = para(x, yy, part, 66, w1, mark=m)
            low = max(low, yy)
        y = low-22
        if row is not ROWS[-1]:
            d.line((L, y, RR, y), fill=RULE, width=3)
        y += 12
    y += 18
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, col in ((f'PopShift says that its meetings are about relationships. The {share} is its own figure, for all its meetings and not for the one on AI.', SEC),
                   ('“Recommended” is not the same as paid. Soros’s foundation and Omidyar Network gave in general or for PopShift, not for AI.', SEC),
                   ('Sources: Future of Life Institute, PopShift and Pathos Labs, their websites, read on Dec. 30, 2026; tax returns, 2023 to 2025. The marks are ours.', MUTE)):
        y += 72
        t(L, y, s, 52, 450, col, width=RR-L)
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
