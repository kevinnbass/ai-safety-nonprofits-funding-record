"""Draws CARD.png from tables/WHOLE.tsv, with CARD_1000.png and CARD_390.png.  python3 -B build/draw_card.py [OUT_FOLDER]
One square a person: everyone from outside government at the 37 hearings, in two blocks, the warnings filled."""
import csv, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.dont_write_bytecode = True
O = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(O/'build'))
from people import people
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else O
W, L, R = 3000, 110, 2890
PAPER, INK, SEC, RULE, RUST, PALE, GRAY = '#faf9f5', '#141413', '#4a4843', '#cfc9bb', '#9a3e20', '#dd9a80', '#dcd7ca'
SQ, GAP, COLS, TALL = 100, 16, 11, 1280
QUOTES = [('\u201closs of control of superhuman AIs\u201d', 'Yoshua Bengio, Mila'),
          ('\u201cbioweapons for which we don\u2019t have reliable defenses\u201d', 'Jason Matheny, RAND')]


def font(n, w, serif=False):
    f = ImageFont.truetype(str(O/'build'/'fonts'/('newsreader.woff2' if serif else 'inter.woff2')), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def draw():
    P = people(O/'tables'/'WHOLE.tsv')
    blocks = {}
    for g in ('tie', 'no tie'):
        ps = [p for p in P.values() if p['group'] == g]
        blocks[g] = (sum(p['clear'] for p in ps), sum(p['warned'] and not p['clear'] for p in ps), len(ps))
    a, b = blocks['tie'], blocks['no tie']
    im = Image.new('RGB', (W, 3700), PAPER)
    g = ImageDraw.Draw(im)

    def t(x, y, s, f, c=INK, right=R):
        assert x+f.getlength(s) <= right+2, ('too wide', s, x+f.getlength(s))
        g.text((x, y), s, font=f, fill=c, anchor='ls')
        return x+f.getlength(s)

    def wrap(x, y, s, f, lead, c, right):
        row = ''
        for w in s.split():
            if row and x+f.getlength(row+' '+w) > right:
                t(x, y, row, f, c)
                y, row = y+lead, w
            else:
                row = (row+' '+w).strip()
        t(x, y, row, f, c)
        return y

    y = 230
    f = font(172, 650, True)
    t(L, y, 'AI catastrophe warnings:', f)
    y += 180
    x = t(L, y, f'{a[0]+a[1]} of {a[2]}', f, RUST)
    t(x, y, ' donor-tied witnesses,', f)
    y += 180
    t(L, y, f'{b[0]+b[1]} of {b[2]} others', f)
    y += 112
    t(L, y, 'Everyone from outside government at Congress\u2019s 37 AI hearings of 2023. One square, one person.', font(58, 520), SEC)
    y += 150
    X2 = R-COLS*SQ-(COLS-1)*GAP
    h, big = font(62, 620), font(150, 650, True)
    for x, s, k, right in ((L, ['From Anthropic, or from a place that one', 'AI safety donor had funded'], a, X2-90), (X2, ['Everyone without that tie', ''], b, R)):
        t(x, y, s[0], h, right=right)
        t(x, y+78, s[1], h, right=right)
    y += 130
    top = y
    for x, k, n in ((L, a, 4), (X2, b, COLS)):
        for i in range(k[2]):
            c = RUST if i < k[0] else PALE if i < k[0]+k[1] else GRAY
            sx, sy = x+(i % n)*(SQ+GAP), top+(i//n)*(SQ+GAP)
            g.rectangle((sx, sy, sx+SQ, sy+SQ), fill=c)
    q = L+4*SQ+3*GAP+70
    for i, (c, s1, s2) in enumerate(((RUST, 'a clear warning', f'{a[0]} here, {b[0]} there'), (PALE, 'a warning that could', 'be read as milder'), (GRAY, 'no such warning', ''))):
        yy = top+i*176
        g.rectangle((q, yy, q+70, yy+70), fill=c)
        t(q+100, yy+54, s1, font(60, 600), right=X2-60)
        t(q+100, yy+122, s2, font(56, 500), SEC, right=X2-60)
    y = top+5*(SQ+GAP)+150
    for s, who in QUOTES:
        y = wrap(L, y, s, font(92, 480, True), 104, INK, X2-110)
        y += 78
        t(L, y, who, font(58, 560), SEC)
        y += 150
    y = max(y-150, top+TALL)+110
    g.line((L, y-64, R, y-64), fill=RULE, width=4)
    for s in ('The donor is Open Philanthropy, now Coefficient Giving, launched by an early investor in Anthropic. The money went to',
              'the employers, and nothing here shows that it changed what anyone said. Two AI readers who hadn\u2019t been told about the',
              'money marked 141 of the 144 appearances. With every doubtful line counted, it\u2019s 11 of 17 and 10 of 101. Left out: Sam',
              'Altman of OpenAI and one more person, whose ties are unclear, and government officials.'):
        t(L, y, s, font(47, 500), SEC)
        y += 64
    return im.crop((0, 0, W, y+30))


if __name__ == '__main__':
    im = draw()
    im.save(OUT/'CARD.png')
    for w in (390, 1000):
        im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS).save(OUT/f'CARD_{w}.png')
    print('ok', im.size)
