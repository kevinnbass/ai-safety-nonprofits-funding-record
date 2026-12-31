"""Draws CARD.png: Holden Karnofsky's two sentences as one drawing. His words are read from tables/. Needs Pillow: python3 -IB build/draw_card.py --write draws the card and its previews into the page, python3 -IB build/draw_card.py OUTFILE the card alone"""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
ROOT = HERE if (HERE/'tables').is_dir() else HERE.parent   # tables beside this file, or one folder up (build/ of the page)
W, H, L, R, S = 3000, 3000, 130, 2870, 2   # S: drawn twice as large, then reduced, for clean edges
PAPER, INK, SEC, MUTE, WASH, RUST = '#faf9f5', '#141413', '#4a4843', '#77736a', '#eeebe2', '#9a3e20'
PUSH = 'the more freaked out people are about AI'
GAIN = 'the amount of incremental stuff you can do is larger'
GOOD = 'doing something that is good, and I hope they succeed at it.'
DOUBT = 'It doesn’t seem to have much effect.'


@lru_cache(None)
def font(n, w, serif):
    f = ImageFont.truetype(str(HERE/'fonts'/('newsreader.woff2' if serif else 'inter.woff2')), n*S)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def table(name):
    with (ROOT/'tables'/(name+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def draw():
    said = {r['sentence']: r['the words'] for r in table('the_whole_answer')}
    other = {r['key']: r['the words'] for r in table('the_sentences')}
    if PUSH not in said['14'] or GAIN not in said['14'] or not said['7'].endswith(GOOD) or not other['effect'].endswith(DOUBT):
        raise ValueError('a quotation on the card is not in the table')
    im = Image.new('RGB', (W*S, H*S), PAPER)
    g = ImageDraw.Draw(im)

    def text(x, y, s, n, w=450, c=INK, serif=False, a='ls'):
        b = [v/S for v in g.textbbox((x*S, y*S), s, font=font(n, w, serif), anchor=a)]
        if n < 44 or b[0] < L-10 or b[2] > R+10 or b[3] > H-60:
            raise ValueError(f'too small or out of the card: {s} {b}')
        g.text((x*S, y*S), s, font=font(n, w, serif), fill=c, anchor=a)

    def line(p, c, w):
        g.line([(x*S, y*S) for x, y in p], fill=c, width=w*S)

    def poly(p, c):
        g.polygon([(x*S, y*S) for x, y in p], fill=c)

    text(L, 285, 'Anthropic’s Karnofsky praised efforts', 158, 640, INK, True)
    text(L, 472, 'to get people “freaked out about AI”', 158, 640, RUST, True)
    text(L, 596, 'He was advising the company on AI risks in 2025 and spoke for himself. His words, drawn:', 66, 420, SEC)

    x0, base, low, top = L+3, 2430, 2190, 1010
    # the gain: a straight line, no numbers, because he gave none
    poly([(x0, low), (R, top), (R, base), (x0, base)], WASH)
    line([(x0, 800), (x0, base)], INK, 6)
    poly([(L, low-9), (R, top-9), (R, top+9), (L, low+9)], INK)
    one, two = GAIN[:31], GAIN[32:]
    text(L+60, 880, '“'+one, 118, 600, INK, True)
    text(L+60, 1015, two+'”', 118, 600, INK, True)
    text(L+60, 1118, '“Incremental stuff”: small safety steps', 66, 420, SEC)
    # what he says of those who raise the alarm
    text(R-60, 1955, 'People who raise the alarm to win strict rules are', 66, 420, SEC, a='rs')
    good, hope = GOOD[:29], GOOD[30:]
    text(R-60, 2100, '“'+good, 124, 600, INK, True, 'rs')
    text(R-60, 2240, hope+'”', 124, 600, INK, True, 'rs')
    # the alarm: the axis itself is the push
    line([(L, base), (R-90, base)], RUST, 34)
    poly([(R, base), (R-116, base-66), (R-116, base+66)], RUST)
    text(L, base+200, '“'+PUSH+'”', 138, 640, RUST, True)

    text(L, 2890, 'Podcast 80,000 Hours, no. 226, 2025, transcript. He gave no numbers. Of his own warnings: “'+DOUBT+'”', 46, 420, MUTE)
    return im.resize((W, H), Image.Resampling.LANCZOS)


def pictures():
    card = draw()
    yield 'CARD.png', card
    for w in (390, 430, 1000):
        yield f'preview{w}.png', card.resize((w, round(card.height*w/card.width)), Image.Resampling.LANCZOS)


if __name__ == '__main__':
    if '--write' in sys.argv:   # the card and its previews into the page
        for name, im in pictures():
            im.save(ROOT/name)
    else:
        draw().save(sys.argv[1] if len(sys.argv) > 1 else ROOT/'CARD.png')
