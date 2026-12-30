"""Draws CARD.png and three previews: the box of the Amplifier Track cut out of the website, the pay, the seven organizations, the offer to them, the protest out of the first class, and what the questions and answers leave out."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
CUT = 1990  # width of the cut-out on the card
PAPER, INK, SEC, MUTE, RULE, RUST, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#f6df8e'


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

    Q = {r['what']: r['exact words'] for r in table('quotations')}
    orgs, asked = [r['organization'] for r in table('the_seven_organizations')], table('the_questions')
    words = {r['words']: int(r['times']) for r in table('words_on_the_website')}
    need(len(orgs) == 7 and not any(words[k] for k in ('disclos', 'transparen', 'label your', 'tell your', 'FTC')) and words['taxes'], 'the counts')
    need('$10,000 stipend for the 10 weeks' in Q['the pay'] and 'accommodation, meals' in Q['the pay'], 'the pay')

    def curl(s):
        return s.replace("'", '\u2019')

    t(L, 200, 'AI program pays creators $10,000:', 206, 600, serif=True, width=RR-L)
    offer = Q['the offer']
    t(L, 412, '“'+offer+'”', 206, 600, RUST, serif=True, width=RR-L)
    t(L, 526, 'The Frame Fellowship, an AI safety project in San Francisco. The last round ran from September 7 to November 15, 2026.', 62, 450, SEC, width=RR-L)
    d.line((L, 572, RR, 572), fill=INK, width=4)
    t(L, 670, '1  One of its two tracks is the “Amplifier Track”. Cut out of the website:', 72, 780)
    with Image.open(ROOT/'build/crops/track.png') as z:
        z = z.convert('RGB')
        z = z.resize((CUT, round(z.height*CUT/z.width)), Image.Resampling.LANCZOS)
    top = 716
    im.paste(z, (L, top))
    low = top+z.height
    x = L+CUT+80
    t(x, top+232, '$10,000', 280, 700, serif=True, width=RR-x)
    t(x, top+344, 'for ten weeks,', 72, 600)
    t(x, top+430, 'with housing and food', 72, 600)
    y = top+500
    d.line((x, y, RR, y), fill=INK, width=4)
    t(x, y+106, 'Whose message?', 84, 780, RUST)
    t(x, y+196, 'One of seven organizations', 66, 600, SEC, width=RR-x)
    y += 226
    step = (low-y)/7
    for i, n in enumerate(orgs):
        t(x, y+step*.68, n, 84, 560, serif=True, width=RR-x)
        y += step
        if i < 6:
            d.line((x, y, RR, y), fill=RULE, width=3)
    y = low+50
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+100, '2  One of the founders made the organizations an offer', 72, 780)
    y = para(L, y+224, '“'+Q['the offer to the organizations']+'”', 92, RR-L, 520, lh=1.24, mark='amplify your messages.')
    y -= 40
    d.line((L, y, RR, y), fill=INK, width=4)
    need(Q['the first class'].startswith('producing 260+ pieces of content reaching 7M+ estimated views') and '200+ person protest' in Q['the protest'], 'the first class')
    t(L, y+100, '3  The first class made more than 260 pieces, with an estimated 7 million views', 72, 780, width=RR-L)
    t(L, y+206, 'One of them “'+Q['the protest']+'”.', 84, 520, serif=True, width=RR-L)
    y += 262
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+100, '4  The website answers one question and leaves out the other', 72, 780, width=RR-L)
    need(sum(r['question'] == 'Will I owe taxes on the stipend?' for r in asked) == 1, 'the tax question')
    half = 1840
    t(L, y+206, 'Will I owe taxes on the stipend?', 66, 700, width=half-L-70)
    t(L, y+306, '“'+curl(Q['the taxes'].split('. ')[0])+'.”', 72, 480, serif=True, width=half-L-70)
    t(half, y+206, 'Do fellows have to tell viewers about the $10,000?', 66, 700, RUST, width=RR-half)
    t(half, y+306, f'Not among its {len(asked)} questions and answers.', 72, 480, serif=True, width=RR-half)
    y += 366
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, col in (('The $10,000 was for both tracks, and some offers could come without it. The other track promises “full editorial control”.', SEC),
                   ('Frame says that its funders have no influence on the content and that fellows “own their channels and their judgment”.', SEC),
                   ('A rule on telling viewers may stand in the contract with the fellows. The first class came before the Amplifier Track.', SEC),
                   ('Sources: framefellowship.com, as it stood on Dec. 30, 2026 (yellow marks are ours); one of the founders on LessWrong, June 12, 2026.', MUTE)):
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
