#!/usr/bin/env python3
"""Draws CARD.png and CARD_2.png from sources/ (Python 3 and Pillow)."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from count import ROOT, PRICE, words
from PIL import Image, ImageDraw, ImageFont
PAPER, INK, INK2, MUTE, LINE, ACC, ACCT, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#ffe27a'
W, L, R = 3000, 135, 2865
def font(kind, size, wt=400):
    f = ImageFont.truetype(os.path.join(ROOT, 'build', 'fonts', ('newsreader' if kind == 'n' else 'inter') + '.woff2'), size); f.set_variation_by_axes([wt, 60] if kind == 'n' else [28, wt]); return f
class Card:
    def __init__(s): s.i = Image.new('RGB', (W, 3750), PAPER); s.d = ImageDraw.Draw(s.i)
    def t(s, x, y, txt, size, col=INK, wt=400, k='i'):
        f = font(k, size, wt); s.d.text((x, y), txt, font=f, fill=col); b = s.d.textbbox((x, y), txt, font=f); assert b[0] >= 40 and b[2] <= W - 40 and b[3] <= 3750, ('runs out', txt, b); return b
    def title(s, y, lines, z):
        while max(s.d.textlength(l, font=font('n', z, 650)) for l in lines) > R - L: z -= 2
        for l in lines: s.t(L, y, l, z, INK, 650, 'n'); y += int(z * 1.1)
        return y + 60
    def passage(s, y, text, marks, size):
        """the quotation word for word; the marked words on yellow"""
        top = y; x0 = L + 85; f = font('n', size, 480); g = font('n', size, 700); sp = s.d.textlength(' ', font=f); spans = [(text.index(m), text.index(m) + len(m)) for m in marks]; lines = [[]]; x = x0; p = 0
        for w in text.split(' '):
            k = next((i for i, (a, b) in enumerate(spans) if a < p + len(w) and p < b), None); p += len(w) + 1; n = s.d.textlength(w, font=g if k is not None else f)
            if x + n > R: lines.append([]); x = x0
            lines[-1].append((x, w, n, k)); x += n + sp
        for l in lines:
            for j, (x, w, n, k) in enumerate(l):
                if k is not None: s.d.rectangle([x - 10, y - size * .05, x + n + (sp + 1 if j + 1 < len(l) and l[j + 1][3] == k else 10), y + size * 1.1], fill=MARK)
            for x, w, n, k in l: s.d.text((x, y), w, font=g if k is not None else f, fill=INK)
            y += int(size * 1.3)
        s.d.rectangle([L, top + 12, L + 18, y - 20], fill=ACC); return y
    def foot(s, y, lines, name):
        s.d.rectangle([L, y, R, y + 3], fill=LINE); y += 36
        for l in lines: s.t(L, y, l, 70, MUTE); y += 90
        i = s.i.crop((0, 0, W, y + 35)); assert i.height <= 1.25 * W, i.height; i.save(f'{ROOT}/{name}', optimize=True); print(name, i.size)
def card1():
    c = Card(); y = c.title(80, ['EU money helped put a price', f'on watching you: ${PRICE} a year'], 236)
    for l in ('The system: everybody on earth wears a tag around the neck,', 'with cameras and microphones. An AI watches live.'): c.t(L, y, l, 96, INK2); y += 124
    y += 75; c.t(L, y, 'Nick Bostrom, then at Oxford, in a research paper of 2019:', 96, INK, 650); y += 165
    y = c.passage(y, f'"{words("the price")} {words("the saving")}"', ['US$140,', 'the entire world population could be continuously monitored', 'a net saving'], 158) + 70
    c.foot(y, ['The research paper calls the scene a "vignette" and offers no judgment on the balance.', 'An EU research grant helped fund it. Source: "The Vulnerable World Hypothesis", Global', 'Policy, November 2019, pages 465, 466, 468 and 471.'], 'CARD.png')
def card2():
    c = Card(); y = c.title(80, ['The camera comes off only where', 'other sensors are watching'], 236)
    for l in ('The "freedom tag" in a research paper of 2019: cameras and', 'microphones around everybody\'s neck. The rule for taking it off:'): c.t(L, y, l, 96, INK2); y += 124
    y += 95; y = c.passage(y, f'"{words("taking it off")}"', ['Citizens are not permitted to remove the freedom tag,', 'most indoor environments and motor vehicles'], 176) + 70
    c.foot(y, ['The research paper calls the scene a "vignette" and offers no judgment on the balance.', 'Source: Nick Bostrom, "The Vulnerable World Hypothesis", Global Policy,', 'November 2019, pages 465, 466 and 468.'], 'CARD_2.png')
card1(); card2()
