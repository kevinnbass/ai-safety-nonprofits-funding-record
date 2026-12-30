"""Draws CARD.png and three previews: three values of the formula, the paragraph they come from, and the scores of ten channels' viewers."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST = '#faf9f5', '#141413', '#4a4843', '#6d6961', '#d8d2c4', '#b23a14'
NAMES = {'Robert Miles AI Safety': 'Robert Miles', 'FLI podcast': 'Future of Life Institute podcast', 'AI In Context': 'AI in Context', 'Michael Trazzi (TikTok)': 'Michael Trazzi, on TikTok'}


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

    words = ' '.join(r['exact words'] for r in table('quotations'))
    need(all(s in words for s in ('default audience is set to 1 ', 'a value of 0 for someone who is about to die alone', 'as high as 1,000,000,000 for an audience of just the President')), 'the three values')
    bars = [(NAMES.get(r['channel'], r['channel']), int(r['audience score, post of Sept. 12, 2025'])) for r in table('audience_scores') if r['audience score, post of Sept. 12, 2025'].isdigit()]
    need(len(bars) == 10, 'ten channels')

    t(L, 262, 'To this AI safety funder,', 290, 600, serif=True, width=RR-L)
    t(L, 540, 'the average viewer is a 1', 290, 600, RUST, serif=True, width=RR-L)
    t(L, 684, 'Manifund pays for videos on the dangers of AI. In September 2025 it published a formula that scores the viewers.', 62, 450, SEC, width=RR-L)
    d.line((L, 734, RR, 734), fill=INK, width=4)
    # three values in one row
    for x, n, size, col, a, b in ((L, '0', 300, INK, 'somebody who dies alone', 'right after the video'), (960, '1', 300, INK, 'the average', 'person'), (1470, '1,000,000,000', 375, RUST, 'up to this much for an audience of', 'just the President of the United States')):
        t(x, 1022, n, size, 600, col, serif=True, width=RR-x)
        t(x, 1132, a, 64, 600, INK)
        t(x, 1208, b, 64, 600, INK)
    y = 1256
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+92, '1  The formula, cut out of the post', 74, 780)
    y += 128
    with Image.open(ROOT/'build/crops/formula.png') as z:
        z = z.convert('RGB')
        k = (RR-L-60)/z.width
        z = z.resize((round(z.width*k), round(z.height*k)), Image.Resampling.LANCZOS)
    d.rectangle((L, y, RR, y+z.height+36), fill='#bdb6a6')
    d.rectangle((L+3, y+3, RR-3, y+z.height+33), fill=z.getpixel((2, 2)))
    im.paste(z, (L+30, y+18))
    y += z.height+36+44
    z = t(L, y+76, '2  The viewers of ten channels, scored with it', 74, 780)
    t(L+z+40, y+76, '1 is the average person on Earth', 58, 450, SEC)
    y += 104
    x0, step, unit = 1190, 83, 176
    for i, (n, v) in enumerate(bars):
        m = y+i*step+step//2
        t(L, m+21, n, 60, 560, width=x0-L-40)
        d.rectangle((x0, m-33, x0+v*unit, m+33), fill=RUST)
        t(x0+v*unit+22, m+26, str(v), 74, 780)
    # right, beside the short bars
    q, yy = 2330, y+3*step+20
    d.line((q, yy, q, y+10*step-10), fill=RULE, width=5)
    q += 44
    t(q, yy+58, 'The message gets a number, too', 64, 780, width=RR-q)
    for s, e in (('1', ('“this is the message I most', 'want to get across to', 'the viewers”')), ('−1', ('“the exact opposite”,', 'for example “accelerate AI', 'as fast as possible”'))):
        yy += 112 if s == '1' else 236
        t(q+160, yy+62, s, 130, 600, INK, 'r', serif=True)
        for j, z1 in enumerate(e):
            t(q+215, yy+30+j*72+(20 if len(e) == 1 else 0), z1, 62, 480, serif=True, width=RR-q-215)
    y += 10*step+26
    d.line((L, y, RR, y), fill=RULE, width=4)
    z = t(L, y+86, '3  Below zero', 74, 780)
    t(L+z+40, y+86, 'The author adds: “though I’d suggest ignoring that”.', 58, 450, SEC)
    t(L, y+176, '“we’d pay for a person who was about to watch the video', 78, 520, serif=True, width=RR-L)
    t(L, y+264, 'to have their internet shut down and the video not load”', 78, 520, RUST, serif=True, width=RR-L)
    y += 300
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, col in (('The author calls it a first attempt. No document I have shows that a grant was decided by it. Two creators wrote that their numbers were wrong.', SEC),
                   ('In the table that’s online today every audience stands at 1. The score is for influence, not for the worth of a person.', SEC),
                   ('Frame, the fellowship for video creators that followed, says that its funders have no influence on the videos.', SEC),
                   ('Source: Manifund, “How cost-effective are AI safety YouTubers?”, Sept. 12, 2025. Scores from the table in the post. The marks are ours.', MUTE)):
        y += 68
        t(L, y, s, 52, 450, col, width=RR-L)
    return im.crop((0, 0, W, int(y+52)))


def pictures():
    p = draw()
    need(p.height <= 1.25*W, 'too tall')
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
