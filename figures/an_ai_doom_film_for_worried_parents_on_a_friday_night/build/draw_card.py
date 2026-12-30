"""Draws CARD.png and three previews: two sentences cut out of the pitches for an AI film, the film's money, and what the donors were told."""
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


lru_cache(None)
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
        """the exact words out of the table, or a part of them, in quotation marks"""
        s = part or Q[what]
        need(s in Q[what], 'not in the table: '+s)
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

    budget, manifund, donors = re.search(r'around (\$[\d.]+ million).* including (\$[\d,]+) from (\d+) donors', Q['the money']).groups()
    films, year = re.match(r'(\d) AI risk films .* by the end of (\d{4})', Q['three films']).groups()
    t(L, 200, 'They planned an AI doom film', 206, 600, serif=True, width=RR-L)
    t(L, 412, 'for worried parents on Friday night', 206, 600, RUST, serif=True, width=RR-L)
    t(L, 526, f'“Making God” costs {budget}. This is what its makers told donors on Manifund, a website where people pay for projects.', 58, 450, SEC, width=RR-L)
    d.line((L, 572, RR, 572), fill=INK, width=4)
    t(L, 668, '1  Whom they want to reach, cut out of their pitch of November 19, 2026', 66, 780, width=RR-L)
    x2, right = 2590, 2510
    low = crop('living_rooms.png', L, 716, right)
    t(x2, 892, budget, 190, 700, serif=True, width=RR-x2)
    t(x2, 982, 'for the first film, by their own figure', 52, 550, SEC, width=RR-x2)
    d.line((x2, 1070, RR, 1070), fill=RULE, width=4)
    t(x2, 1272, manifund, 190, 700, serif=True, width=RR-x2)
    t(x2, 1362, f'of it from {donors} donors on Manifund', 52, 550, SEC, width=RR-x2)
    d.line((x2, 1450, RR, 1450), fill=RULE, width=4)
    t(x2, 1652, f'{films} films', 190, 700, serif=True, width=RR-x2)
    t(x2, 1742, f'about AI risk by the end of {year}: their goal', 52, 550, SEC, width=RR-x2)
    y = max(low, 1770)+50
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+96, '2  What the film might do at most, cut out of their first pitch, 2025', 66, 780, width=RR-L)
    y = crop('protest.png', L, y+144, RR)+50
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+96, '3  What else the donors got to read', 66, 780, width=RR-L)
    y += 132
    x3, w1 = 1840, 1660
    ROWS = ((('How they’ll measure it', 'pitch of 2025', said('measure 1')+' and '+said('measure 2'), 'public opinion polling'),
             ('What they get if it works', 'pitch of 2025', said('the gain', 'an informed constituency capable of supporting responsible AI development policies'), 'informed constituency')),
            (('Their example', 'pitch of 2026', 'After the film Blackfish, SeaWorld’s '+said('the model', 'shares fell 33% in a single day as the backlash hit attendance'), 'fell 33% in a single day'),
             ('Why donors come first', 'pitch of 2026', 'Streaming services '+said('why donors', 'may be more likely to want to tone down the AI risk angle'), 'tone down the AI risk angle”')),
            (('What they believe', 'pitch of 2026', said('what they believe', 'AI might end the world as we know it within the next few years'), 'end the world as we know it'),
             ('What they promise', 'pitch of 2025', said('objective', 'The documentary will take an objective and truth-seeking approach.'), 'objective and truth-seeking')))
    for row in ROWS:
        low = y
        for x, (head, day, s, m) in zip((L, x3), row):
            z = t(x, y+76, head, 72, 800, RUST)
            t(x+z+26, y+76, day, 46, 500, MUTE)
            low = max(low, para(x, y+160, s, 66, w1, mark=m))
        y = low-22
        if row is not ROWS[-1]:
            d.line((L, y, RR, y), fill=RULE, width=3)
        y += 12
    y += 18
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, col in (('Every documentary wants an audience, and both pitches are public. The film isn’t out yet, so nobody can say what it will tell its viewers.', SEC),
                   ('“Doom film” is our word. They write that good AI “can change the world for the better” and ask if we should be “worried or optimistic”.', SEC),
                   ('Sources: the two pitches on Manifund, begun in March 2025 and on Nov. 19, 2026, read on Dec. 30, 2026. The bold type is theirs, the marks are ours.', MUTE)):
        y += 72
        t(L, y, s, 52, 450, col, width=RR-L)
    need('can change the world for the better' in Q['good AI'] and 'worried or optimistic' in Q['open question'], 'the foot')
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
