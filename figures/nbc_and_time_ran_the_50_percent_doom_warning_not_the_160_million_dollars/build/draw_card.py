"""Draws CARD.png and two previews: one donor behind the source and behind the program of two reporters, two stories that named neither, and what five reports named."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 4600, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GREEN, GRAY, DARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#9a3e20', '#2d6a4f', '#b9b4a8', '#ece8dd'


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

    def lines(x, y, rows, step, **k):
        for r in rows:
            t(x, y, r, **k)
            y += step
        return y

    def band(xa, ya, wa, xb, yb, wb, c):
        """A soft band from (xa, ya) down to (xb, yb), wa wide above and wb wide below."""
        left, right = [], []
        for i in range(61):
            q = i/60
            s = q*q*(3-2*q)
            x, y, w = xa+(xb-xa)*s, ya+(yb-ya)*q, wa+(wb-wa)*q
            left.append((x-w/2, y))
            right.append((x+w/2, y))
        d.polygon(left+right[::-1], fill=c)

    def dots(xa, ya, xb, yb, c):
        last = None
        for i in range(0, 2001):
            q = i/2000
            s = q*q*(3-2*q)
            x, y = xa+(xb-xa)*s, ya+(yb-ya)*q
            if last is None or (x-last[0])**2+(y-last[1])**2 >= 26**2:
                d.ellipse((x-7, y-7, x+7, y+7), fill=c)
                last = (x, y)

    six, days, awards = table('who_told_you_what'), table('the_days'), table('awards_to_the_tarbell_center')
    money = 'names the $160 million or its donor'
    tarbell = sum(int(r['dollars']) for r in awards)
    need(tarbell == 22101930 and len(awards) == 4, 'awards')
    need(not [r for r in six if r[money] == 'yes'] and len(six) == 5, 'who named it')
    february = [int(r['dollars']) for r in awards if r['day'] == '2026-02-11']
    need(february == [16810000], 'the award of February')
    need([(r['has the 50 percent'], r['names an old job'], r['names the new group Resolution'], r[money]) for r in six if r['report'].startswith(('NBC', 'TIME'))] == [('yes', 'yes', 'no', 'no')]*2, 'NBC and TIME')
    t(L, 190, 'NBC and TIME ran the 50% doom warning,', 196, 600, serif=True, width=RR-L)
    t(L, 386, 'not the $160 million.', 196, 600, RUST, serif=True, width=RR-L)
    t(L, 480, 'In September 2026 Geoffrey Irving put the chance of “all dying as a result of superintelligence” at about 50%. Two big newsrooms ran it.', 58, 450, SEC, width=RR-L)
    d.line((L, 526, RR, 526), fill=INK, width=4)
    # the flow: donor on top, source left, reporters' program right, the two stories below
    top, mid, low = 526, 1640, 2370
    d.rectangle((L, top+4, RR, mid), fill=DARK)
    t(L+40, top+84, 'IN NEITHER STORY', 50, 800, RUST)
    cx = 1800
    unit = 420/160
    band(cx-120, 830, 160*unit, 830, 1180, 160*unit, '#8fb5a3')
    band(cx-120-160*unit/2+26*unit, 830, 52*unit, 830-160*unit/2+26*unit, 1180, 52*unit, '#bcd3c8')
    band(cx+230, 830, tarbell/1e6*unit, 2770, 1180, tarbell/1e6*unit, '#8fb5a3')
    t(cx, 690, 'Coefficient Giving', 100, 700, INK, 'm', serif=True)
    t(cx, 768, 'main funders: Dustin Moskovitz and Cari Tuna', 52, 500, SEC, 'm')
    t(830, 1286, '$160 million', 116, 700, GREEN, 'm', serif=True)
    lines(830, 1362, ('to Resolution, a new AI safety group', 'that Geoffrey Irving leads'), 64, size=54, w=700, a='m')
    lines(830, 1494, ('Announced in July. The donor calls it “our largest', 'ever AI safety grant”. $52 million of it has', 'conditions, the pale part.'), 56, size=46, w=500, c=SEC, a='m')
    t(2770, 1286, '$22.1 million', 116, 700, GREEN, 'm', serif=True)
    lines(2770, 1362, ('to the Tarbell Center, which puts', 'reporters into newsrooms to cover AI'), 64, size=54, w=700, a='m')
    lines(2770, 1494, ('Its list of past fellows has NBC’s writer, 2025 to 2026, and one', 'of TIME’s three, 2024 to 2025, on TIME’s staff since February 2025.', '$16.8 million of the money was awarded in February 2026.'), 56, size=46, w=500, c=SEC, a='m')
    # what readers saw
    t(L+40, mid+84, 'WHAT READERS GOT', 50, 800, INK)
    t(830, mid+84, 'the warning', 52, 720, RUST, 'm')
    t(2770, mid+84, 'two past fellows', 52, 720, SEC, 'm')
    for xa, xb, c in ((800, 560, RUST), (870, 2060, RUST), (2720, 1250, SEC), (2800, 2640, SEC)):
        dots(xa, mid+112, xb, mid+252, c)
    y = mid+330
    for x, name, when, rows in ((L+40, 'NBC News', 'the same day', ('“who was the chief scientist at the United Kingdom’s', 'AI Security Institute and served stints at Google and', 'OpenAI” ... “~50% chance of all dying”')),
                                (1850, 'TIME', 'five days later', ('“a former senior alignment researcher at OpenAI and', 'DeepMind and former chief scientist of the U.K. AI', 'Security Institute” ... “a 50% chance of human extinction”'))):
        w = t(x, y, name, 84, 700, serif=True)
        t(x+w+30, y, when, 50, 560, SEC)
        lines(x, y+84, rows, 66, size=54, w=560)
    t(L+40, low-56, 'No paper found says that a donor asked for a story, or that a writer knew of the grant.', 54, 640, INK, width=RR-L-80)
    d.line((L, low, RR, low), fill=INK, width=4)
    # who named it
    y = low+92
    t(L, y, 'Five reports with Irving in them. None names the money.', 64, 760, INK, width=1980)
    cols = ((1010, 'the 50%'), (1300, 'old jobs'), (1610, 'new group'), (1930, '$160 million'))
    for x, h in cols:
        t(x, y+88, h, 46, 640, RUST if x == 1930 else SEC, 'm')
    yy = y+168
    names = {'NBC': 'NBC News', 'Bri': 'Brit Brief', 'TIM': 'TIME', 'Reu': 'Reuters', 'Vox': 'Vox'}
    for r in six:
        big = r['report'][:3] in ('NBC', 'TIM')
        m, dd = r['day'][5:7], int(r['day'][8:])
        t(L, yy, f'{"Sept." if m == "09" else "Oct."} {dd}', 48, 500, SEC)
        t(L+210, yy, names[r['report'][:3]], 54, 760 if big else 560, INK, width=590)
        for (x, _), k in zip(cols, ('has the 50 percent', 'names an old job', 'names the new group Resolution', money)):
            box = (x-20, yy-38, x+20, yy+2)
            if r[k] == 'yes':
                d.ellipse(box, fill=INK)
            else:
                d.ellipse(box, outline=RUST if x == 1930 else GRAY, width=6)
        d.line((L, yy+30, 2060, yy+30), fill=RULE, width=2)
        yy += 92
    q = 2210
    d.line((q-65, low+40, q-65, yy-50), fill=RULE, width=3)
    t(q, y, 'It was no secret.', 64, 760, INK, width=RR-q)
    z = y+84
    for day, who in (('July 6', 'Irving announces the $160 million.'), ('July 7', 'The group puts it on its own page.'), ('Sept. 9', 'The donor: “our largest ever AI safety grant”.')):
        t(q, z, day, 52, 760, GREEN)
        t(q+215, z, who, 52, 560, INK, width=RR-q-215)
        z += 68
    z += 22
    z = lines(q, z, ('TIME did tell readers about its own ties, in that same story:',), 60, size=48, w=560, c=SEC, width=RR-q)
    z = lines(q, z+4, ('its owner’s company “is an investor in Anthropic”,', 'and TIME has an “agreement with OpenAI”.'), 62, size=54, w=640, width=RR-q)
    y = max(yy, z)-10
    d.line((L, y, RR, y), fill=INK, width=4)
    for i, s in enumerate(('A full dot means yes. Irving calls 50% the mean of a range of 10 to 90%, settled on a few years ago. Tarbell says that its donors have “no editorial control”.',
                           'NBC’s story is on two other researchers and was read in AOL’s copy. Reports by the Irish Examiner, the BBC and others couldn’t be opened.')):
        t(L, y+64+i*58, s, 46, 500, SEC, width=RR-L)
    t(L, y+182, 'Sources   the five reports; Irving on X and Bluesky; Resolution; Coefficient Giving, its post of Sept. 9 and its list of awards; Tarbell Center, fellows and past fellows.', 44, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, int(y+222)))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
