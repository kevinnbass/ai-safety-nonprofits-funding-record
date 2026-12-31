"""draw_card.py : draws CARD.png and its two small copies from tables/the_82_reports.tsv and the print of page 92 (build/crops). The words of the report are its own print, broken into new lines."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
W, L, R = 3000, 110, 2890
PAPER, INK, SEC, RULE, RUST, YELLOW = '#faf9f5', '#141413', '#4a4843', '#cfc9bb', '#9a3e20', '#ffe27a'


@lru_cache(None)
def font(n, w, serif=False):
    f = ImageFont.truetype(str(HERE/'fonts'/('newsreader.woff2' if serif else 'inter.woff2')), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def rows(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def both(r):
    return r['asks_for_more_ai_safety'] == r['second_reader_asks_for_more'] == 'yes'


def cuts(r):
    return r['asks_to_end_or_cut_an_ai_safety_rule_test_or_office'], r['second_reader_asks_to_end_or_cut']


def cut(s, f, width):
    if f.getlength(s) <= width:
        return s
    while f.getlength(s+'\u2026') > width:
        s = s[:-1]
    return s.rstrip(' ,:;(')+'\u2026'


def draw():
    T = rows(ROOT/'tables/the_82_reports.tsv')
    more = [r for r in T if both(r)]
    less = sum('yes' in cuts(r) for r in T)
    open_ = sum('unclear' in cuts(r) for r in T)
    im = Image.new('RGB', (W, 3900), PAPER)
    g = ImageDraw.Draw(im)
    f = font(164, 650, True)
    y = 225
    g.text((L, y), f'{len(T)} AI policy papers: {len(more)} want', font=f, fill=INK, anchor='ls')
    y += 196
    a = 'more safety, '
    g.text((L, y), a, font=f, fill=INK, anchor='ls')
    g.text((L+f.getlength(a), y), 'none clearly wants cuts', font=f, fill=RUST, anchor='ls')
    y += 105
    g.text((L, y), 'One of them, from the think tanks Carnegie and GovAI, November 2026:', font=font(68, 520), fill=SEC, anchor='ls')
    y += 50
    print_ = Image.open(HERE/'crops/carnegie_page_92.png').convert('RGB')
    k, lead, space = 0.99, 172, 36
    lines, row, x = [], [], 0
    for w in rows(HERE/'crops/words.tsv'):
        box = [int(w[c]) for c in ('left', 'top', 'right', 'bottom')]
        n = round((box[2]-box[0])*k)
        if row and x+space+n > R-L-130:
            lines.append(row)
            row, x = [], 0
        x += space if row else 0
        row.append((x, n, box, w['marked'] == 'yes'))
        x += n
    lines.append(row)
    top = y
    g.rectangle((L, top, R, top+lead*len(lines)+66), fill='white', outline=RULE, width=4)
    y += 36
    for row in lines:
        on = [c for c in row if c[3]]
        if on:
            g.rectangle((L+65+on[0][0]-12, y+8, L+65+on[-1][0]+on[-1][1]+12, y+lead-10), fill=YELLOW)
        for x, n, box, _ in row:
            b = (max(0, box[0]-4), box[1], min(print_.width, box[2]+4), min(print_.height, box[3]))
            p = print_.crop(b)
            p = p.resize((round(p.width*k), round(p.height*k)), Image.Resampling.LANCZOS)
            at = (L+65+x-4, y)
            here = im.crop((at[0], at[1], at[0]+p.width, at[1]+p.height))
            im.paste(ImageChops.multiply(here, p), at)
        y += lead
    y = top+lead*len(lines)+66+60
    # the wall: every title, by group; yellow asks for more by both readers; (?) is unclear on cuts to at least one
    items = []
    for name in dict.fromkeys(r['group'] for r in T):
        own = [r for r in T if r['group'] == name]
        items.append(('head', name.split(', with')[0], len(own)))
        items += [('title', r['title'], r) for r in own]
    cols, gap, step = 3, 44, 46
    wide = (R-L-gap*(cols-1))//cols
    per = -(-len(items)//cols)
    hf, tf = font(34, 720), font(33, 460)
    c = n = 0
    for i, it in enumerate(items):
        if n >= per or (n == per-1 and it[0] == 'head'):
            c, n = c+1, 0
        x0, y0 = L+c*(wide+gap), y+n*step
        if it[0] == 'head':
            g.text((x0+8, y0+35), cut(it[1], hf, wide-16), font=hf, fill=RUST, anchor='ls')
        else:
            r = it[2]
            if both(r):
                g.rectangle((x0, y0+1, x0+wide, y0+step-3), fill=YELLOW)
            q = '  (?)' if 'unclear' in cuts(r) else ''
            g.text((x0+8, y0+34), cut(it[1], tf, wide-16-tf.getlength(q))+q, font=tf, fill=INK, anchor='ls')
        n += 1
    y += (per+1)*step+20
    big, mid = font(250, 650, True), font(100, 600)
    nw = max(big.getlength(str(len(more))), big.getlength(str(less)))
    for num, a, b, col in ((str(len(more)), 'ask for more money, staff, offices', 'or outside checks', YELLOW), (str(less), 'ask to end or cut an AI safety rule,', f'test or office. Unclear: {open_}.', None)):
        if col:
            g.rectangle((L, y+10, L+nw+60, y+236), fill=col)
        g.text((L+30+nw/2, y+212), num, font=big, fill=INK if col else RUST, anchor='ms')
        g.text((L+nw+110, y+103), a, font=mid, fill=INK, anchor='ls')
        g.text((L+nw+110, y+219), b, font=mid, fill=INK, anchor='ls')
        y += 262
    y += 36
    for s in ('Up to ten of the newest policy papers of each of nine groups, marked by two readers, each alone. Yellow: both say so.',
              '(?): unclear on cuts to at least one of them. The sentence is the print of page 92, its lines broken anew.'):
        g.text((L, y), s, font=font(48, 500), fill=SEC, anchor='ls')
        y += 63
    return im.crop((0, 0, W, y+20))


def copies(im):
    yield 'CARD.png', im
    for w in (1000, 390):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__':
    for n, p in copies(draw()):
        p.save(ROOT/n)
        print(n, p.size)
