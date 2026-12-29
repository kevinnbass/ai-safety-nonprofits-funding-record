"""Draws CARD.png and two previews: what METR spent, had and raised beside the free AI of one investigation, to one scale, and three marked passages."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5000, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GRAY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#9a3e20', '#b9b4a8'


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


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
        need(size >= 32, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))
    S = [int(r['dollars']) for r in table('the_sums')]
    V = {r['part of a word']: int(r['times in the rule text, pages 145 to 153']) for r in table('words_in_the_rule')}
    need((S, V['comput'], V['token'], V['fees']) == ([13267251, 21381516, 71000000, 100000000], 0, 0, 2), 'the numbers')
    t(L, 195, 'Anthropic’s tester said it could pay.', 205, 600, serif=True, width=RR-L)
    t(L, 400, 'The bill: about $100 million.', 205, 600, RUST, serif=True, width=RR-L)
    t(L, 498, 'METR tests big AI models, and the companies give it their AI for free. In October 2026 it wrote that it could afford to pay', 58, 450, SEC, width=RR-L)
    t(L, 568, 'for that. One investigation at Anthropic, September 28 to December 11, shows what that would mean.', 58, 450, SEC, width=RR-L)
    d.line((L, 616, RR, 616), fill=INK, width=4)
    t(L, 712, 'METR’s money and the free AI, drawn to one scale', 66, 760, RUST)
    full, y = RR-L, 830
    rows = (('$13.3 million', 'spent in all of 2025', S[0], INK), ('$21.4 million', 'in net assets at the end of 2025', S[1], INK), ('About $71 million', 'raised in commitments, in six months to August 2026', S[2], INK), ('About $100 million', 'in free AI for one investigation, at public list prices', S[3], RUST))
    for big, small, v, c in rows:
        n = t(L, y, big, 88, 800, c)
        t(L+n+34, y, small, 56, 520, SEC, width=RR-L-n-34)
        d.rectangle((L, y+32, L+round(full*v/S[3]), y+116), fill=c)
        y += 246
    y -= 60
    d.line((L, y, RR, y), fill=INK, width=4)
    mid = 1800
    x2, low = mid+30, 0
    for x, wd, head, name in ((L, mid-L-60, 'October 14: “we can afford to pay”', 'metr_october_14.png'), (x2, RR-x2, 'December 22: “on the order of $100M”', 'metr_december_22.png')):
        t(x, y+96, head, 66, 760, RUST, width=wd)
        c = Image.open(ROOT/'images'/name).convert('RGB')
        c = c.resize((wd-4, round(c.height*(wd-4)/c.width)), Image.Resampling.LANCZOS)
        d.rectangle((x, y+130, x+wd, y+134+c.height), fill=RULE)
        im.paste(c, (x+2, y+132))
        low = max(low, y+134+c.height)
    d.line((mid-15, y+40, mid-15, low), fill=RULE, width=3)
    y = low+56
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+100, 'A stock exchange’s AI rule wants the tester’s fees published. Here:', 66, 760, RUST, width=1900)
    c = Image.open(ROOT/'images/rule_page_152.png').convert('RGB')
    wd = 1900
    c = c.resize((wd-4, round(c.height*(wd-4)/c.width)), Image.Resampling.LANCZOS)
    d.rectangle((L, y+134, L+wd, y+138+c.height), fill=RULE)
    im.paste(c, (L+2, y+136))
    t(L, y+138+c.height+64, 'Proposed Rule 14.430, page 152 of the filing with the SEC', 46, 500, SEC)
    t(L+wd+90, y+330, '$0', 330, 800, INK)
    x = L+wd+90+560
    t(x, y+200, 'METR took no payment.', 54, 700, width=RR-x)
    t(x, y+276, 'The company would publish “the core', 52, 500, SEC, width=RR-x)
    t(x, y+342, 'terms”, too. The rule’s nine pages', 52, 500, SEC, width=RR-x)
    t(x, y+408, 'have no word on free computing.', 52, 500, SEC, width=RR-x)
    y += 138+c.height+110
    d.line((L, y, RR, y), fill=INK, width=4)
    for k, line in enumerate(('METR published the $100M itself. A list price isn’t what it cost Anthropic. METR takes no money from AI companies.',
                              'The rule is a proposal, and METR’s work wasn’t done under it. No paper found says that free AI changed a finding.')):
        t(L, y+66+k*62, line, 50, 500, SEC, width=RR-L)
    t(L, y+204, 'Sources   METR, Aug. 14, Oct. 14 and Dec. 22, 2026; METR’s Form 990 for 2025; Long-Term Stock Exchange, filing SR-LTSE-2026-33. The marks are ours.', 44, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, int(y+250)))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
