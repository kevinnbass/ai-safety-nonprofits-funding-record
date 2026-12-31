"""Draws CARD.png and two previews: "power into the hands of a small elite" as lines that run together at a few dots.
Needs Pillow, numpy, the folder fonts/ beside this file and the page's table of quotations.
python3 -IB build/draw_card.py [FOLDER FOR THE PICTURES]   (without a folder: into the page itself)"""
import csv
import sys
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H, L, R = 3000, 3100, 130, 2870
PAPER, INK, SEC, MUTED, RUST, CROWD = '#faf9f5', '#141413', '#4a4843', '#77736a', '#9a3e20', '#a39d8f'

# ControlAI, "Designing the DIP", https://controlai.org/designing-the-dip (rows Q2 and Q6 of tables/quotations.tsv)
with (HERE.parent / 'tables/quotations.tsv').open(encoding='utf-8', newline='') as f:
    SAID = {r['id']: r['words'] for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)}
Q2, Q6 = SAID['Q2'], SAID['Q6']

TITLE = ('Most AI safety plans: “power into', 'the hands of a small elite”')
UNDER = 'An AI safety group, ControlAI, wrote that on its own website.'
WHAT, FEW = 'power', 'a small elite'
MANY = ('“At no point are citizens informed about the risks,', 'or asked for input on what to do about them.”')
WHOSE = 'ControlAI on the plan of Open Philanthropy, one of the biggest donors of AI safety'
FOOT = 'Source: ControlAI, “Designing the DIP.” ControlAI is a rival with a plan of its own. The drawing is ours and has no scale.'

STEP, DOT = 45.2, 14                      # one dot is one person, above and below the same size
COLS, ROWS, ELITE, HIGH = 61, 5, 3, 2
TIP, FLOOR, LINES, THICK = 1060, 2130, 121, 8    # the lines: upper end, lower end, how many, how thick
SS = 3                                    # the dots are drawn at three times the size
CX = (L + R) / 2


@lru_cache(None)
def font(n, w, serif=False):
    f = ImageFont.truetype(HERE / 'fonts' / ('newsreader.woff2' if serif else 'inter.woff2'), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def check():
    for words, whole in ((' '.join(TITLE).split('“')[1].strip('”'), Q2), (WHAT, Q2), (FEW, Q2), (' '.join(MANY).strip('“”'), Q6)):
        if words not in whole:
            raise SystemExit('not in the quotation: ' + words)


def shape():
    """LINES lines from the whole width to the few. How much of each pixel is ink is worked out, so the edges are clean."""
    wide, tip = (COLS - 1) / 2 * STEP, (ELITE - 1) / 2 * STEP + DOT - THICK / 2
    y, x = np.mgrid[TIP:FLOOR, 0:W].astype(float) + 0.5
    rest = (FLOOR - y) / (FLOOR - TIP)                      # 0 at the crowd, 1 at the few
    half = tip + (wide - tip) * (1 - rest) ** 3
    slope = 3 * (wide - tip) * (1 - rest) ** 2 / (FLOOR - TIP)
    u = (x - CX) / half
    near = np.clip(np.round((u + 1) * (LINES - 1) / 2), 0, LINES - 1) * 2 / (LINES - 1) - 1
    lean = np.sqrt(1 + (near * slope) ** 2)                 # THICK is measured along the floor, so all lines stand equally open
    away = np.abs(u - near) * half
    ink = np.zeros((H, W))
    ink[TIP:FLOOR] = np.clip((THICK / 2 - away) / lean + 0.5, 0, 1)
    return Image.fromarray((ink * 255).round().astype('uint8'))


def dots(places):
    big = Image.new('L', (W * SS, H * SS), 0)
    g = ImageDraw.Draw(big)
    for x, y in places:
        g.ellipse([(x - DOT) * SS, (y - DOT) * SS, (x + DOT) * SS, (y + DOT) * SS], fill=255)
    return big.resize((W, H), Image.LANCZOS)


def draw():
    check()
    im, ink = Image.new('RGB', (W, H), PAPER), shape()
    im.paste(INK, (0, 0), ink)
    im.paste(RUST, (0, 0), dots([(CX + (i - (ELITE - 1) / 2) * STEP, TIP - 42 - r * STEP)
                                 for i in range(ELITE) for r in range(HIGH)]))
    im.paste(CROWD, (0, 0), dots([(CX + (i - (COLS - 1) / 2) * STEP, FLOOR + 90 + r * STEP)
                                  for i in range(COLS) for r in range(ROWS)]))
    g = ImageDraw.Draw(im)

    def text(x, y, s, n, w, c, serif=False, a='ls'):
        f = font(n, w, serif)
        b = g.textbbox((x, y), s, font=f, anchor=a)
        if b[0] < L - 12 or b[2] > R + 12 or b[3] > H - 60:
            raise SystemExit(f'out of the card: {s} {b}')
        g.text((x, y), s, font=f, fill=c, anchor=a)

    text(L, 285, TITLE[0], 176, 640, INK, True)
    text(L, 482, TITLE[1], 176, 640, RUST, True)
    text(L, 614, UNDER, 76, 440, SEC)
    text(CX, TIP - 42 - STEP - 62, FEW, 116, 640, RUST, True, 'ms')
    box = g.textbbox((CX, 1676), WHAT, font=font(132, 620, True), anchor='ms')
    if ink.crop((box[0] - 30, box[1] - 10, box[2] + 30, box[3])).getextrema()[0] < 200:
        raise SystemExit('the word does not stand on black')
    text(CX, 1676, WHAT, 132, 620, PAPER, True, 'ms')
    text(L, 2598, MANY[0], 112, 560, INK, True)
    text(L, 2730, MANY[1], 112, 560, INK, True)
    text(L, 2836, WHOSE, 62, 440, SEC)
    text(L, 2988, FOOT, 48, 420, MUTED)
    return im


if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent
    out.mkdir(parents=True, exist_ok=True)
    card = draw()
    card.save(out / 'CARD.png')
    for w in (1000, 390):
        card.resize((w, round(H * w / W)), Image.LANCZOS).save(out / f'preview{w}.png')
