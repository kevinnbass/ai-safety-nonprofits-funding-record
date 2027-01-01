#!/usr/bin/env python3
"""Draws CARD.png from sources/ (Python 3 and Pillow)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from count import ROOT, Q, I, rising
from PIL import Image, ImageDraw, ImageFont
PAPER, INK, INK2, MUTE, LINE, ACC, ACCT, PALE = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#e6b39f'
W, L, R = 3000, 135, 2865
def font(kind, size, wt=400):
    f = ImageFont.truetype(os.path.join(ROOT, 'build', 'fonts', ('newsreader' if kind == 'n' else 'inter') + '.woff2'), size); f.set_variation_by_axes([wt, 60] if kind == 'n' else [28, wt]); return f
im = Image.new('RGB', (W, 3700), PAPER); d = ImageDraw.Draw(im); boxes = []
def t(x, y, txt, size, col=INK, wt=400, a='la', k='i'):
    f = font(k, size, wt); d.text((x, y), txt, font=f, fill=col, anchor=a); b = d.textbbox((x, y), txt, font=f, anchor=a)
    assert b[0] >= 40 and b[2] <= W - 40, ('runs out', txt, b)
    for q, n in boxes: assert b[2] <= q[0] or b[0] >= q[2] or b[3] <= q[1] or b[1] >= q[3], ('covers', txt, n)
    boxes.append((b, txt)); return b
t(L, 85, "LEOPOLD ASCHENBRENNER'S FUND, 2024 TO 2026", 78, MUTE, 600); d.rectangle([L, 195, R, 198], fill=LINE); y = 232
for l in ('He warned about AI.', 'Then his fund bet', '$20 billion on it.'): t(L, y, l, 262, INK, 650, k='n'); y += 264
y += 45
t(L, y, 'U.S. stocks and call options the fund reported,', 92, INK2); y += 112
t(L, y, 'in billions of dollars, at the end of each quarter', 92, INK2); y += 150
x = L
for name, col in (('Stocks', ACC), ('Options that gain when a stock rises', PALE)):
    d.rectangle([x, y + 14, x + 64, y + 78], fill=col); x = t(x + 88, y, name, 84, INK2, 600)[2] + 90
y += 150
top, base = y + 130, y + 1480; n = len(Q); step = (R - L) / n; bw = step * .7; mx = max(rising(r) for r in Q); S = (base - top) / mx
for i, r in enumerate(Q):
    x0 = L + step * i + (step - bw) / 2; s = I(r, 'shares_dollars') * S; c = I(r, 'calls_dollars') * S
    d.rectangle([x0, base - s, x0 + bw, base], fill=ACC)
    if c >= 1: d.rectangle([x0, base - s - c, x0 + bw, base - s], fill=PALE)
    big = i >= n - 2; t(x0 + bw / 2, base - s - c - 22, f'{rising(r) / 1e9:.1f}', 132 if big else 96, ACCT if big else INK, 700, 'mb')
    yr, mo = r['report_date'][:4], {'03': 'Mar', '06': 'Jun', '09': 'Sep', '12': 'Dec'}[r['report_date'][5:7]]
    t(x0 + bw / 2, base + 26, mo, 88, INK if big else INK2, 700 if big else 500, 'ma'); t(x0 + bw / 2, base + 128, yr, 80, INK if big else MUTE, 700 if big else 400, 'ma')
d.rectangle([L, base, R, base + 5], fill=INK)
yy = top + 10
t(L, yy, 'June 4, 2024', 100, ACCT, 700); t(L, yy + 122, 'He publishes the warning', 92, INK, 500); t(L, yy + 232, 'and announces the fund', 92, INK, 500); t(L, yy + 342, 'on the same day.', 92, INK, 500)
y = base + 265; d.rectangle([L, y, R, y + 3], fill=LINE); y += 32
for l in ('The drop is mostly positions that were gone by September, not a loss figure.', 'Options that gain when a stock falls are left out: $8.5 billion in March 2026.', "Source: the fund's reports to the SEC (Form 13F)."): t(L, y, l, 74, MUTE); y += 94
im = im.crop((0, 0, W, y + 36)); assert im.height <= 1.25 * W, im.height
im.save(f'{ROOT}/CARD.png', optimize=True); print('CARD.png', im.size)
