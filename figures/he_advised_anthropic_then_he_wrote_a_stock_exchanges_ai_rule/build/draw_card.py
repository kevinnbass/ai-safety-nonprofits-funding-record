"""Draws CARD.png and two previews: the 153 pages of an exchange's filing for an AI safety rule, those with Anthropic marked, and four marked passages on its author."""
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
    R = table('pages_of_the_filing')
    on = [int(r['page']) for r in R if int(r['Anthropic'])]
    need((len(R), len(on), sum(int(r['Eric Ries']) for r in R)) == (153, 9, 0), 'the pages')
    t(L, 190, 'He advised Anthropic.', 200, 600, serif=True, width=RR-L)
    t(L, 390, 'Then he wrote a stock exchange’s AI rule.', 200, 600, RUST, serif=True, width=RR-L)
    t(L, 488, 'Eric Ries founded the Long-Term Stock Exchange. In November 2026 it asked the SEC to approve listing standards for AI safety:', 58, 450, SEC, width=RR-L)
    t(L, 558, 'a company that joins publishes its safety policies, and an outside evaluator examines it every year.', 58, 450, SEC, width=RR-L)
    d.line((L, 606, RR, 606), fill=INK, width=4)
    t(L, 704, 'All 153 pages of the filing', 66, 760, RUST)
    cols, x0, y0, w, h, gap = 17, L, 750, 108, 122, 14
    for r in R:
        k = int(r['page'])-1
        x, y = x0+(k % cols)*(w+gap), y0+(k//cols)*(h+gap)
        hit = k+1 in on
        d.rectangle((x, y, x+w, y+h), fill=RUST if hit else '#e6e1d5')
        t(x+w/2, y+h/2+16, str(k+1), 46 if hit else 36, 760 if hit else 450, '#ffffff' if hit else MUTE, 'm')
    x2, wide = x0+cols*(w+gap)+60, RR-x0-cols*(w+gap)-60
    t(x2, 880, '9 pages', 150, 800, RUST, width=wide)
    t(x2, 962, 'have Anthropic on them.', 62, 620, width=wide)
    t(x2, 1040, 'The proposal is printed twice in it,', 52, 500, SEC, width=wide)
    t(x2, 1106, 'and Anthropic’s trust is the example.', 52, 500, SEC, width=wide)
    d.line((x2, 1180, RR, 1180), fill=RULE, width=4)
    t(x2, 1350, '0 pages', 150, 800, INK, width=wide)
    t(x2, 1432, 'have Eric Ries on them.', 62, 620, width=wide)
    t(x2, 1510, 'Ries wrote the proposal and had', 52, 500, SEC, width=wide)
    t(x2, 1576, 'helped Anthropic set up that trust.', 52, 500, SEC, width=wide)
    t(x2, 1700, 'On December 15 the exchange’s head said', 48, 500, SEC, width=wide)
    t(x2, 1762, 'that Ries “has advised numerous companies”.', 48, 500, SEC, width=wide)
    t(x2, 1824, 'Anthropic’s name didn’t come up.', 48, 700, INK, width=wide)
    y = y0+9*(h+gap)+30
    d.line((L, y, RR, y), fill=INK, width=4)
    mid = 1800
    x2 = mid+30
    cells = (((L, mid-L-60, 'The filing, page 7: the example', 'filing_page_7.png'), (x2, RR-x2, 'Ries, April 2026: “I helped Anthropic”', 'ries_april_27.png')),
             ((L, mid-L-60, 'Who wrote the rule', 'ai_disclosures_project_december_23.png'), (x2, RR-x2, 'Ries also backs a fund for AI safety startups', 'juniper_december_29.png')))
    under = {'ai_disclosures_project_december_23.png': 'A group that gave input, December 23, 2026',
             'juniper_december_29.png': 'Juniper Ventures: board seat at Apollo Research, an AI tester'}
    for pair in cells:
        top, low = y, 0
        for x, wd, head, name in pair:
            t(x, y+96, head, 66, 760, RUST, width=wd)
            c = Image.open(ROOT/'images'/name).convert('RGB')
            c = c.resize((wd-4, round(c.height*(wd-4)/c.width)), Image.Resampling.LANCZOS)
            d.rectangle((x, y+130, x+wd, y+134+c.height), fill=RULE)
            im.paste(c, (x+2, y+132))
            if name in under:
                t(x, y+134+c.height+62, under[name], 46, 500, SEC, width=wd)
            low = max(low, y+134+c.height)
        d.line((mid-15, top+40, mid-15, low), fill=RULE, width=3)
        y = low+20
    y += 80
    d.line((L, y, RR, y), fill=INK, width=4)
    for k, line in enumerate(('Joining is voluntary, and the SEC hasn’t decided. Ries speaks of the work for Anthropic in public and calls it “a bit part”.',
                              'The filing also says that such trusts can be changed. No paper found says that Anthropic or Apollo had a hand in the rule, or that Ries owns Anthropic shares.')):
        t(L, y+66+k*62, line, 50, 500, SEC, width=RR-L)
    t(L, y+204, 'Sources   Filing SR-LTSE-2026-33, a page counts when the name stands in its text; Eric Ries on LinkedIn; AI Disclosures Project; Juniper Ventures; Traders Magazine. The marks are ours.', 44, 450, MUTE, width=RR-L)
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
