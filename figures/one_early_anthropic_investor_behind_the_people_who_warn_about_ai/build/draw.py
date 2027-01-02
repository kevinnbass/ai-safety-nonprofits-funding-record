#!/usr/bin/env python3
"""Draws CARD.png and CARD_2.png from sources/ (Python 3 and Pillow)."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from count import ROOT, G, KINDS, ORDER, total, tsv
from PIL import Image, ImageDraw, ImageFont
PAPER, INK, INK2, MUTE, LINE, ACC, ACCT, MARK, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#ffe27a', '#d9b3a0'
W, L, R = 3000, 135, 2865
def font(kind, size, wt=400):
    f = ImageFont.truetype(os.path.join(ROOT, 'build', 'fonts', ('newsreader' if kind == 'n' else 'inter') + '.woff2'), size); f.set_variation_by_axes([wt, 60] if kind == 'n' else [28, wt]); return f
class Card:
    def __init__(s, h=4600): s.i = Image.new('RGB', (W, h), PAPER); s.d = ImageDraw.Draw(s.i)
    def t(s, x, y, txt, size, col=INK, wt=400, a='la', k='i'):
        f = font(k, size, wt); s.d.text((x, y), txt, font=f, fill=col, anchor=a); b = s.d.textbbox((x, y), txt, font=f, anchor=a); assert b[0] >= 40 and b[2] <= W - 40, ('runs out', txt, b); return b[2]
    def title(s, y, lines, z):
        while max(s.d.textlength(l, font=font('n', z, 650)) for l in lines) > R - L: z -= 2
        for l in lines: s.t(L, y, l, z, INK, 650, k='n'); y += int(z * 1.03)
        return y
    def foot(s, y, lines, name):
        s.d.rectangle([L, y, R, y + 3], fill=LINE); y += 30
        for l in lines: s.t(L, y, l, 62, MUTE); y += 78
        i = s.i.crop((0, 0, W, y + 28)); print(name, i.size); assert i.height <= 1.25 * W, i.height; i.save(f'{ROOT}/{name}', optimize=True)
M = lambda v: f'${v / 1e6:.1f} million'
ROWS = (('forecast', "Forecast AI's future", 'AI Futures Project, "AI 2027"'), ('pause or laws', 'Push for a pause, AI laws, lawsuits', 'PauseAI'), ('test', 'Test the models, watch the companies', 'METR'),
        ('advise governments', 'Advise governments', 'Centre for the Governance of AI'), ('chips', 'Chips and hardware', 'TamperSec'), ('reporters', 'Fund reporting on AI', 'Tarbell Center for AI Journalism'), ('research', 'Research and training', 'Center for AI Safety'))
def card1():
    assert [r[0] for r in ROWS] == ORDER
    q = 'The Series A round was led by Jaan Tallinn'; assert any(r['exact_words'].startswith(q) for r in tsv('quotations'))
    c = Card(); y = c.title(70, ['One early Anthropic investor', 'is behind the AI scare'], 250) + 50
    c.t(L, y, 'Jaan Tallinn', 150, ACCT, 750); c.t(L + 950, y + 62, 'co-founder of Skype', 84, INK2); y += 222
    f = font('n', 118, 650); n = c.d.textlength('"' + q + '"', font=f)
    c.d.rectangle([L - 10, y + 2, L + n + 10, y + 132], fill=MARK); c.t(L, y, '"' + q + '"', 118, INK, 650, k='n'); y += 150
    c.t(L, y, 'Anthropic, May 2021, on its first big round: $124 million', 76, INK2); y += 140
    c.d.rectangle([L, y, R, y + 3], fill=LINE); y += 38
    x = c.t(L, y, f'${total() / 1e6:.0f} million', 220, ACCT, 750) + 60
    c.t(x, y + 30, "with Tallinn's name on one fund's list,", 84, INK, 650); c.t(x, y + 136, 'for AI groups that do all of this:', 84, INK, 650); y += 300
    top = max(total(k) for k in ORDER); full = 2070
    for k, a, b in ROWS:
        v = total(k); w = full * v / top
        x = c.t(L, y, a, 80, INK, 700); c.t(x + 34, y + 9, b, 68, INK2); y += 104
        c.d.rectangle([L, y, L + w, y + 128], fill=ACC); c.t(L + w + 32, y + 64, M(v), 102, ACCT, 750, 'lm'); y += 172
    n = len([g for g in G if g in KINDS])
    c.foot(y + 6, [f"{n} groups, sorted by their own words, one example each. Recommended 2024 to 2026,", "Tallinn's part only, without matching pledges. Other groups on the list are left out.", 'Sources: Survival and Flourishing Fund, as of January 2, 2027; Anthropic, May 28, 2021; the groups.'], 'CARD.png')
WHAT = {'Mila': 'research institute in Montreal', 'Center for AI Safety Action Fund': 'pushes for AI policy', 'AI Futures Project': 'wrote "AI 2027"', 'Center for AI Safety': 'research', 'Oath Technologies': 'tools to oversee AI', 'AI Policy Institute': 'polls and policy', 'Tarbell Center for AI Journalism': 'grants for reporters', 'Singapore AI Safety Hub': 'safety tests', 'METR': 'tests the models', 'Amodo Design': 'hardware to check AI deals', 'Palisade Research': 'tests the models', 'PauseAI': 'wants AI stopped for now', 'MATS': 'trains researchers', 'Simon Institute for Longterm Governance': 'advises diplomats'}
SHORT = {'Tarbell Center for AI Journalism': 'Tarbell Center', 'Simon Institute for Longterm Governance': 'Simon Institute', 'Center for AI Safety Action Fund': 'CAIS Action Fund', 'Singapore AI Safety Hub': 'Singapore AI Safety Hub'}
def card2():
    m = sorted((g for g in G if g in KINDS), key=lambda g: (-G[g][3], g))[:14]; assert set(m) == set(WHAT), set(m) ^ set(WHAT)
    c = Card(); y = c.title(70, ['Fourteen AI groups, one name:', 'an early Anthropic investor'], 250) + 40
    c.t(L, y, "Tallinn's part on the list of the Survival and Flourishing Fund, 2024 to 2026", 76, INK2); y += 150
    x0 = 1370; full = 920
    for g in m:
        v = G[g][3]; c.t(L, y, SHORT.get(g, g), 84, INK, 700); c.t(L, y + 96, WHAT[g], 62, INK2)
        w = full * v / G[m[0]][3]; c.d.rectangle([x0, y + 14, x0 + w, y + 140], fill=ACC); c.t(x0 + w + 30, y + 77, M(v), 88, ACCT, 750, 'lm'); y += 190
    c.foot(y + 6, ['The 14 largest of the 51 AI groups in this count. Recommended sums, without matching pledges', 'and without the part of a second source. No influence of the money on a group is shown here.', 'Sources: Survival and Flourishing Fund, as of January 2, 2027; Anthropic, May 28, 2021; the groups.'], 'CARD_2.png')
if __name__ == '__main__': card1(); card2()
