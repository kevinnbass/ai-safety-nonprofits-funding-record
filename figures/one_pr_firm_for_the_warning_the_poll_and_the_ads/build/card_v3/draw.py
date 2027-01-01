#!/usr/bin/env python3
"""Draws CARD__v3.png from tables/ads_by_month.tsv:  python3 -IB build/card_v3/draw.py OUT.png      (needs pillow, see build/requirements.txt)"""
import csv, functools, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[2]
PAPER, INK, INK2, MUTED, LINE, ACC, ACCT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20'
W, M, CW = 2000, 90, 1820                # width, margin, width of the text
BAR, STEP, LABEL = 44, 16, 48            # height of a bar, space under it, size of its label

TOP = 'The AI fear poll’s PR firm handled $18.4 million of campaign ads'
BELOW = 'Bryson Gillette headlined its October poll “Voters Fear Extinction More Than Layoffs”. The bars: ads for and against candidates that it handled for Jobs and Democracy PAC, which backs Democrats who want AI regulation. By month of payment, 2026.'
FOOT = 'Most of the money was for air time and ad space, and most was spent before the poll. No paper shows that the poll and the ads were one plan. Source: the PAC’s reports to the Federal Election Commission to November 23, 2026, without $57,720 that came back.'
LABELS = {'June': 'June: all in two weeks, all for Alex Bores', 'October': 'October, when the poll came out', 'November': 'November, to the 23rd'}

@functools.lru_cache(64)
def font(name, size, *axes):
    f = ImageFont.truetype(str(ROOT / 'build/fonts' / name), size); f.set_variation_by_axes(list(axes)); return f
def inter(size, weight=400): return font('inter.woff2', size, min(32, max(14, size)), weight)
def serif(size, weight=650): return font('newsreader.woff2', size, weight, 72)
def wrap(text, f, width):
    """the lines, or None if one word is wider than the line"""
    out, cur = [], ''
    for w in text.split():
        if f.getlength(w) > width: return None
        t = (cur + ' ' + w).strip()
        if f.getlength(t) <= width: cur = t
        else: out.append(cur); cur = w
    return out + [cur]
def lines(text, f, width):
    """as few lines as fit, and those as even as they get"""
    L = wrap(text, f, width); lo, hi = width * .5, width
    if len(L) > 1:
        for _ in range(10):
            mid = (lo + hi) / 2; q = wrap(text, f, mid)
            if q and len(q) <= len(L): hi = mid; L = q
            else: lo = mid
    return L

rows = list(csv.DictReader(open(ROOT / 'tables/ads_by_month.tsv', encoding='utf-8', newline=''), delimiter='\t'))
whole = float(rows.pop()['ads_usd']); V = [float(r['ads_usd']) for r in rows]
if len(V) != 11 or abs(sum(V) - whole) > .005 or f'${whole / 1e6:.1f} million' not in TOP: sys.exit('the months do not add up to the title')
shown = [f'${v / 1e6:.1f} million' if v else '$0' for v in V]

im = Image.new('RGB', (W, 9000), PAPER); d = ImageDraw.Draw(im); y = 78
def text(t, f, fill, lh):
    global y
    for l in lines(t, f, CW): d.text((M, y), l, font=f, fill=fill); y += round(f.size * lh)
def rule():
    global y
    d.rectangle([M, y, W - M, y + 3], fill=LINE); y += 4
text(TOP, serif(104), INK, 1.08); y += 16; text(BELOW, inter(50), INK2, 1.3); y += 24; rule(); y += 28
number = inter(LABEL + 4, 700); room = max(number.getlength(s) for s in shown) + 30
for r, v, s in zip(rows, V, shown):
    top = v == max(V); text(LABELS.get(r['month_2026'], r['month_2026']), inter(LABEL, 600 if top else 500), ACCT if top else INK, 1.25); y += 4
    w = max(4, (CW - room) * v / max(V)); d.rectangle([M, y, M + w, y + BAR], fill=ACC if top else INK2)
    d.text((M + w + 22, y + BAR / 2), s, font=number, fill=INK, anchor='lm'); y += BAR + STEP
rule(); y += 22; text(FOOT, inter(48), MUTED, 1.32)
im.crop((0, 0, W, y + 66)).save(sys.argv[1], format='PNG')
