"""Draws CARD.png and three previews: the two passages with marked words, and what he said about the effect of talk."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5600, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, MARK = '#faf9f5', '#141413', '#4a4843', '#6a665d', '#bdb6a6', '#b23a14', '#ffe27a'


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

    A = {r['sentence']: r['the words'] for r in table('the_whole_answer')}
    by = {r['what it does']: r['the words'] for r in table('the_whole_answer') if r['what it does']}
    q = {r['key']: r['the words'] for r in table('the_sentences')}
    need(len(A) == 15, 'the answer has 15 sentences')

    def rule(y):
        d.line((L, y, RR, y), fill=INK, width=4)

    t(L, 214, 'Anthropic’s Karnofsky praised efforts', 212, 600, serif=True, width=RR-L)
    t(L, 420, 'to get people “freaked out about AI”', 212, 600, RUST, serif=True, width=RR-L)
    t(L, 558, 'Holden Karnofsky advised Anthropic on AI risks. He spoke for himself, on a podcast in 2025.', 84, 560, width=RR-L)
    y = 652
    rule(y-44)

    y += 74
    t(L, y, '1  He hopes that they succeed.', 104, 760)
    y = para(L, y+160, '“'+by['praises the alarm']+'”', 130, RR-L, 500, INK, 1.22, True, ('trying to get people freaked out about AI', 'doing something that is good, and I hope they succeed at it.”'))
    need(by['praises many of them'].startswith('But I think many'), 'the but')
    y = para(L, y+4, 'His next words: “'+by['criticizes some of them']+' '+by['praises many of them']+'”', 100, RR-L, 500, SEC, 1.24, True)
    rule(y-40)

    y += 82
    t(L, y, '2  Even without the big rules, he expects the alarm to help.', 104, 760, width=RR-L)
    y = para(L, y+160, '“'+by['the alarm helps smaller steps'].removeprefix('Going the other direction, ')+'”', 130, RR-L, 500, INK, 1.22, True, ('the more freaked out people are about AI, even if they don’t do the big ambitious regime, that will create more pressure',))
    y = para(L, y-6, '“Incremental stuff”: small steps in policy, AI companies and technical safety.', 90, RR-L, 560, INK, 1.22)
    rule(y-40)

    y += 82
    t(L, y, '3  But he doubts that talk does much. Of his own warnings:', 104, 760, width=RR-L)
    y = para(L, y+160, '“'+q['effect']+'”', 130, RR-L, 500, INK, 1.22, True)
    doubt = 'I’m not sure the marginal impact of more public discourse is very high right now.'
    need(doubt in q['returns'] and q['abstain'].startswith('I mostly want to abstain.') and 'evidence' in q['evidence'], 'the doubts')
    y = para(L, y-6, 'On more public talk: “'+doubt+'”', 90, RR-L, 560, INK, 1.24)
    y = para(L, y+22, 'For a big change in politics, he counts far more on new evidence or an incident.', 90, RR-L, 560, INK, 1.24)
    y = para(L, y+22, 'Should Anthropic itself be louder? “I mostly want to abstain.”', 90, RR-L, 560, INK, 1.24)
    rule(y-44)
    y = para(L, y+48, 'He asked nobody to exaggerate. Nothing I have shows that Anthropic paid for such a campaign.', 76, RR-L, 540, SEC, 1.22)
    y = para(L, y+4, 'Source: the podcast 80,000 Hours, no. 226, Oct. 30, 2025, published transcript. The yellow is mine.', 72, RR-L, 500, SEC, 1.22)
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
