"""Draws CARD.png and three previews: the grades on one scale, the sentence, and two cut-outs of the grader's report on Claude."""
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

    G, C, S = [table(n) for n in ('the_grades', 'the_seven_copies', 'the_sentences')]
    said = {r['key']: r['the words'] for r in S}
    LV = ['Minimal', 'Low', 'Moderate', 'High', 'Unacceptable']
    COL = ['#2f6b4a', '#7ea27f', '#d98a4e', '#c1502a', '#8c2410']

    def grade(who, day):
        r = [r for r in G if r['what was graded'].startswith(who) and r['day'] == day]
        need(len(r) == 1, who)
        return LV.index(r[0]['grade'])

    t(L, 212, 'Anthropic’s website still uses', 212, 600, serif=True, width=RR-L)
    t(L, 430, 'a safety grade Claude has lost', 212, 600, RUST, serif=True, width=RR-L)
    y = para(L, 574, 'Anthropic’s web page on MagicSchool, a maker of AI tools for teachers that uses Claude, and the grades that Common Sense Media gives now. Both opened Dec. 30, 2026.', 78, RR-L, 520, SEC, 1.24, serif=False)-42
    d.line((L, y, RR, y), fill=INK, width=4)

    # 1: the scale
    x0, cw, gap = 1290, 442, 12
    y += 104
    t(L, y, '1  Claude now has the grade that OpenAI has on Anthropic’s page', 88, 780, width=RR-L)
    y += 116
    t(L, y, 'Five grades of risk:', 72, 520, SEC, width=x0-L-40)
    for i, s in enumerate(LV):
        t(x0+cw*i+(cw-gap)/2, y, s, 70, 720, COL[i] if i != 1 else '#55795a', a='m', width=cw-14)
    y += 38

    def head(s, c):
        nonlocal y
        d.rectangle((L, y, RR, y+104), fill=c)
        t(L+30, y+76, s, 72, 740, PAPER)
        y += 104

    def row(name, sub, now, word, old=None, oldword=''):
        nonlocal y
        h = 186
        t(L, y+88, name, 84, 780, width=x0-L-40)
        t(L, y+158, sub, 58, 500, SEC, width=x0-L-40)
        for i in range(5):
            a = (x0+cw*i, y+18, x0+cw*(i+1)-gap, y+h-18)
            d.rectangle(a, fill=COL[i] if i == now else '#efebe0')
            if i == now:
                t((a[0]+a[2])/2, y+118, word, 76, 760, '#ffffff', a='m', width=cw-40)
            elif i == old:
                d.rectangle(a, outline=COL[i], width=7)
                t((a[0]+a[2])/2, y+116, oldword, 68, 640, COL[i] if i != 1 else '#55795a', a='m', width=cw-40)
        y += h
        d.line((L, y, RR, y), fill=RULE, width=3)

    cm = grade('Claude', '2024-08-27')
    head('What Anthropic’s page says', RUST)
    row('Claude', 'Anthropic’s AI. The page gives no year.', cm, 'Claude')
    row('OpenAI', 'Its rival. The page names no product.', grade('OpenAI', 'no day given'), 'OpenAI')
    head('What Common Sense Media says now', INK)
    row('Claude', 'On the web and on phones, March 2026', grade('Claude, on', '2026-03-25'), 'Claude', cm, 'Aug. 2024')
    gm = {grade('Gemini with Teen', '2025-09-05'), grade('Gemini Under', '2025-09-05'), grade('Gemini K-12', '2026-01-09')}
    need(len(gm) == 1, 'three versions of Gemini')
    row('Google’s Gemini', 'All three versions for kids, 2025 and 2026', gm.pop(), 'Gemini', grade('Gemini', '2024-08-27'), 'Aug. 2024')
    row('ChatGPT for Teens', 'October 2026', grade('ChatGPT for Teens', '2026-10-07'), 'ChatGPT', grade('ChatGPT', '2025-10-23'), 'Oct. 2025')
    row('Perplexity', 'AI search engine, September 2026', grade('Perplexity', '2026-09-15'), 'Perplexity', grade('Perplexity', '2024-08-27'), 'Aug. 2024')
    row('Teachers’ AI tools', 'MagicSchool and three others, August 2025', grade('AI teacher', '2025-08-06'), 'as a group')

    # 2 and 3: the two documents
    y += 112
    y = int(y)
    top, lw, X2 = y, 1560, 1770
    t(L, y, '2  Anthropic’s page, word for word', 78, 780, width=lw)
    y = para(L, y+126, said['pitch'], 104, lw, 560, INK, 1.2, mark='“minimal risk” rating')
    n = [r for r in C if r['has the minimal risk sentence'] == 'yes']
    need(len(n) == 7 and all(r['the story names a year for the grade'] == 'no' for r in C), 'the copies')
    y = para(L, y+22, 'It is in all seven copies of the page that I opened, from October 2024 to December 2026.', 68, lw, 500, SEC, 1.26, serif=False)
    need(said['newer_link'].endswith('Read more'), 'the link of the newer story')
    y = para(L, y+22, 'A newer story about MagicSchool on Anthropic’s website links to this page.', 68, lw, 640, INK, 1.26, serif=False)
    y2 = top
    t(X2, y2, '3  The grader’s report on Claude', 78, 780, width=RR-X2)
    y2 += 44
    for f in ('claude_report', 'warning'):
        with Image.open(ROOT/f'build/crops/{f}.png') as c:
            k = (RR-X2)/c.width
            c = c.convert('RGB').resize((RR-X2, round(c.height*k)), Image.Resampling.LANCZOS)
            im.paste(c, (X2, y2))
            if f == 'claude_report':
                d.rectangle((X2, y2, RR, y2+c.height), outline='#cfc8b8', width=3)
            y2 += c.height+28
    y = max(y-30, y2+18)
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 14
    for s, col, n in (('The new review is of the chatbot, not of MagicSchool’s tools, and it left out the Claude that companies build on. The old grade was from chatbot reviews, too, and real. The test may have gotten harder.', INK, 72),
                      ('Anthropic, the OpenAI Foundation and Pinterest help pay for the grader’s lab. It says it alone decides.', INK, 72),
                      ('Sources: claude.com; Common Sense Media. The yellow is mine.', MUTE, 56)):
        y = para(L, y+n*1.2, s, n, RR-L, 540 if col == INK else 470, col, lh=1.2, serif=False)-n*1.2+14
    return im.crop((0, 0, W, int(y+48)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
