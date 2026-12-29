"""Draws CARD.png and two previews: three investors of Anthropic on one time line with the Center for AI Safety, the court paper, two weeks of 2023 and 33 news reports."""
import csv
import sys
from datetime import date
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5000, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#9a3e20'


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


X0, X1, D0, D1 = 900, 3440, date(2021, 5, 1), date(2025, 1, 1)


def at(iso):
    return round(X0+(date.fromisoformat(iso)-D0).days/(D1-D0).days*(X1-X0))


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 38, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def dash(x, y0, y1, c):
        for y in range(y0, y1, 34):
            d.line((x, y, x, min(y+20, y1)), fill=c, width=6)
    I, R = table('the_three_investors'), table('thirty_three_reports')
    need([int(r['dollars']) for r in I if r['dollars']] == [6500000, 9185729, 4571000], 'the sums')
    need(sum(int(r['dollars']) for r in table('the_payments') if r['from'] == 'Jaan Tallinn') == 4571000, 'the gifts of Tallinn')
    names = [k for k in R[0] if k.startswith('times ') and k != 'times "extinction"']
    need((len(R), len(names), sum(int(r[k]) for r in R for k in names)) == (33, 7, 0), 'the reports')
    t(L, 190, 'Two Anthropic investors backed', 190, 600, serif=True, width=RR-L)
    t(L, 390, 'the group behind the AI extinction warning.', 190, 600, RUST, serif=True, width=RR-L)
    t(L, 492, '“Mitigating the risk of extinction from AI should be a global priority alongside other societal-scale risks such as pandemics', 58, 450, SEC, width=RR-L)
    t(L, 564, 'and nuclear war.” The Center for AI Safety, May 30, 2023, signed by the heads of Anthropic, OpenAI and Google DeepMind.', 58, 450, SEC, width=RR-L)
    d.line((L, 616, RR, 616), fill=INK, width=4)
    # one time line, one row a person
    y = 706
    d.ellipse((L, y-42, L+42, y), fill=RUST)
    n = t(L+62, y, 'put money into Anthropic', 58, 700, RUST)
    x = L+62+n+110
    d.rectangle((x, y-42, x+110, y), fill=INK)
    n = t(x+130, y, 'money for the Center for AI Safety', 58, 700)
    x += 130+n+110
    d.polygon((x+24, y-48, x+48, y-22, x+24, y+4, x, y-22), fill=INK)
    t(x+68, y, 'signed the warning', 58, 700)
    top, step = 850, 330
    bottom = top+3*step
    for yr in (2021, 2022, 2023, 2024):
        for m in range(1, 13):
            q = date(yr, m, 1)
            if D0 <= q <= D1:
                x = at(q.isoformat())
                d.line((x, bottom, x, bottom+(36 if m == 1 else 16)), fill=INK, width=4)
        t(max(at(f'{yr}-01-01') if yr > 2021 else X0, X0)+16, bottom+68, str(yr), 56, 650, SEC)
    d.line((X0, bottom, X1, bottom), fill=INK, width=5)
    wx = at('2023-05-30')
    d.line((wx, top-10, wx, bottom), fill=RUST, width=8)
    t(wx, top-24, 'May 30, 2023: THE WARNING', 58, 800, RUST, a='m')
    for k in range(1, 3):
        d.line((L, top+k*step, RR, top+k*step), fill=RULE, width=4)
    for k in (1, 2, 3):
        rows = [r for r in I if r['row'] == str(k)]
        y0 = top+(k-1)*step
        t(L, y0+130, rows[0]['who'], 88, 750, width=X0-L-60)
        t(L, y0+204, rows[0]['known for'], 58, 480, SEC, width=X0-L-60)
        mid = y0+216
        for r in sorted(rows, key=lambda r: r['kind'] != 'to the center'):
            a, b = at(r['from']), at(r['to'])
            if r['kind'] == 'in Anthropic':
                d.ellipse((a-40, mid-40, a+40, mid+40), fill=PAPER)
                d.ellipse((a-32, mid-32, a+32, mid+32), fill=RUST)
                if k == 1:
                    t(a-46, mid+18, r['label'], 52, 600, RUST, a='r', width=a-46-X0)
                elif k == 3 and r['from'] == '2022-04-29':
                    t(a, mid-52, r['label'], 52, 600, RUST, a='m')
                else:
                    t(a-30, mid+88, r['label'], 52, 600, RUST)
            elif r['kind'] == 'to the center':
                d.rectangle((a, mid-34, b, mid+34), fill=INK)
                big, small = r['label'].split(' from ')
                t(wx-24 if k == 2 else a, mid-62, big, 78, 800, a='r' if k == 2 else 'l', width=wx-a-24 if k == 1 else None)
            elif r['kind'] == 'event':
                dash(a, mid-34, mid+50, MUTE)
                t(a+22, mid+18, r['label'], 48, 550, SEC, width=wx-a-44)
            else:
                d.polygon((a, mid-46, a+46, mid, a, mid+46, a-46, mid), fill=INK, outline=PAPER, width=5)
                t(a+22, mid+92, r['label'], 54, 750)
    y2 = top+step+216
    t(at('2022-05-01'), top+216+88, 'from FTX, May to Sept. 2022', 48, 500, SEC, width=wx-at('2022-05-01')-24)
    t(wx-24, y2+92, 'from Good Ventures, first award Nov. 2022', 48, 500, SEC, a='r', width=790)
    t(L, top+step+272, 'Good Ventures is the foundation of', 44, 480, SEC, width=X0-L-20)
    t(L, top+step+318, 'Moskovitz and Cari Tuna', 44, 480, SEC)
    t(at('2023-08-22')+60, top+2*step+216+92, 'to the center and a separate Action Fund', 48, 500, SEC, width=RR-at('2023-08-22')-60)
    t(L, top+2*step+272, 'a director of the center,', 44, 480, SEC)
    t(L, top+2*step+318, 'by its tax return for 2023', 44, 480, SEC)
    y = bottom+130
    d.line((L, y, RR, y), fill=INK, width=4)
    # the paper, the two weeks
    wd, x2 = 1720, L+1720+100
    t(L, y+92, 'The proof: FTX’s lawyers to the court', 66, 760, INK, width=wd)
    c = Image.open(ROOT/'images/court_paper_october_25_2023.png').convert('RGB')
    c = c.resize((wd-4, round(c.height*(wd-4)/c.width)), Image.Resampling.LANCZOS)
    d.rectangle((L, y+126, L+wd, y+130+c.height), fill=RULE)
    im.paste(c, (L+2, y+128))
    t(L, y+130+c.height+66, 'Motion of October 25, 2023, in FTX’s bankruptcy. CAIS is the Center for AI Safety.', 46, 500, SEC, width=wd)
    t(L, y+130+c.height+126, 'In December the lawyers listed a deal: $5.2 million from the center.', 46, 500, SEC, width=wd)
    t(x2, y+92, 'Two weeks in 2023', 66, 760, INK)
    for k, (day, a, b) in enumerate((('May 24', 'Britain’s prime minister asks the AI chiefs about', '“a worrying declaration” they signed (by TIME, unnamed)'),
                                     ('May 30', 'The warning comes out', 'and goes around the world'),
                                     ('June 7', 'Downing Street announces “the first major', 'global summit on AI safety”'))):
        yy = y+190+k*150
        t(x2, yy, day, 62, 800, RUST if k == 1 else INK)
        t(x2+270, yy, a, 52, 560, width=RR-x2-270)
        t(x2+270, yy+62, b, 52, 560, width=RR-x2-270)
    y += 130+c.height+176
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+92, 'What readers were told: 33 news reports from May 30 to June 6, 2023, and not one names any of the three', 66, 760, INK, width=RR-L)
    cw, ch, gx = (RR-L+16)/11, 146, 16
    for k, r in enumerate(R):
        x, yy = L+round((k % 11)*cw), y+130+(k//11)*(ch+gx)
        d.rectangle((x, yy, x+round(cw)-gx, yy+ch), outline=MUTE, width=4)
        words, lines = r['outlet'].replace('International Business Times UK', 'IBTimes UK').split(), ['']
        for w in words:
            z = (lines[-1]+' '+w).strip()
            if d.textlength(z, font=font(46, 600)) > cw-gx-28 and lines[-1]:
                lines.append(w)
            else:
                lines[-1] = z
        need(len(lines) <= 2, r['outlet'])
        for j, s in enumerate(lines):
            t(x+(cw-gx)/2, yy+ch/2+16-(len(lines)-1)*27+j*54, s, 46, 600, SEC, a='m', width=cw-gx-20)
    y += 130+3*(ch+gx)+30
    d.line((L, y, RR, y), fill=INK, width=4)
    for k, line in enumerate(('No paper found says that a donor asked for the sentence. The center credits a Cambridge academic with the idea and says that it “was created',
                              'independent of any input from the AI industry”. The BBC, CNN and the New York Times aren’t among the 33, nor VentureBeat, which asked about the donors.',
                              'In November 2026 the center joined a statement against Anthropic. Good Ventures: awards of Nov. 16, 2022 and April 18, 2023, paid by June 30, 2023.')):
        t(L, y+68+k*62, line, 50, 500, SEC, width=RR-L)
    t(L, y+266, 'Sources   Anthropic, May 28, 2021 and April 29, 2022; FTX, case 22-11068, Delaware; tax returns of Good Ventures and the center; Tallinn’s list of donations; TIME.', 44, 450, MUTE, width=RR-L)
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
