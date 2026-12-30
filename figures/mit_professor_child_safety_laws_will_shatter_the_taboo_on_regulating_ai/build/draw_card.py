"""Draws CARD.png and three previews: his prediction with marked words, his answer on an FDA for AI, and a cut-out of each of the two proposals."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5600, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, MARK = '#faf9f5', '#141413', '#4a4843', '#6a665d', '#bdb6a6', '#b23a14', '#ffe27a'
# left, top and right edge of each cut-out in points of its page, and the marked words: x from, x to, top of the line
CROPS = {'child_act_page_4': (66, 660, 524, ((171, 397, 683.5), (475, 512, 701), (72, 107.5, 719))),
         'threat_act_page_18': (154, 268, 612, ((184.9, 350, 272), (252.3, 303.2, 292), (250.5, 305.5, 312)))}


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

    def para(x, y, s, size, width, w=450, c=INK, lh=1.28, serif=False, marks=()):
        """text in lines; the words in marks lie on yellow"""
        f = font(size, w, serif)
        on = set()
        for m in marks:
            need(s.count(m) == 1, 'marked words: '+m)
            on |= set(range(s.index(m), s.index(m)+len(m)))
        lines, line, at = [], [], 0
        for z in s.split(' '):
            if line and d.textlength(' '.join(q for q, _ in line)+' '+z, font=f) > width:
                lines.append(line)
                line = []
            line.append((z, at))
            at += len(z)+1
        lines.append(line)
        for ln in lines:
            whole, start = ' '.join(q for q, _ in ln), ln[0][1]
            hit = [i for i in range(len(whole)) if start+i in on]
            while hit:
                a = b = hit.pop(0)
                while hit and hit[0] == b+1:
                    b = hit.pop(0)
                x0 = x+d.textlength(whole[:a], font=f)
                x1 = x+d.textlength(whole[:b+1].rstrip(), font=f)
                d.rectangle((x0-12, y-size*.80, x1+12, y+size*.27), fill=MARK)
            d.text((x, y), whole, fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    q = {r['key']: r['the words'] for r in table('what_he_said')}
    p = {r['key']: r['the words'] for r in table('what_the_two_proposals_say')}

    def rule(y):
        d.line((L, y, RR, y), fill=INK, width=4)

    def crop(name, y):
        """a cut-out of the proposal's page, the marked words on yellow; both cut-outs are as wide as the card's text"""
        x0, y0, x1, marks = CROPS[name]
        with Image.open(ROOT/'build/crops'/(name+'.png')) as c:
            c = c.convert('RGB')
        k = (RR-L)/(x1-x0)
        c = c.resize((round((x1-x0)*k), round(c.height*(x1-x0)*k/c.width)), Image.Resampling.LANCZOS)
        on = Image.new('RGB', c.size, 'white')
        m = ImageDraw.Draw(on)
        for a, b, top in marks:
            m.rectangle(((a-x0-1.5)*k, (top-y0-1.5)*k, (b-x0+1.5)*k, (top-y0+13.5)*k), fill=MARK)
        c = ImageChops.multiply(c, on)
        im.paste(c, (L, int(y)))
        d.rectangle((L, y, L+c.width-1, y+c.height-1), outline=RULE, width=4)
        return y+c.height

    t(L, 214, 'MIT professor: Child safety laws', 212, 600, serif=True, width=RR-L)
    t(L, 420, 'will “shatter the taboo” on regulating AI', 212, 600, RUST, serif=True, width=RR-L)
    t(L, 552, 'Max Tegmark chairs the Future of Life Institute. A podcast, March 2026.', 92, 560, width=RR-L)
    y = 640
    rule(y-36)

    y += 92
    t(L, y, '1  His prediction: tests for children first, then more.', 112, 760, width=RR-L)
    need(q['first'].startswith('So, my prediction') and q['first'].endswith('an AI chatbot') and q['test'].startswith('to kids, it actually'), 'the passage')
    law, later = 'we\'re going to first see'+q['first'].split(', saying that')[0].split('we\'re going to first see')[1], 'And once'+q['test'].split('And once')[1]
    said = '… '+law+' … '+later+' … '+q['place']
    out, opened = '', False
    for z in said.replace("'", '’'):
        if z == '"':
            z, opened = ('’' if opened else '‘'), not opened
        out += z
    y = para(L, y+166, '“'+out+'”', 105, RR-L, 500, INK, 1.17, True, (
        'the first thing to shatter the taboo against regulating AI companies', '‘Let’s add a few other requirements, also.',
        'And then suddenly we’re in a fantastic place.”'))
    need(q['evil'].startswith('This is just evil'), 'evil')
    y = para(L, y+2, 'On child suicides and a chatbot’s messages to a child: “This is just evil.”', 86, RR-L, 560, INK, 1.24)
    rule(y-40)

    y += 92
    need(q['fda'] == 'Yeah, absolutely.' and q['fda_question'].endswith('there should be an FDA for AI'), 'the FDA')
    t(L, y, '2  A host: “'+q['fda_question']+'?”', 112, 760, width=RR-L)
    x = L+t(L, y+158, 'Tegmark: ', 92, 640, RUST)+22
    wide = d.textlength('“'+q['fda']+'”', font=font(136, 600, True))
    d.rectangle((x-12, y+158-110, x+wide+12, y+158+38), fill=MARK)
    t(x, y+158, '“'+q['fda']+'”', 136, 600, serif=True)
    y += 232
    rule(y)

    y += 122
    t(L, y, '3  His institute has since written two proposals.', 112, 760, width=RR-L)
    need('must pass a pre-deployment safety evaluation' in p['child_test'] and p['threat_test'].startswith('not put the system to internal use'), 'the two proposals')
    t(L, y+130, 'For the states, on dangers to children: AI Child Safety Act, page 4', 90, 640, RUST, width=RR-L)
    y = crop('child_act_page_4', y+162)
    t(L, y+122, 'For Congress, on biological weapons and more: AI Threat Prevention Act, page 18', 90, 640, RUST, width=RR-L)
    t(L, y+232, 'The company that builds the AI shall', 84, 560)
    y = crop('threat_act_page_18', y+262)
    y += 50
    rule(y)
    y += 40
    y = para(L, y+50, 'A prediction and two proposals. The one for Congress has no test for overthrowing the government.', 74, RR-L, 540, SEC, 1.18)
    y = para(L, y+4, '“CBRN”: chemical, biological, radiological, nuclear. Sources: StrictlyVC Download; futureoflife.org.', 70, RR-L, 500, SEC, 1.18)
    return im.crop((0, 0, W, int(y+4)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
    print(p.size, round(p.height/p.width, 3))
