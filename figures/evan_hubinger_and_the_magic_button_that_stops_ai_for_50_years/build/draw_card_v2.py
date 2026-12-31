"""Draws CARD.png: Evan Hubinger's sentence as a line of progress that goes flat for 50 years.
Needs Pillow: python3 -IB build/draw_card.py [FOLDER]   (without a folder: into the page itself)
Its words come from tables/what_they_wrote.tsv, its letters from build/fonts. Two smaller copies are made from the card."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
W, H, L, R, S = 3000, 2560, 130, 2870, 3          # drawn at three times the size, then brought down
PAPER, INK, SEC, MUTED, RUST = '#faf9f5', '#141413', '#4a4843', '#77736a', '#9a3e20'
STOP, PRESS = 'stop all AGI progress for 50 years', 'absolutely press that button'


@lru_cache(None)
def font(n, w, serif):
    f = ImageFont.truetype(str(ROOT/'fonts'/('newsreader.woff2' if serif else 'inter.woff2')), n*S)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def check_words():
    with (ROOT.parent/'tables/what_they_wrote.tsv').open(encoding='utf-8', newline='') as f:
        his = [r['words'] for r in csv.DictReader(f, delimiter='\t') if r['source_id'] == 'S1']
    if len(his) != 1 or STOP not in his[0] or PRESS not in his[0]:
        raise SystemExit('his words on the card are not in the table')


def draw():
    check_words()
    im = Image.new('RGB', (W*S, H*S), PAPER)
    g = ImageDraw.Draw(im)

    def text(x, y, s, n, w=450, c=INK, serif=False, a='ls'):
        f = font(n, w, serif)
        b = [v/S for v in g.textbbox((x*S, y*S), s, font=f, anchor=a)]
        if n < 44 or b[0] < L-14 or b[2] > R+14 or b[3] > H-40:
            raise SystemExit(f'too small or out of the card: {s} {b}')
        g.text((x*S, y*S), s, font=f, fill=c, anchor=a)
        return b

    def disc(x, y, r, c):
        g.ellipse([(x-r)*S, (y-r)*S, (x+r)*S, (y+r)*S], fill=c)

    def bar(xa, xb, y, w, c):
        g.rectangle([xa*S, (y-w/2)*S, xb*S, (y+w/2)*S], fill=c)

    def curve(xa, xb, y, slope, w, c):
        """The curve as one closed shape on a sheet of its own, eight times as fine, so that its edges are smooth."""
        k, x0, y0 = 8, int(xa-w), int(min(y(xa), y(xb))-w)
        wide, high = int(xb+w)-x0, int(max(y(xa), y(xb))+w)-y0
        sheet = Image.new('L', (wide*k, high*k), 0)
        d = ImageDraw.Draw(sheet)
        up, down = [], []
        for i in range(201):
            x = xa+(xb-xa)*i/200
            m = slope(x)
            q = w/2/(1+m*m)**0.5
            up.append(((x-m*q-x0)*k, (y(x)+q-y0)*k))
            down.append(((x+m*q-x0)*k, (y(x)-q-y0)*k))
        d.polygon(up+down[::-1], fill=255)
        for x in (xa, xb):
            cx, cy = (x-x0)*k, (y(x)-y0)*k
            d.ellipse([cx-w/2*k, cy-w/2*k, cx+w/2*k, cy+w/2*k], fill=255)
        sheet = sheet.resize((wide*S, high*S), Image.LANCZOS)
        im.paste(c, (x0*S, y0*S), sheet)

    text(L-6, 290, 'A man at Anthropic wrote he’d', 184, 640, INK, True)
    text(L-6, 498, 'stop human-level AI for 50 years', 184, 640, RUST, True)
    text(L, 640, 'If he had a magic button. That was in 2023. Today he heads a safety team there.', 70, 420, SEC)

    # one curve, cut at the button; its second half goes on where the first stopped, 50 years later
    x0, x1, flat, c, w = 640, 2510, 1630, 0.00135, 20
    lx, gap = L+w/2, x1-x0
    low = flat+c*(x0-lx)**2
    for xa, xb, shift in ((lx, x0, 0), (x1, R-w/2, gap)):
        curve(xa, xb, lambda x: low-c*(x-shift-lx)**2, lambda x: -2*c*(x-shift-lx), w, INK)
    bar(x0, x1, flat, w, RUST)
    disc(x1, flat, w/2, INK)

    # the press
    g.rectangle([(x0-3)*S, 1170*S, (x0+3)*S, flat*S], fill=RUST)
    disc(x0, flat, 48, RUST)
    text(x0-48, 1116, '\u201c'+PRESS+'\u201d', 124, 600, INK, True)

    # the 50 years
    text(x1-30, flat-72, '\u201c'+STOP+'\u201d', 112, 620, RUST, True, 'rs')
    text(x0+62, flat+172, 'You\u2019re 40', 100, 640)
    text(x1, flat+172, 'You\u2019d be 90', 100, 640, INK, False, 'rs')
    text(L, low+118, 'Progress toward human-level AI', 64, 450, SEC)

    text(L, 2396, 'There’s no such button, and he wrote that a general pause by governments wouldn’t be good policy.', 48, 420, MUTED)
    text(L, 2468, 'Evan Hubinger on LessWrong, October 25, 2023, speaking for himself. The line is our drawing.', 48, 420, MUTED)
    return im.resize((W, H), Image.LANCZOS)


if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent
    out.mkdir(parents=True, exist_ok=True)
    card = draw()
    card.save(out/'CARD.png', optimize=True)
    for w in (390, 1000):
        card.resize((w, round(H*w/W)), Image.LANCZOS).save(out/f'preview{w}.png')
    print('card: drawn')
