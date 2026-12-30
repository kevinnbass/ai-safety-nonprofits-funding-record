"""python3 -IB build/draw_card.py OUT.png : six bars to scale, from tables/the_eight_groups.tsv (police or prisons only)"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT = '#faf9f5', '#141413', '#4a4843', '#6b675f', '#e1dcd0', '#c96442', '#9a3e20'
KICK = "OPEN PHILANTHROPY, MOSKOVITZ'S CHARITY, NOW COEFFICIENT GIVING: AWARDS, 2016 TO 2021"
W, M = 3000, 110
L = [x.split('\t') for x in (O/'tables/the_eight_groups.tsv').read_text().strip().split('\n')]
G = [dict(zip(L[0], r)) for r in L[1:] if r[1] == 'police or prisons']
v = lambda r: int(r['dollars'].strip('$').replace(',', ''))
assert len(G) == 6 and sum(map(v, G)) == 12688000
SAY = {'National': ('National Council, for women in and out of prison', '“We are abolitionists. Prison reform isn’t our thing.”'),
 'Dignity': ('Dignity and Power Now', '“the movement to end systems of policing, prisons, and punishment,|and to build something better in their place”'),
 'Community': ('Community Justice Exchange', '“a world without prisons, policing, prosecution”'),
 'Project': ('Project NIA, words of its founder Mariame Kaba', '“abolish institutions and practices of policing”'),
 'Grassroots': ('Grassroots Leadership', '“Our calls to abolish modern-day policing”'),
 'HEARD': ('HEARD, for deaf and disabled prisoners', '“We believe that prisons should be abolished”')}
def font(name, size, weight):
    f = ImageFont.truetype(str(O/'build/fonts'/name), size); a = []
    for q in f.get_variation_axes():
        n = q['name'].decode() if isinstance(q['name'], bytes) else q['name']
        a.append(weight if 'eight' in n else min(max(size, q['minimum']), q['maximum']))
    f.set_variation_by_axes(a); return f
serif = lambda s, w=640: font('newsreader.woff2', s, w)
sans = lambda s, w=600: font('inter.woff2', s, w)
im = Image.new('RGB', (W, 4200), PAPER); D = ImageDraw.Draw(im)
def para(y, t, f, fill, lh):
    cur = ''
    for z in t.split():
        k = (cur + ' ' + z).strip()
        if D.textlength(k, font=f) > W - 2*M: D.text((M, y), cur, font=f, fill=fill); y += lh; cur = z
        else: cur = k
    D.text((M, y), cur, font=f, fill=fill); return y + lh
D.text((M, 84), KICK, font=sans(52), fill=MUT)
assert D.textlength(KICK, font=sans(52)) <= W-2*M
D.line((M, 176, W-M, 176), fill=HAIR, width=4)
y = 210
for t, c in (('$12.7 million to six groups of', INK), ('police or prison abolitionists', ACCT)):
    D.text((M, y), t, font=serif(168), fill=c); assert D.textlength(t, font=serif(168)) <= W-2*M; y += 186
y += 60
full = W - 2*M; top = v(G[0]); ends = {}
for r in G:
    name, q = SAY[r['group'].split()[0]]; d = v(r)
    amt = f'${d/1e6:.2f}'.rstrip('0').rstrip('.') + ' million' if d >= 1e6 else f'${d:,}'
    if d == 2832000: amt = '$2.8 million'
    D.line((M, y, W-M, y), fill=HAIR, width=4)
    D.text((M, y+34), name, font=sans(62), fill=INK)
    w = D.textlength(amt, font=serif(104)); D.text((W-M-w, y+24), amt, font=serif(104), fill=ACCT)
    b = full*d/top; ends[name] = b/d
    D.rounded_rectangle((M, y+136, M+b, y+184), radius=10, fill=ACC, corners=(False, True, True, False))
    for z in q.split('|'):
        D.text((M, y+212), z, font=serif(80, 500), fill=SEC); assert D.textlength(z, font=serif(80, 500)) <= full; y += 96
    y -= 96
    y += 350
assert max(ends.values())/min(ends.values()) < 1.000001
y += 6; D.line((M, y, W-M, y), fill=INK, width=5)
y = para(y+26, "The awards were for criminal justice reform. No award page says that the money was for abolishing the police. Two of the quotations are from 2022, the other four pages have no date and were read on December 28, 2026. The program left the donor in 2021. An award is not a payment.", sans(44, 450), MUT, 58)
y = para(y+10, "Sources: Coefficient Giving's archive of its old award pages, 24 awards; the groups' websites; Mariame Kaba and Andrea J. Ritchie in The Nation, September 2, 2022.", sans(44), SEC, 58)
im = im.crop((0, 0, W, round(y)+50)); im.save(sys.argv[1]); print(im.size, round(im.size[1]/W, 3))
im.resize((390, round(390*im.size[1]/W)), Image.LANCZOS).save('/tmp/card390.png'); im.resize((1500, im.size[1]//2), Image.LANCZOS).save('/tmp/card1500.png')
