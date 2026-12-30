"""Draws out/2_PICTURE_1.png from tables/pairs.json (our words, where each passage begins and ends, what is yellow) and papers/page_*.png (the page itself).
The crops, the marks and the whitening of neighbors come from the lab's draw.py. Nothing on the card is typed in here."""
import csv, json, sys
from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, 'lab')
import draw as D
from PIL import Image, ImageDraw
R = Path(__file__).resolve().parent.parent
W, M, BAR = 3000, 110, 34                     # width, margin, room for the line beside a piece of the page
LET = 70                                      # height of the page's letters on the card: 9 px on a phone of 390
def cut(row, P):
    ws = [(D.norm(w[0]), *w[1:]) for w in P['words'][row['page']]]
    return D.cut(R, None, row, Image.open(R / f"papers/page_{row['page']}.png").convert('RGB'), ws)
def draw():
    T = json.loads((R / 'tables/pairs.json').read_text()); P = json.loads((R / 'papers/page_words.json').read_text()); E = []; X = M + BAR; CW = W - M - X
    im = Image.new('RGB', (W, 6000), D.PAPER); d = ImageDraw.Draw(im); y = 64
    def put(role, t, f, x, fill, width, lh, src='ours'):
        nonlocal y
        E.append([role, t, f.size, src])
        for l in D.lines(t, f, width): d.text((x, y), l, font=f, fill=fill); y += round(f.size * lh)
    put('kicker', T['kicker'], D.inter(70, 600), M, D.MUTED, W - 2 * M, 1.3); y += 22
    for t, c in T['title']: put('title', t, D.serif(174, 680), M, D.INK if c == 'ink' else D.ACCT, W - 2 * M, 1.0)
    y += 26; put('under', T['under'], D.inter(70, 500), M, D.INK2, W - 2 * M, 1.3); y += 20; info = []
    for r in T['rows']:
        d.rectangle([M, y, W - M, y + 3], fill=D.LINE); y += 26; c = cut(r, P); k = LET / (P['font_px'] * P['scale']); pic = c['im'].resize((round(c['im'].width * k), round(c['im'].height * k)), Image.LANCZOS)
        if pic.width > CW: raise D.Bad(f"{r['page']}: {pic.width} wide, room {CW}")
        put('babysitter', r['left'], D.serif(92, 640), M, D.ACCT, W - 2 * M, 1.12); y += 8
        d.rectangle([M, y + 8, M + 7, y + pic.height - 8], fill=D.MUTED); im.paste(pic, (X, y)); y += pic.height + 24; info.append(c)
        E.append(['on the page', c['seen'], LET, r['page']]); E.extend(['yellow', m, LET, r['page']] for m in r['mark'])
    d.rectangle([M, y, W - M, y + 3], fill=D.LINE); y += 24
    for t in T['foot']: put('foot', t, D.inter(70, 400), M, D.MUTED, W - 2 * M, 1.3); y += 4
    y += 40
    return im.crop((0, 0, W, y)), E, info
if __name__ == '__main__':
    im, E, info = draw(); im.save(R / 'out/2_PICTURE_1.png'); print(im.size, round(im.height / W, 3))
    for i in info: print('whole', i['whole'], 'shaved', i['shaved'], i['seen'][:70])
    for w in (390, 1000): im.resize((w, round(im.height * w / W)), Image.LANCZOS).save(R / f'out/look_{w}.png')
    (R / 'build/elements_drawn.json').write_text(json.dumps(E, ensure_ascii=False, indent=1))
