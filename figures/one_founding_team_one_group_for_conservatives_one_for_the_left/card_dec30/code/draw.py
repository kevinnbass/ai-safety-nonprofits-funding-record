#!/usr/bin/env python3
"""Draws out/2_PICTURE_1.png: a map of the money around Humans First. Every word comes from tables/strings.tsv, every number from tables/money.tsv. Writes ELEMENTS.tsv and the looks."""
import csv, json, math, re
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
R = Path(__file__).resolve().parent.parent; F = Path('fonts')
PAPER, INK, SEC, MUTE, RULE, RUST, YEL = '#faf9f5', '#141413', '#4a4843', '#77736a', '#cfc9ba', '#b23a14', '#ffe27a'
W, H, L, E = 3000, 5200, 120, 2880; SMALL = 66
rd = lambda n: list(csv.DictReader(open(R/'tables'/n, encoding='utf-8', newline=''), delimiter='\t', quoting=csv.QUOTE_NONE))
S = {r['id']: r for r in rd('strings.tsv')}; M = rd('money.tsv'); used = {}
for r in M: r['low'], r['high'] = int(r['low']), int(r['high'])
lend = [r for r in M if r['group'] == 'lender']; jobs = [r for r in M if r['group'] == 'job']
K = 208 / math.sqrt(max(r['high'] for r in lend)); rad = lambda v: K * math.sqrt(v)      # one scale for every black circle: area = dollars
im = Image.new('RGB', (W, H), PAPER); d = ImageDraw.Draw(im)
@lru_cache(None)
def font(s, w=450, serif=False):
    f = ImageFont.truetype(str(F/('newsreader.woff2' if serif else 'inter.woff2')), s); f.set_variation_by_axes([w, 60] if serif else [28, w]); return f
def note(i, s): used.setdefault(i, []).append(s)
def t(x, y, s, size, w=450, c=INK, a='l', serif=False, id=None):
    assert size >= SMALL, s
    f = font(size, w, serif); n = d.textlength(s, font=f); x0 = {'l': x, 'm': x-n/2, 'r': x-n}[a]; assert x0 >= L-6 and x0+n <= E+6, (s, x0, n)
    d.text((x, y), s, fill=c, font=f, anchor=a+'s'); note(id or 'number', s); return x0+n
def para(x, y, i, size, width, w=450, c=INK, serif=False, lh=1.26):
    f = font(size, w, serif); out = ['']
    for z in S[i]['on the picture'].split():
        if out[-1] and d.textlength(out[-1]+' '+z, font=f) > width: out.append('')
        out[-1] = (out[-1]+' '+z).strip()
    for l in out: d.text((x, y), l, fill=c, font=f, anchor='ls'); y += size*lh
    note(i, S[i]['on the picture']); return y
def s(x, y, i, size, **k): return t(x, y, S[i]['on the picture'], size, id=i, **k)
def dot(x, y, v): r = rad(v); d.ellipse((x-r, y-r, x+r, y+r), fill=INK); return r
def dash(x0, y0, x1, y1, c=RUST, width=11):
    q = math.hypot(x1-x0, y1-y0); n = max(1, round(q/58))
    for k in range(n): d.line((x0+(x1-x0)*k/n, y0+(y1-y0)*k/n, x0+(x1-x0)*(k+.58)/n, y0+(y1-y0)*(k+.58)/n), fill=c, width=width)
def head(x, y): d.polygon([(x-34, y-46), (x+34, y-46), (x, y+6)], fill=RUST)
def norm(x): return x.replace('’', "'").replace('“', '"').replace('”', '"')
def crop(name, first, last, mark, width, x, y, under=False):
    """the passage out of the picture of the original page; what else stands on its first and last line is covered with the page's own ground"""
    q = json.load(open(R/f'papers/shots/{name}.json')); page = Image.open(R/f'papers/shots/{name}.png').convert('RGB'); ws = []
    for w in q['words']:
        if w[3] < w[1] and '-' in w[0]:      # a word broken at its hyphen by the page: its right end is where the ink of that line ends
            hh = w[4]-w[2]; g = page.crop((round(w[1]), round(w[2]), min(page.width, round(w[1]+hh*2.2)), round(w[4]))).convert('L').point(lambda v: 255 if v < 120 else 0).getbbox(); ws.append(['', w[1], w[2], w[1]+g[2], w[4]]); w = [w[0], min(v[1] for v in q['words'] if abs(v[2]-w[2]) < 4), w[2]+hh*1.143, w[3], w[4]+hh*1.143]
        ws.append(w)
    T = [norm(w[0]) for w in ws]
    def at(p, a=0):
        p = p.split(); N = [k for k in range(a, len(T)) if T[k]]; h = [k for k in range(len(N)-len(p)+1) if [T[v] for v in N[k:k+len(p)]] == p]; assert h, p; return N[h[0]], N[h[0]+len(p)-1]
    i, _ = at(first); _, j = at(last, i); a, b = at(mark[0], i)[0], at(mark[1], i)[1]; P = ws[i:j+1]; h = P[0][4]-P[0][2]
    x0, x1 = min(w[1] for w in P)-h*.45, max(w[3] for w in P)+h*.45; y0, y1 = P[0][2]-h*(.3 if under else .22), P[-1][4]+h*(.4 if under else .22); ground = page.getpixel((round(x0+3), round(P[0][2])))
    g = ImageDraw.Draw(page); rows = []
    for w in ws:
        if w not in P and w[2] < y1 and w[4] > y0 and w[3] > x0 and w[1] < x1: g.rectangle((w[1]-6, max(y0, w[2]-4), w[3]+(6 if ws.index(w) < i-1 else 2), w[4]+4), fill=ground)
    for w in ws[a:b+1]:
        if rows and abs(rows[-1][1]-w[2]) < h*.5: rows[-1][2] = w[3]
        else: rows.append([w[1], w[2], w[3], w[4]])
    if under:
        for r in rows: g.rectangle((r[0], r[3]-h*.02, r[2], r[3]+h*.07), fill=YEL)
    else:
        lay = Image.new('RGB', page.size, 'white'); q2 = ImageDraw.Draw(lay)
        for r in rows: q2.rectangle((r[0]-6, r[1]+2, r[2]+6, r[3]-2), fill=YEL)
        page = ImageChops.multiply(page, lay)
    c = page.crop((round(x0), round(y0), round(x1), round(y1))); c = c.resize((width, round(c.height*width/c.width)), Image.LANCZOS); im.paste(c, (x, y)); d.rectangle((x, y, x+width, y+c.height), outline=RULE, width=4)
    note('page:'+name, ' '.join(w[0] for w in P if w[0])); return y+c.height
def mil(v): return f'${v/1e6:.2f} million'

# ---- head
x = s(L-6, 230, 't1', 196, w=640, c=RUST, serif=True); s(x+48, 230, 't2', 196, w=640, serif=True); s(L-6, 440, 't3', 196, w=640, serif=True)
y = para(L, 560, 'sub', 78, E-L, w=450, c=SEC); d.line((L, y-40, E, y-40), fill=INK, width=5)
# ---- 1 the lender: three circles by size; 2 its loan: no sum, so no circle
y += 60; s(L, y, 'h1', 88, w=720); s(2290, y, 'h2', 88, w=720, c=RUST); s(L, y+88, 'h1b', 70, c=SEC); s(2290, y+88, 'h2b', 70, c=RUST)
cy = round(y+345); cx = [215, 800, 1350]; rx = 2520
for a, r in zip(cx, lend):
    q = dot(a, cy, r['high'])
    if q < 130:      # too small for its number: the number stands beside it
        t(a+q+24, cy+2, mil(r['high']).split()[0], 80, w=720); t(a+q+24, cy+72, 'million', 66, w=600); t(a, cy+282, r['what'], 78, w=700, a='m'); continue
    d.text((a, cy+2), mil(r['high']).split()[0], fill=PAPER, font=font(80, 720), anchor='ms'); d.text((a, cy+72), 'million', fill=PAPER, font=font(66, 600), anchor='ms'); note('number', mil(r['high'])); t(a, cy+282, r['what'], 78, w=700, a='m')
d.line((1590, cy-208, 1640, cy-208, 1640, cy+208, 1590, cy+208), fill=INK, width=12, joint='curve'); dash(1670, cy, rx-250, cy); d.polygon([(rx-262, cy-36), (rx-262, cy+36), (rx-206, cy)], fill=RUST); d.text((rx, cy+72), '$?', fill=RUST, font=font(210, 640, True), anchor='ms'); note('h2b', '$?')
b = crop('humans_first_about', 'Humans First launched', 'Center for AI Safety.', ('with an initial loan', 'Center for AI Safety.'), E-L, L, round(cy+318), True)
y = para(L, b+90, 'loan', 74, E-L, w=480)
# ---- 3 the split
y += 36; d.line((L, y-76, E, y-76), fill=RULE, width=4); y += 20; s(L, y, 'h3', 88, w=720)
b = crop('ad_michigan_lead_organizer', 'Humans First is now the conservative', 'founding team.**', ('We are the left-of-center', 'founding team.**'), E-L, L, round(y+42)); s(E, y, 'c2', 66, c=MUTE, a='r')
XL, XR, WL = L, 1790, 1540; al, ar = 200, XR+80
d.line((al, b, al, b+60), fill=INK, width=12); d.line((ar, b, ar, b+60), fill=INK, width=12)
for x in (al, ar): d.polygon([(x-34, b+46), (x+34, b+46), (x, b+98)], fill=INK)
hy = b+190; s(XL, hy, 'l1', 110, w=660, serif=True); s(XL, hy+84, 'l2', 70, c=SEC); s(XR, hy, 'r1', 110, w=660, serif=True); s(XR, hy+84, 'r2', 70, c=SEC)
gy = hy+196; d.text((XL+72, gy+40), '$?', fill=RUST, font=font(120, 640, True), anchor='ms'); s(XL+175, gy-12, 'l3', 80, w=580, c=RUST, serif=True); s(XL+175, gy+72, 'l4', 70)
d.text((XR+72, gy+40), '$?', fill=RUST, font=font(120, 640, True), anchor='ms'); s(XR+175, gy+26, 'r5', 74, w=600, c=RUST)
jy = gy+186; s(XL, jy, 'l5', 74, w=700); para(XR, jy, 'r7', 70, E-XR)
for r in jobs[:2]:
    jy += 92; dot(XL+110, jy-24, r['high']); t(XL+175, jy, r['what'], 70, id='job'); t(XL+WL, jy, f"${r['low']:,}"+(f" to ${r['high']:,}" if r['low'] != r['high'] else ''), 70, w=700, a='r')
jy += 92; assert len({r['high'] for r in jobs[2:]}) == 1 and len(jobs) == 5
for k in range(3): dot(XL+22+44*k, jy-24, jobs[2]['high'])
s(XL+175, jy, 'l6', 70); t(XL+WL, jy, f"${jobs[2]['high']:,} each", 70, w=700, a='r')
y = jy+62; d.line((L, y, E, y), fill=INK, width=5)
y = para(L, y+76, 'f1', 66, E-L, w=600, lh=1.17); y = para(L, y+4, 'f2', 64, E-L, c=MUTE, lh=1.16)
H2 = round(y-18); print('height', H2, 'ratio', round(H2/W, 3)); im = im.crop((0, 0, W, H2)); im.save(R/'out/2_PICTURE_1.png', optimize=True)
for n in (390, 1000): im.resize((n, round(H2*n/W)), Image.LANCZOS).save(R/f'look_{n}.png')
# ---- ELEMENTS.tsv
left = [i for i in S if i not in used]; assert not left, left
with open(R/'ELEMENTS.tsv', 'w', encoding='utf-8') as f:
    f.write("what stands on the picture\tthe paper's exact words\taddress\tsaved file\tplace\n")
    for i, r in S.items(): f.write('\t'.join([r['on the picture'], r['exact words'], r['address'], r['saved file'], r['place']])+'\n')
    for r in M: f.write('\t'.join([(r['what']+': '+mil(r['high'])+', a black circle') if r['group'] == 'lender' else r['what']+f": ${r['low']:,}"+(f" to ${r['high']:,}" if r['low'] != r['high'] else '')+', a black circle'+(' of the higher sum' if r['low'] != r['high'] else ''), r['exact words'], r['address'], r['saved file'], r['place']])+'\n')
    for i, a, sf, pl in (('page:humans_first_about', 'https://humansfirst.com/about', 'papers/humans_first_about.html, picture papers/shots/humans_first_about.png', 'Our History, first paragraph; yellow line ours'), ('page:ad_michigan_lead_organizer', S['l1']['address'], 'papers/ad_michigan_lead_organizer.html, picture papers/shots/ad_michigan_lead_organizer.png', 'paragraph "We exist because", its last two sentences; yellow ours')): f.write('\t'.join(['cut of the page: '+used[i][0], used[i][0], a, sf, pl])+'\n')
