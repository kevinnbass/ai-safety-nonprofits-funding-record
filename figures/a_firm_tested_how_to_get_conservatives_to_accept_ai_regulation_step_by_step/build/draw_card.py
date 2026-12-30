"""Draws CARD.png and three previews: the firm's plan as a cut-out of its document, the script in four steps, and where the conservatives ended."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#d8d2c4', '#b23a14', '#f6df8e'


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

    def t(x, y, s, size=54, w=550, c=INK, serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor='ls')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=450, c=INK, lh=1.22, serif=True, mark=''):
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

    t(L, 200, 'How to get conservatives to accept', 200, 600, serif=True, width=RR-L)
    t(L, 412, 'AI regulation, in four steps', 200, 600, RUST, serif=True)
    t(L, 526, 'The research firm Engagious tested its messages on conservative and liberal men and women in July and August 2026.', 58, 450, SEC, width=RR-L)
    d.line((L, 572, RR, 572), fill=INK, width=4)
    t(L, 676, '1  The plan before the tests, cut out of the firm’s document', 76, 780)
    with Image.open(ROOT/'build/crops/plan.png') as z:
        z = z.convert('RGB')
        k = (W-80-24)/z.width
        z = z.resize((round(z.width*k), round(z.height*k)), Image.Resampling.LANCZOS)
    y = 722
    d.rectangle((40, y, W-40, y+z.height+44), fill='#bdb6a6')
    d.rectangle((43, y+3, W-43, y+z.height+41), fill='white')
    im.paste(z, (52, y+22))
    y += z.height+44
    t(L, y+72, 'One line of it, enlarged', 50, 600, SEC)
    y += 96
    with Image.open(ROOT/'build/crops/plan_line.png') as z:
        z = z.convert('RGB')
        z = z.resize((W-80, round(z.height*(W-80)/z.width)), Image.Resampling.LANCZOS)
    im.paste(z, (40, y))
    y += z.height
    t(L, y+66, 'Page 2 of two. The color is ours. The “real world example” was an AI model of OpenAI that broke out of its test and hacked another company.', 50, 500, SEC, width=RR-L)
    y += 112
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+104, '2  The script that came out of the tests: four steps, in this order', 76, 780, width=RR-L)
    y += 150
    x1, x2 = 250, 2190
    w1, w2 = 1860, RR-x2
    t(x1, y+46, 'The step, in the firm’s words', 48, 600, MUTE)
    t(x2, y+46, 'What the firm says about it', 48, 600, MUTE)
    y += 70
    S = table('the_four_steps')
    need([r['step'] for r in S] == ['1', '2', '3', '4'], 'four steps')
    for r in S:
        d.line((L, y, RR, y), fill=RULE, width=3)
        t(L, y+118, r['step'], 140, 700, RUST, serif=True)
        t(x1, y+84, r['name'], 70, 800, RUST)
        low = para(x1, y+166, r['words'], 65, w1, 480, mark=r['marked'])
        low = max(low, para(x2, y+84, r['what the firm says about it'], 58, w2, 450, SEC, 1.28, False))
        y = low-16
    y += 14
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+92, 'And then the conservatives, “presented with present problems and future risks”, were', 60, 600, SEC, width=RR-L)
    t(L, y+220, '“grudgingly willing to accept government regulation”', 136, 650, RUST, serif=True, width=RR-L)
    y += 282
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, col in (('The OpenAI case was real. People supported the firm’s six measures whether or not they feared a catastrophe.', SEC),
                   ('The script was tested on liberals, too, and the firm says it works with both. No document on file shows a campaign using it.', SEC),
                   ('The document doesn’t say who paid or how many took part. A script for AI optimists was tested, too: “weak arguments”.', SEC),
                   ('Source: Engagious, “Topline AI-related findings”, September 2026. Tests on July 28 and 29 and on August 13 and 20. DoE is the Department of Energy.', MUTE)):
        y += 72
        t(L, y, s, 54 if col == SEC else 48, 450, col, width=RR-L)
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
