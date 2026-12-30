"""Draws CARD.png and three previews: the story chapter by chapter beside what came, one reader's count, the unfinished chapter, the bet."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GREEN, SAND, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2f6b4a', '#c9c3b4', '#ffe27a'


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

    def para(x, y, s, size, width, w=450, c=INK, lh=1.28, serif=True, mark='', dry=False):
        """words in lines no wider than width; the words of mark stand on yellow, ~ keeps two words together"""
        words, f, line, lines = [z.replace('~', ' ') for z in s.split()], font(size, w, serif), [], []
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
        lines, y0 = lines+[line], y
        if dry:
            return len(lines)
        for line in lines:
            on = [i for i in line if a <= i < b]
            if on:
                x1 = x+d.textlength(' '.join(words[line[0]:on[0]])+(' ' if on[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]), font=f)
                d.rectangle((x1-8, y0-size*.8, x2+8, y0+size*.24), fill=MARK)
            y0 += size*lh
        for line in lines:
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    q = {r['key']: r['the words'] for r in table('the_passages')}
    S, N, B = table('the_story_and_the_years'), table('the_count'), table('the_bet')

    def said(key, words):
        """words that stand on the card in quotation marks must stand in the table"""
        need(words in q[key], 'not in the table: '+words)
        return words

    t(L, 214, 'The man behind “AI 2027” already', 214, 600, serif=True, width=RR-L)
    t(L, 414, 'wrote a story about 2026', 214, 600, RUST, serif=True, width=RR-L)
    y = para(L, 540, 'Daniel Kokotajlo wrote it in 2021. In 2026 he asked senators to slow the AI race. In a podcast he put the odds of AI taking over above 70% if the race goes on. “AI~2027”, of April 2025, is by him and four others: how AI could take over.', 76, RR-L, 520, SEC, 1.26, serif=False)

    # 1: the chapters beside the years
    XY, XW, XD, XC = L, 440, 2070, 2190
    d.line((L, y-30, RR, y-30), fill=INK, width=4)
    y += 58
    t(XY, y, '1', 80, 780)
    t(XW, y, 'What he wrote', 80, 780)
    t(XC, y, 'What came', 80, 780)
    y += 40
    color = {'came': GREEN, 'did not come': RUST, 'open': MUTE, 'told in the story': INK}
    marks = {'“Harris’ election”': '“Harris’ election”', 'The chapter he never finished: “AI takeover happens”': '“AI takeover happens”', '“People say it’s a miracle that the US isn’t in a civil war already.”': 'civil war'}
    last = ''
    for r in S:
        a, b = r['what he wrote'], r['what came']
        s1, s2, w1, w2 = 86, 70, XD-90-XW, RR-XC
        n1, n2 = para(0, 0, a, s1, w1, 560, dry=True), para(0, 0, b, s2, w2, 520, serif=False, dry=True)
        need(max(n1, n2) <= 2, 'a row of three lines: '+a)
        high = 204 if max(n1, n2) == 2 else 166
        d.line(((XY if r['year'] != last else XW), y, RR, y), fill=INK if r['how it came out'] == 'open' else RULE, width=4)
        mid = y+high/2
        c = color[r['how it came out']]
        if r['year'] != last:
            t(XY, y+118, r['year'], 124, 640, MUTE if r['how it came out'] == 'open' else INK, serif=True)
        para(XW, mid-(n1-1)*s1*.56+s1*.32, a, s1, w1, 580 if c != MUTE else 560, INK, 1.12, mark=marks.get(a, ''))
        if c == GREEN:
            d.line((XD-34, mid+2, XD-8, mid+30, XD+42, mid-34), fill=GREEN, width=20, joint='curve')
        elif c == RUST:
            d.line((XD-30, mid-30, XD+30, mid+30), fill=RUST, width=20)
            d.line((XD-30, mid+30, XD+30, mid-30), fill=RUST, width=20)
        else:
            t(XD, mid+36, '?' if c == MUTE else '–', 120, 640, MUTE, a='m', serif=True)
        para(XC, mid-(n2-1)*s2*.61+s2*.35, b, s2, w2, 640 if c == RUST else 520, RUST if c == RUST else INK, 1.22, serif=False)
        y, last = y+high, r['year']
    d.line((L, y, RR, y), fill=INK, width=4)

    # below: the count, the unfinished chapter, the bet
    y0, cw, gap = y+100, 1050, 125
    X1, X2, X3 = L, L+cw+gap, L+2*(cw+gap)
    t(X1, y0, '2  More than half of 35 were right', 66, 780, width=cw)
    a = para(X1, y0+84, 'One reader’s grades for the first three chapters, in February 2025', 56, cw, 500, SEC, 1.22, serif=False)
    box, step, a = 56, 65, a+30
    for r in N:
        n = int(r['predictions'])
        g = [int(r[k]) for k in ('completely right, page of Feb. 24, 2025', 'partly right or unclear, page', 'completely wrong, page')]
        need(sum(g) == n, 'the grades of '+r['chapter'])
        t(X1, a+44, r['chapter'], 66, 640, serif=True)
        for i in range(n):
            c = GREEN if i < g[0] else SAND if i < g[0]+g[1] else RUST
            x, yy = X1+190+(i % 8)*step, a-8+(i//8)*step
            d.rectangle((x, yy, x+box, yy+box), fill=c)
        t(X1+190+8*step+22, a+44, f'{g[0]} of {n} right', 60, 700, GREEN)
        a += step*((n+7)//8)+62
    x = X1
    for c, s in ((GREEN, 'right'), (SAND, 'partly or unclear'), (RUST, 'wrong')):
        d.rectangle((x, a-6, x+44, a+38), fill=c)
        x += 60+t(x+60, a+34, s, 52, 540, SEC)+40
    low = a+50

    t(X2, y0, '3  Why it stopped at 2026', 66, 780, width=cw)
    a = para(X2, y0+84, 'He told his readers in December 2022', 56, cw, 500, SEC, 1.22, serif=False)
    a = para(X2, a+48, '“'+said('stopped', "That's why the story stopped, I found writing about takeover difficult and confusing").replace("'", '’')+' ...”', 92, cw, 560, lh=1.12, mark='difficult and confusing')
    a = para(X2, a+20, 'His middle guess for such AI in 2021 was later than 2027:', 60, cw, 520, INK, 1.24, serif=False)
    a = para(X2, a+26, '“'+said('median', 'something like 2029')+'”', 92, cw, 560, lh=1.12)
    low = max(low, a)

    t(X3, y0, '4  Will “AI 2027” do as well?', 66, 780, width=cw)
    a = para(X3, y0+84, 'Jan Kulveit bet against it: will it be as accurate as the story of 2021, as of April 2028?', 56, cw, 500, SEC, 1.22, serif=False)
    pay = {r['who gets it']: int(r['dollars']) for r in B}
    need(pay == {'the authors of AI 2027': 800, 'Jan Kulveit': 100}, 'the bet')
    for who, line, c in (('the authors of AI 2027', 'If yes, its authors get', INK), ('Jan Kulveit', 'If no, Kulveit gets', RUST)):
        t(X3, a+30, line, 60, 560)
        x = X3+round((cw-300)*pay[who]/800)
        d.rectangle((X3, a+58, x, a+150), fill=c)
        t(x+28, a+134, f'${pay[who]}', 96, 640, c, serif=True)
        a += 218
    y = max(low, a)+4
    for x in (X2-gap/2, X3-gap/2):
        d.line((x, y0-56, x, y-44), fill=RULE, width=4)

    d.line((L, y, RR, y), fill=INK, width=4)
    y = para(L, y+80, 'Part 1 is my choice: eight lines from the long story of 2021, and the one on 2027 from his comment of December 2022; part 2 has every prediction that the reader graded. He called the story a best guess, not a set of sure predictions. “Weren’t that bad” is about the split internet, not about AI.', 65, RR-L, 540, SEC, 1.18, serif=False)
    y = para(L, y+4, 'Sources: “What 2026 looks like”, Aug. 6, 2021, and his comment there of Dec. 9, 2022; the grading, Feb. 24, 2025; AI 2027 and its authors’ blog, April 2025; Asterisk, April 14, 2026; his Senate talk, Sept. 30, 2026; Lex Fridman Podcast #506, Dec. 1, 2026; National Archives; Wikipedia. The yellow is mine.', 61, RR-L, 500, SEC, 1.18, serif=False)
    return im.crop((0, 0, W, int(y+10)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size, round(p.height/p.width, 3))
