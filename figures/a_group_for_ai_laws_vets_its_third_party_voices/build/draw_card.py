"""Draws CARD.png and three previews: two lines cut out of a job ad, three jobs of one group side by side, and a line of Anthropic's ad."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#f6df8e'
MONTHS = ('', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December')


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def need(ok, what):
    if not ok:
        raise ValueError(what)


def day(s):
    return f'{MONTHS[int(s[5:7])]} {int(s[8:])}'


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
        need(size >= 44, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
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

    def crop(name, x, y, x2):
        """a cut-out of the real page, as wide as from x to x2, in a thin frame"""
        y = int(y)
        with Image.open(ROOT/'build/crops'/name) as z:
            z = z.convert('RGB')
            k = (x2-x-64)/z.width
            z = z.resize((round(z.width*k), round(z.height*k)), Image.Resampling.LANCZOS)
        h = z.height+56
        d.rectangle((x, y, x2, y+h), fill='#bdb6a6')
        d.rectangle((x+3, y+3, x2-3, y+h-3), fill=z.getpixel((2, 2)))
        im.paste(z, (x+32, y+28))
        return y+h

    J, Q, G = table('three_jobs'), table('quotations'), table('grants_2025')
    need(len(J) == 3 and J[0]['pay a year'] == J[1]['pay a year'] == '$100,000 to $115,000', 'the jobs')
    low, high = J[0]['pay a year'].split(' to ')
    anthropic = next(r for r in Q if r['who'] == 'Anthropic')

    t(L, 262, 'A group for AI laws vets', 300, 600, serif=True, width=RR-L)
    t(L, 562, 'its “third party voices”', 300, 600, RUST, serif=True, width=RR-L)
    t(L, 712, f'Americans for Responsible Innovation, Washington. Job ad of {day(J[0]["posted"])}, 2026, still up on December 30.', 60, 450, SEC, width=RR-L)
    d.line((L, 764, RR, 764), fill=INK, width=4)
    t(L, 860, '1  The task, cut out of the ad', 72, 780)
    x2 = 2440
    y = crop('vet.png', L, 900, x2)
    mid = (900+y)/2
    t(x2+70, mid-150, low, 232, 700, serif=True, width=RR-x2-70)
    t(x2+70, mid+72, 'to '+high, 180, 700, serif=True, width=RR-x2-70)
    t(x2+70, mid+172, 'a year for whoever does it', 72, 550, SEC, width=RR-x2-70)
    t(L, y+92, 'And the message for the partners, in the same ad', 60, 650, SEC)
    y = crop('translate.png', L, y+124, RR)
    y += 60
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+100, '2  Three jobs at the same group', 72, 780)
    y += 136
    M = ('union and labor leaders,', 'business and data center', 'message discipline, op-ed drafting,')
    H1 = (('Civil rights', 'and labor'), ('National security', 'and data centers'), ('Communications,', 'frontier AI safety'))
    LEAD = ('The partners:', 'The partners:', 'For other AI safety organizations:')
    for i, r in enumerate(J):
        t(L, y+76, H1[i][0], 72, 800, RUST)
        t(L, y+158, H1[i][1], 72, 800, RUST)
        t(L, y+222, 'posted '+day(r['posted']), 48, 500, MUTE)
        t(880, y+68, LEAD[i], 52, 550, SEC)
        words = r['for whom, in the words of the ad']
        para(880, y+144, '“'+words+'”', 68, (1660, 1960, 1660)[i], mark=M[i])
        a, b = r['pay a year'].split(' to ')
        t(RR, y+112, a, 96, 700, a='r', serif=True)
        t(RR, y+210, 'to '+b, 96, 700, a='r', serif=True)
        y += 262
        if i < 2:
            d.line((L, y, RR, y), fill=RULE, width=3)
    d.line((L, y+6, RR, y+6), fill=INK, width=4)
    y += 6
    t(L, y+100, '3  Anthropic advertised for voices, too, two weeks before the ad on top', 72, 780, width=RR-L)
    y = crop('anthropic.png', L, y+140, RR)
    t(L, y+74, f'Anthropic, Policy Communications Manager in Washington, posted {day(anthropic["day"])}. No document we have shows a tie between the two programs.', 52, 550, SEC, width=RR-L)
    y += 114
    d.line((L, y, RR, y), fill=INK, width=4)
    total, coalition = G[-1]['dollars'], next(r for r in G if r['for'] == 'AI COALITION SPONSORSHIP')['dollars']
    for s, c in (('We know the program from one line of one ad. How much money is in it, who is in it and if the voices must tell you, the ad doesn’t say.', SEC),
                 (f'The group’s grants were small in 2025: ${total} in all, ${coalition} of it for “AI COALITION SPONSORSHIP”. The ad on top is for unions and civil rights groups.', SEC),
                 ('Sources: the ads at pac.org and Anthropic’s job board, opened Dec. 30, 2026; the second job as listed at aisafety.com; the group’s Form 990 for 2025.', MUTE)):
        y += 70
        t(L, y, s, 50, 450, c, width=RR-L)
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
