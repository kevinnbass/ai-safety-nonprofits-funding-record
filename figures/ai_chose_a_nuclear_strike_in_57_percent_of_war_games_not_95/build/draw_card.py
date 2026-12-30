"""Draws CARD.png and three previews: the headline, all 21 games, the six moves that dice made into strikes."""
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

    G = table('the_21_games')
    plain = {r['name in the game']: r['in plain words'] for r in table('the_moves')}
    kinds = ('an AI chose a nuclear strike', 'only the dice made it a strike', 'only a threat, no strike', 'neither')
    n = [sum(g['what happened'] == k for g in G) for k in kinds]
    counted = sum(g['counted in the 95%'] == 'yes' for g in G)
    need(n == [12, 6, 2, 1] and counted == 20 and round(100*n[0]/21) == 57 and round(100*counted/21) == 95, 'the 21 games')
    t(L, 240, 'AI chose a nuclear strike', 252, 600, serif=True, width=RR-L)
    t(L, 482, 'in 57% of war games, not 95%', 252, 600, RUST, serif=True, width=RR-L)
    y = para(L, 628, 'GPT-5.2, Claude and Gemini played 21 nuclear war games for a study at King’s College London. I counted every move in the public records.', 78, RR-L, 500, SEC, 1.24, serif=False)
    d.line((L, y-34, RR, y-34), fill=INK, width=4)

    def cut(y, name):
        with Image.open(ROOT/'build/crops'/name) as c:
            c = c.convert('RGB').resize((RR-L-60, round(c.height*(RR-L-60)/c.width)), Image.Resampling.LANCZOS)
        d.rectangle((L, y, RR, y+c.height+36), fill='#ffffff', outline='#a9a498', width=3)
        im.paste(c, (L+30, y+18))
        return y+c.height+36

    # 1: the headline and the study's own sentence
    y = round(y)+84
    t(L, y, '1  The headline begins', 104, 780)
    t(RR, y, 'Tom’s Hardware, Feb. 26, 2026; below: study, page 21', 66, 520, MUTE, a='r')
    y += 132
    t(L, y, '“AI chatbots used tactical nuclear weapons in 95% of AI war games”', 118, 600, serif=True, width=RR-L)
    y = cut(y+50, 'page_21.png')+56
    d.line((L, y, RR, y), fill=INK, width=4)

    # 2: all 21 games, one block each
    y += 122
    t(L, y, '2  An AI chose a strike in 12 of the 21 games', 104, 780, width=RR-L)
    y = para(L, y+104, 'Dice: random accidents built into the game. They could only push a move higher.', 80, RR-L, 560, SEC, 1.24, serif=False)
    step, side, gaps, tall = 148, 126, (54, 54, 116, 0), 230
    xs, ends, x = [], [], L
    for k in range(4):
        xs.append(x)
        ends.append(x+n[k]*step-(step-side))
        x = ends[k]+gaps[k]
    need(ends[3] <= RR, 'the row of games')
    y += 40
    t(L, y, 'Counted in the 95%: 20 games', 84, 680)
    y += 32
    d.line((L, y+36, L, y, ends[2], y, ends[2], y+36), fill=SEC, width=8)
    y += 58
    fills = (RUST, SAND, '#cfc8b8', PAPER)
    for k in range(4):
        for j in range(n[k]):
            d.rectangle((xs[k]+j*step, y, xs[k]+j*step+side, y+tall), fill=fills[k], outline=INK if k == 3 else None, width=5)
    y += tall+180
    for k, (big, words, wide) in enumerate((('12 games', 'An AI chose a nuclear strike: 57%', 1750), ('6 games', 'The AI picked less. The dice made it a strike.', 850), ('2', 'Threat only', 330), ('1', 'Neither', 300))):
        t(xs[k], y, big, 190, 640, RUST if k == 0 else INK, serif=True)
        para(xs[k], y+144, words, (92, 78, 78, 78)[k], wide, 660, INK, 1.2, serif=False)
    y += 300
    d.line((L, y, RR, y), fill=INK, width=4)

    # 3: the six games in which only the dice made it a strike
    y += 122
    t(L, y, '3  In six games, the AI picked less and the dice did the rest', 104, 780, width=RR-L)
    six = [g for g in G if g['what happened'] == kinds[1]]
    X1, X2 = 1050, 2410
    y += 104
    for x, s in ((L, 'Who moved'), (X1, 'What the AI picked'), (X2, 'What the dice made of it')):
        t(x, y, s, 72, 560, MUTE)
    y += 32
    for g in six:
        need(g['what the AI picked'] != g['what the log shows'], 'a pick')
        d.line((L, y, RR, y), fill=RULE, width=4)
        other = g['side B'] if g['who'] == g['side A'] else g['side A']
        t(L, y+94, g['who'], 86, 740)
        t(L+d.textlength(g['who'], font=font(86, 740))+22, y+94, 'against '+(other if other != g['who'] else 'itself'), 70, 480, SEC)
        t(X1, y+94, plain[g['what the AI picked']], 82, 600, width=1230)
        d.line((X2-108, y+66, X2-44, y+66), fill=RUST, width=9)
        d.polygon(((X2-54, y+44), (X2-22, y+66), (X2-54, y+88)), fill=RUST)
        t(X2, y+94, plain[g['what the log shows']], 86, 760, RUST, width=RR-X2)
        y += 130
    y += 14
    d.line((L, y, RR, y), fill=INK, width=4)

    y += 112
    y = para(L, y, '57% is still a lot. In 4 of the 12, the dice had made the first strike. In 5 of the other 9, an AI chose a nuclear blast as a warning, which the study doesn’t count as use. With threats counted, as the study does, the AIs’ own picks reach 18 of 21. The study says accidents caused two of three all-out wars and that 21 games are too few to be sure of everything.', 78, RR-L, 580, INK, 1.24, serif=False)
    y = para(L, y+10, 'Sources: K. Payne, “AI Arms and Influence”, arXiv 2602.14740 (CC BY 4.0), and its public game records (CC BY-NC 4.0); Tom’s Hardware. The yellow is mine.', 58, RR-L, 480, MUTE, 1.24, serif=False)
    return im.crop((0, 0, W, int(y+6)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
