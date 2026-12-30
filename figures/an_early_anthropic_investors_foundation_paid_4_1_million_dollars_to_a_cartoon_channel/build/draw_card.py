"""Draws CARD.png and three previews: a sentence cut out of a cartoon's script, the four sums paid to its makers, two other cartoons, and the donation page."""
import csv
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

    pay = table('payments')
    dollars = [int(r['paid'].strip('$').replace(',', '')) for r in pay]
    C = {r['words']: r for r in table('words_counted')}
    names = C['Anthropic']['film on Anthropic']
    need(len(pay) == 4 and all(C[k]['film on Anthropic'] == '0' for k in ('Moskovitz', 'Good Ventures', 'Coefficient Giving or Open Philanthropy')), 'the counts')
    views = Q['views of that film'].split()[0]

    t(L, 200, 'An early Anthropic investor’s foundation', 206, 600, serif=True, width=RR-L)
    t(L, 400, 'paid $4.1 million to a cartoon channel', 206, 600, RUST, serif=True, width=RR-L)
    t(L, 506, 'The investor is Dustin Moskovitz. The foundation is Good Ventures. The YouTube channel is Rational Animations.', 60, 450, SEC, width=RR-L)
    d.line((L, 550, RR, 550), fill=INK, width=4)
    t(L, 640, '1  What the channel’s cartoon on Anthropic says, cut out of its script of August 2025', 66, 780, width=RR-L)
    x2, right = 2610, 2530
    low = crop('essential.png', L, 684, right)
    for y, big, small in ((860, f'${sum(dollars):,}', 'from the foundation to the channel'), (1190, names+' times', 'the script names Anthropic'), (1500, '0 times', 'it names Moskovitz or the foundation')):
        t(x2, y, big, 180, 700, serif=True, width=RR-x2)
        t(x2, y+80, small, 52, 550, SEC, width=RR-x2)
        if big != '0 times':
            d.line((x2, y+134, RR, y+134), fill=RULE, width=4)
    y = max(low, 1590)+46
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+90, '2  Four sums, and what each was for on the foundation’s tax returns', 66, 780, width=RR-L)
    y += 128
    xb, full, xp, old = 760, 1010, 2210, ''
    for r, n in zip(pay, dollars):
        year = 'Year to '+r['tax year of the foundation'].split(' to ')[1]
        if year != old:
            t(L, y+82, year, 58, 600, SEC, width=xb-L-30)
        w = full*n/max(dollars)
        safe = 'AI SAFETY' in r['purpose, as the return prints it']
        d.rectangle((xb, y+20, xb+w, y+106), fill=RUST if safe else '#b9ae9a')
        t(xb+w+24, y+86, r['paid'], 68, 750, RUST if safe else INK)
        words = r['purpose, as the return prints it']
        a, b = words.split(' TOPICS RELATED TO ')
        t(xp, y+50, a+' TOPICS RELATED TO', 48, 500, MUTE, width=RR-xp)
        if safe:
            z = d.textlength('AI SAFETY', font=font(56, 750))
            d.rectangle((xp-8, y+62, xp+z+8, y+123), fill=MARK)
        t(xp, y+112, b, 56, 750, width=RR-xp)
        y, old = y+142, year
    y += 22
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+90, '3  How another cartoon ends: “How Misaligned AI Personas Lead to Human Extinction – Step by Step”', 66, 780, width=RR-L)
    y = crop('lights_out.png', L, y+130, RR)
    x3, w1, ends = 1840, 1660, []
    for x, head, sub, s, m in ((L, '“What happens if AI just keeps getting smarter?”', '1.7 million views by September 2026', said('extinct'), 'humanity would go extinct”'),
                          (x3, 'The end of that cartoon', 'ControlAI paid the channel $89,271 for video production in 2025', said('the call', "Visit controlai.com now and join the movement to protect humanity's future."), 'join the movement')):
        need(round(int(views.replace(',', ''))/1e6, 1) == 1.7, 'views')
        t(x, y+92, head, 66, 800, RUST, width=w1)
        t(x, y+156, sub, 50, 500, MUTE, width=w1)
        ends.append(para(x, y+242, s, 74, w1, mark=m))
    y = int(max(ends))-22
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+90, '4  Who pays, by the channel’s own donation page', 66, 780, width=RR-L)
    low = crop('grants.png', L, y+130, 1760)
    y2 = para(x3, y+230, 'Coefficient Giving was founded by Dustin Moskovitz and Cari Tuna.', 92, w1, 520)
    para(x3, y2+50, 'The donation page does not mention Anthropic.', 92, w1, 600, RUST)
    y = low+44
    d.line((L, y, RR, y), fill=INK, width=4)
    first = sum(n for r, n in zip(pay, dollars) if 'EFFECTIVE ALTRUISM' in r['purpose, as the return prints it'])
    for s, col in ((f'The first three sums, ${first:,}, were for videos on effective altruism. The last payment on record came before the cartoon on Anthropic, and no return names it.', SEC),
                   ('Moskovitz moved the Anthropic stake into a nonprofit in early 2025 and says that Anthropic should slow down. The script also names limits of Anthropic’s work.', SEC),
                   ('Sources: Good Ventures Foundation’s tax returns, 2022 to 2024; the channel’s scripts on LessWrong and its donation page. The marks are ours.', MUTE)):
        y += 70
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
