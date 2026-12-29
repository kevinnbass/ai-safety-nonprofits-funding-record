"""Draws CARD.png and two previews: every mention of OpenAI, Anthropic and Claude on the pages of the UN panel's brief and of the paper behind it, two marked passages and two ties of the co-chair."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5000, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, BLUE = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2b4a6f'


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def need(ok, what):
    if not ok:
        raise ValueError(what)


@lru_cache(None)
def font(s, w=550, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))
    M = table('every_mention')
    count = {(x, k): sum(1 for r in M if r['text'] == x and r['name'] == k) for x in ('UN brief', 'paper by Lu and Bengio') for k in ('OpenAI', 'Anthropic', 'Claude')}
    need(list(count.values()) == [27, 0, 0, 12, 5, 3], 'the mentions')
    pw, ph, gap = 304, 393, 40

    def pages(y, text, file, n):
        for i in range(n):
            x, yy = L+(i % 10)*(pw+gap), y+(i//10)*(ph+36)
            p = Image.open(ROOT/f'images/pages/{file}_{i+1:02}.png').convert('RGB')
            im.paste(Image.blend(p, Image.new('RGB', p.size, '#ffffff'), .38), (x, yy))
            d.rectangle((x-2, yy-2, x+pw+1, yy+ph+1), outline='#bdb7a9', width=3)
            for r in M:
                if r['text'] == text and int(r['page']) == i+1:
                    cx = x+float(r['from the left, share of the page'])*pw
                    cy = yy+float(r['from the top, share of the page'])*ph
                    q = 10 if r['name'] == 'OpenAI' else 17
                    d.ellipse((cx-q-3, cy-q-3, cx+q+3, cy+q+3), fill='#ffffff')
                    d.ellipse((cx-q, cy-q, cx+q, cy+q), fill=BLUE if r['name'] == 'OpenAI' else RUST)
        return y+((n-1)//10+1)*(ph+36)-36

    def crop(x, y, name, wd):
        c = Image.open(ROOT/'images'/name).convert('RGB')
        c = c.resize((wd-44, round(c.height*(wd-44)/c.width)), Image.Resampling.LANCZOS)
        d.rectangle((x, y, x+wd, y+c.height+36), fill='#ffffff', outline=RULE, width=3)
        im.paste(c, (x+22, y+18))
        return y+c.height+36

    t(L, 190, 'A United Nations panel’s AI warning', 200, 600, serif=True, width=RR-L)
    t(L, 390, 'omits Anthropic. Its co-chair’s doesn’t.', 200, 600, RUST, serif=True, width=RR-L)
    t(L, 486, 'The UN’s scientific panel on AI warned of “Losing Human Control” on September 21, 2026. Its brief was adapted in part', 58, 450, SEC, width=RR-L)
    t(L, 556, 'from a paper of September 9 by two of the panel’s members, one of them its co-chair. Every dot is one mention.', 58, 450, SEC, width=RR-L)
    d.line((L, 604, RR, 604), fill=INK, width=4)
    y = 700
    n = t(L, y, 'The panel’s warning, 20 pages:', 70, 760)
    d.ellipse((L+n+40, y-44, L+n+80, y-4), fill=BLUE)
    n += 100+t(L+n+100, y, 'OpenAI 27 times', 70, 760, BLUE)
    d.ellipse((L+n+50, y-48, L+n+98, y), fill=RUST)
    t(L+n+118, y, 'Anthropic 0, its AI Claude 0', 70, 760, RUST)
    y = pages(y+44, 'UN brief', 'un_brief', 20)
    t(L, y+80, 'The note on page 7', 52, 700, SEC)
    y = crop(L+560, y+30, 'un_note_page_7.png', RR-L-560)
    y += 50
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 96
    n = t(L, y, 'The paper by Qinghua Lu and co-chair Yoshua Bengio:', 70, 760)
    d.ellipse((L+n+40, y-44, L+n+80, y-4), fill=BLUE)
    n += 100+t(L+n+100, y, 'OpenAI 12', 70, 760, BLUE)
    d.ellipse((L+n+50, y-48, L+n+98, y), fill=RUST)
    t(L+n+118, y, 'Anthropic 5, Claude 3', 70, 760, RUST)
    y1 = y
    y = pages(y+44, 'paper by Lu and Bengio', 'lu_bengio', 6)
    x = L+6*(pw+gap)+30
    t(x, y1+150, 'Three break-ins,', 118, 800, RUST, width=RR-x)
    t(x, y1+272, 'missing from the warning', 118, 800, RUST, width=RR-x)
    t(x, y1+350, 'Anthropic had reported them itself on July 30.', 52, 550, SEC, width=RR-x)
    t(x, y1+416, 'The paper has four cases, the warning only OpenAI’s.', 52, 550, SEC, width=RR-x)
    y = crop(L, y+34, 'paper_page_2.png', RR-L)
    t(L, y+60, 'The paper, page 2. The marks are ours.', 46, 500, SEC)
    y += 96
    d.line((L, y, RR, y), fill=INK, width=4)
    x2 = 2060
    t(L, y+92, 'Bengio’s nonprofit LawZero: 3 of the 5 first donors it named', 62, 760, width=x2-L-60)
    t(L, y+162, 'lead back to Anthropic’s first investors, May 2021', 62, 760, width=x2-L-60)
    for k, r in enumerate(table('lawzeros_first_donors')):
        yy = y+250+k*70
        on = r['in Anthropic’s first round of investors, May 28, 2021']
        yes = on != 'not among the named investors'
        if yes:
            d.ellipse((L, yy-36, L+36, yy), fill=RUST)
        t(L+56, yy, r['donor'], 50, 700 if yes else 500, INK if yes else MUTE)
        t(L+960, yy, on, 50, 600 if yes else 500, RUST if yes else MUTE, width=x2-L-960-50)
    t(x2, y+92, 'The panel drew on METR. Bengio advises METR', 62, 760, width=RR-x2)
    yy = crop(x2, y+134, 'un_metr_page_7.png', RR-x2)
    t(x2, yy+66, 'The panel’s warning, page 7', 46, 500, SEC)
    t(x2, yy+156, 'METR’s own page lists Yoshua Bengio', 54, 650, width=RR-x2)
    t(x2, yy+224, 'as “Advisor”. The warning doesn’t say so.', 54, 650, width=RR-x2)
    d.line((x2-40, y+40, x2-40, y+540), fill=RULE, width=4)
    y += 590
    d.line((L, y, RR, y), fill=INK, width=4)
    for k, s in enumerate(('No paper found says why the three break-ins aren’t in the warning. The panel’s report of July 1, 2026 names Anthropic, and the whole panel',
                           'agrees on a brief before it goes out. NVIDIA, the Gates Foundation and the governments of Canada and Germany back LawZero, too. Panel',
                           'members must disclose their interests to the UN. The warning says that it isn’t the view of the United Nations. Counted without web addresses.')):
        t(L, y+68+k*62, s, 50, 500, SEC, width=RR-L)
    t(L, y+266, 'Sources   UN scientific panel on AI, version 1 of the brief; arXiv 2609.10630; LawZero, June 3, 2025; Anthropic, May 28, 2021 and July 30, 2026; METR.', 44, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, int(y+312)))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
