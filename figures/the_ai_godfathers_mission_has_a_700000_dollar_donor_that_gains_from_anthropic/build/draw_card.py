"""Draws CARD.png and two previews: the gift for Geoffrey Hinton's mission, what the donor says about Anthropic, and 20 news reports that do not name the gift."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 4600, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, BLUE, GRAY, BAND = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#9a3e20', '#1d4e6b', '#b9b4a8', '#d9e6d8'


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

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None, an='s'):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 36, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+an)
        return d.textlength(s, font=font(size, w, serif))

    R, G = table('twenty_news_reports'), table('the_gift_in_the_papers')
    need((len(R), {r['names_the_gift'] for r in R}, G[0]['dollars']) == (20, {'no'}, '700000'), 'reports and gift')

    def crop(name, x, y, width):
        c = Image.open(ROOT/'build/crops'/name).convert('RGB')
        c = c.resize((width, round(c.height*width/c.width)), Image.Resampling.LANCZOS)
        im.paste(c, (x, y))
        return y+c.height
    t(L, 190, 'The AI godfather’s mission has a $700,000', 190, 600, serif=True, width=RR-L)
    t(L, 386, 'donor that gains from Anthropic.', 190, 600, RUST, serif=True, width=RR-L)
    t(L, 486, 'Geoffrey Hinton, the “Godfather of AI” and a Nobel laureate, warns that AI could end us. In January 2026 Hinton’s university announced a gift.', 58, 450, SEC, width=RR-L)
    d.line((L, 540, RR, 540), fill=INK, width=4)
    # the gift
    top, bottom = 650, 860
    d.polygon([(1220, top), (2060, top), (2150, (top+bottom)//2), (2060, bottom), (1220, bottom)], fill=BAND)
    t(1660, top+100, '$700,000', 104, 700, INK, 'm', serif=True)
    t(1660, top+168, 'for three years', 50, 560, SEC, 'm')
    t(L, 720, 'Good Ventures', 92, 700, INK, serif=True)
    t(L, 788, 'the foundation of Facebook co-founder', 50, 520, SEC)
    t(L, 850, 'Dustin Moskovitz and Cari Tuna', 50, 520, SEC)
    t(2200, 720, 'University of Toronto', 92, 700, INK, serif=True, width=RR-2200)
    t(2200, 788, '“Gift supports Geoffrey Hinton’s global AI safety mission”', 50, 560, INK, width=RR-2200)
    t(2200, 850, 'headline of January 16, 2026', 50, 520, SEC, width=RR-2200)
    y = 990
    t(L, y, 'Moskovitz on Anthropic and the new AI money', 56, 760, INK)
    yy = y+82
    for day, rows in (('Aug. 26, 2026', ('“GV is itself a beneficiary of that wave (via', 'Anthropic and a number of other investments).”')), ('March 30, 2026', ('“Our Anthropic shares are entirely in our', 'foundation - no personal benefit.”'))):
        t(L, yy, day, 46, 620, RUST)
        for k, line in enumerate(rows):
            t(L, yy+66+k*66, line, 56, 560, INK, width=1500)
        yy += 236
    t(1740, y, 'What the gift is for, in the university’s own words', 56, 760, INK, width=RR-1740)
    e = crop('the_gift.png', 1740, y+36, RR-1740)
    t(1740, e+90, 'What are the warnings for? Hinton, on the same page:', 56, 760, INK, width=RR-1740)
    e2 = crop('counter_pressure.png', 1740, e+126, RR-1740)
    y = max(yy, e2)+50
    d.line((L, y, RR, y), fill=RULE, width=3)
    # two days in September
    q = (L, 1240, 2420)
    for x, day, rows in zip(q, ('A professor in Toronto, same page', 'September 14, 2026', 'September 16, 2026'), (
            ('Hinton gave AI risks “a new level of public', 'visibility”. The professor works at Anthropic,', 'too, as “a member of” its “alignment team”.'),
            ('Hinton calls the warning of Anthropic’s chief', '“very sensible”, and says that a pause “may', 'decrease the value” of the company.'),
            ('Behind closed doors in Congress, invited by', 'Bernie Sanders. The time left to act: “Maybe a', 'year, but not much more than a year”.'))):
        t(x, y+84, day, 50, 760, RUST)
        for k, line in enumerate(rows):
            t(x, y+152+k*62, line, 48, 540, INK, width=1080)
    y += 340
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+100, '20 news reports quote the warnings. None names the gift.', 96, 700, INK, serif=True, width=RR-L)
    t(L, y+168, 'August to November 2026. The bar: how often Hinton’s name stands in the report.', 50, 500, SEC)
    short = {'NBC News via NBC New York': 'NBC News', 'HORIZONT Austria / APA': 'Horizont, Austria', 'PBS Firing Line via OPB': 'PBS, Firing Line', 'The San Francisco Standard, The Waggle': 'San Francisco Standard', 'International Business Times': 'Intl. Business Times'}
    months = {'08': 'Aug.', '09': 'Sept.', '10': 'Oct.', '11': 'Nov.'}
    y0 = y+262
    for i, r in enumerate(R):
        x = L if i < 10 else 1850
        yy = y0+(i % 10)*74
        d.line((x, yy+22, x+1650, yy+22), fill=RULE, width=2)
        t(x, yy, months[r['day'][5:7]]+' '+str(int(r['day'][8:])), 46, 560, SEC)
        t(x+190, yy, short.get(r['outlet'], r['outlet']), 50, 680, INK, width=620)
        n = int(r['hinton_in_the_text'])
        d.rectangle((x+840, yy-34, x+840+n*22, yy-4), fill=GRAY)
        t(x+840+n*22+16, yy, str(n), 42, 560, SEC)
        t(x+1650, yy, 'no word on the gift', 44, 660, RUST, 'r')
    y = y0+10*74-20
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+62, 'Hinton has warned since 2023, the award is of June 2025. The money goes to the university, which announced it. No paper found says that Hinton gets any of it.', 46, 500, SEC, width=RR-L)
    t(L, y+120, 'The 20 are saved reports with Hinton’s own warning, not the whole press. Five of them have only a line or two on Hinton.', 46, 500, SEC, width=RR-L)
    t(L, y+178, 'Sources   University of Toronto, Jan. 16, 2026; Open Philanthropy, June 2025; Moskovitz on Bluesky; ABC Australia; NBC News; the 20 reports are listed on the page.', 44, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, int(y+218)))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
