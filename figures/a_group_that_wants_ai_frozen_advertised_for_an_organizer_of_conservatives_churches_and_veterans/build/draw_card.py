"""Draws CARD.png and three previews: two sentences cut out of a job ad, the six states the group works on most, and what it tells Iowa."""
import csv
import json
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, PALE, LAND = '#faf9f5', '#141413', '#4a4843', '#6f6b62', '#e1dcd0', '#b23a14', '#e3a98f', '#e4dfd3'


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
    Q = {r['key']: r['exact words'] for r in table('quotations')}

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 44, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def crop(name, x, y, width, pad=30):
        with Image.open(ROOT/'build/crops'/(name+'.png')) as z:
            z = z.convert('RGB')
            k = (width-2*pad)/z.width
            z = z.resize((round(z.width*k), round(z.height*k)), Image.Resampling.LANCZOS)
        h = z.height+2*pad-8
        d.rectangle((x, y, x+width, y+h), fill='#bdb6a6')
        d.rectangle((x+3, y+3, x+width-3, y+h-3), fill=z.getpixel((2, 2)))
        im.paste(z, (x+pad, y+pad-4))
        return y+h

    pay = Q['pay'].removeprefix('Salary range: ').rstrip('.').replace('–', ' to ')
    need(Q['sc_pay'] == Q['pay'], 'the same pay in both ads')
    size = 206
    while d.textlength('They want new AI frozen. First they need', font=font(size, 600, True)) > RR-L:
        size -= 1
    t(L, 210, 'They want new AI frozen. First they need', size, 600, serif=True, width=RR-L)
    t(L, 424, 'conservatives, churches and veterans.', size, 600, RUST, serif=True, width=RR-L)
    d.line((L, 492, RR, 492), fill=INK, width=4)
    n = t(L, 668, pay, 190, 650, serif=True)
    t(L+n+50, 590, 'a year for a State Organizer at Humans in Control,', 62, 600, width=RR-L-n-50)
    t(L+n+50, 668, 'in New Hampshire or Iowa. Advertised in June 2026.', 62, 600, width=RR-L-n-50)
    t(L, 800, '1  Whom they wanted, cut out of the ad', 66, 780)
    y = crop('who', L, 836, RR-L)
    t(L, y+92, 'And who was there already', 66, 780)
    y = crop('nobody', L, y+126, RR-L)+50
    d.line((L, y, RR, y), fill=INK, width=4)

    # the map
    x2, w1, top = 1860, 1640, y
    S = table('six_states')
    need(all(r['state'] in Q['six'] for r in S) and len(S) == 6, 'six states')
    t(L, y+92, '2  Its “sharpest focus”: six states', 66, 780, width=w1)
    need('sharpest focus' in Q['six'] and 'even modest organizing can get outsized attention' in Q['modest'], 'words of the map')
    t(L, y+166, 'In early-primary states, it says,', 54, 500, SEC, width=w1)
    t(L, y+234, '“even modest organizing can get outsized attention”.', 54, 650, INK, width=w1)
    G = json.loads((ROOT/'build/states.json').read_text())
    P = [p for R in G.values() for r in R for p in r]
    x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
    k = 1560/(x1-x0)
    my = y+330
    z = 3
    big = Image.new('RGB', (1640*z, round((y1-y0)*k+20)*z), PAPER)
    g = ImageDraw.Draw(big)
    col = {r['state']: RUST if r['ad of its own for a state organizer'] else PALE for r in S}

    def at(p, q=1):
        return ((p[0]-x0)*k+4)*q, ((y1-p[1])*k+4)*q
    for name in sorted(G, key=lambda n: n in col):
        for r in G[name]:
            pts = [at(p, z) for p in r]
            g.polygon(pts, fill=col.get(name, LAND))
            g.line(pts+[pts[0]], fill=PAPER, width=3*z, joint='curve')
    im.paste(big.resize((big.width//z, big.height//z), Image.Resampling.LANCZOS), (L, my))

    def mid(name):
        r = max(G[name], key=len)
        q = [at(p) for p in r]
        return L+(min(p[0] for p in q)+max(p[0] for p in q))/2, my+(min(p[1] for p in q)+max(p[1] for p in q))/2
    a, b = mid('Iowa')
    t(a, b+16, 'Iowa', 50, 750, '#ffffff', 'm')
    a, b = mid('Nevada')
    t(a-2, b-58, 'Nevada', 46, 700, INK, 'm')
    a, b = mid('New Hampshire')
    d.line((a-6, b-10, a-110, my+22), fill=INK, width=4)
    t(a-60, my+4, 'New Hampshire', 50, 750, RUST, 'r')
    a, b = mid('Michigan')
    t(a+30, b-100, 'Michigan', 46, 700, INK, 'm')
    a, b = mid('Virginia')
    t(a+140, b+40, 'Virginia', 46, 700, INK)
    a, b = mid('South Carolina')
    t(a+90, b+34, 'South', 50, 750, RUST)
    t(a+90, b+90, 'Carolina', 50, 750, RUST)
    ly = my+big.height//z+66
    for c, s in ((RUST, 'Ads that say “no existing volunteer base”'), (None, 'South Carolina’s ad was open on Dec. 30, 2026.'), (PALE, 'The other three states')):
        if c:
            d.rectangle((L, ly-38, L+44, ly+6), fill=c)
        t(L+66, ly, s, 50, 600 if c else 500, INK if c else SEC, width=w1-66)
        ly += 70
    ly -= 70

    # what Iowa reads
    t(x2, y+92, '3  What it tells Iowa, and what it wants', 66, 780, width=w1)
    t(x2, y+166, 'Its page for Iowa, on tractors:', 54, 500, SEC)
    v = crop('farm', x2, y+192, w1)
    t(x2, v+76, 'On the same page, under “Host a screening”:', 54, 500, SEC)
    v = crop('host', x2, v+102, w1)
    t(x2, v+76, 'The first of its three demands:', 54, 500, SEC)
    v = crop('freeze', x2, v+102, w1)
    y = max(v, ly)+44
    d.line((x2-60, top+40, x2-60, y-30), fill=RULE, width=3)
    d.line((L, y, RR, y), fill=INK, width=4)
    need('62 events in 32 states' in Q['events'] and 'left, right, and center' in Q['center'], 'the foot')
    for s, c in (('The group says all of it in the open, and that it organizes “left, right, and center”. Every campaign hires organizers before it has volunteers.', SEC),
                 ('“No existing volunteer base” is about those states when the ads were written. In November the group counted 62 events in 32 states.', SEC),
                 ('The June ad names workers, too. The newer ad for South Carolina no longer says “conservative”. The AI that you already use “keeps going”.', SEC),
                 ('Sources: the ad on the job board AI Safety Careers, up since June 21, 2026; the group’s website; its post on LessWrong, Sept. 4, 2026. The marks are ours.', MUTE)):
        y += 68
        t(L, y, s, 50, 480, c, width=RR-L)
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
