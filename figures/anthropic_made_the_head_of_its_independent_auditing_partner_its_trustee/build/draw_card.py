"""Draws CARD.png and two previews: six weeks of 2023 in the papers' own words, from "our independent auditing partner" to the five trustees and the statement to the Senate."""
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

    def crop(x, y, name, wd, c=RULE):
        k = Image.open(ROOT/'images'/name).convert('RGB')
        k = k.resize((wd-52, round(k.height*(wd-52)/k.width)), Image.Resampling.LANCZOS)
        d.rectangle((x, y, x+wd, y+k.height+44), fill='#ffffff', outline=c, width=5)
        im.paste(k, (x+26, y+22))
        return y+k.height+44
    F, S, G = table('the_five_trustees'), {r['words']: int(list(r.values())[1]) for r in table('words_in_the_statement')}, table('paid_by_good_ventures')
    need([S[k] for k in ('Alignment Research Center', 'Jason Matheny', 'Christiano', 'trustee', 'trust')] == [1, 1, 0, 0, 0], 'the words')
    rand, arc = (sum(int(r['dollars']) for r in G if r['receiver'].startswith(k)) for k in ('RAND', 'Alignment'))
    need((rand, arc) == (26666667, 1515000), 'the payments')
    t(L, 190, 'Anthropic made the head of its “independent', 200, 600, serif=True, width=RR-L)
    t(L, 390, 'auditing partner” its trustee.', 200, 600, RUST, serif=True, width=RR-L)
    t(L, 486, 'Six weeks of 2023 in the papers’ own words. The trustees would get to elect three of Anthropic’s five directors.', 58, 450, SEC, width=RR-L)
    d.line((L, 536, RR, 536), fill=INK, width=4)
    X = 660
    # June 13
    y = 640
    t(L, y, 'June 13', 92, 800)
    t(X, y-10, 'Anthropic tells the Commerce Department who audits its AI', 66, 760, width=RR-X)
    y1 = crop(X, y+34, 'anthropic_june_2023_page_16.png', RR-X, RUST)
    t(X, y1+66, 'ARC is the Alignment Research Center, a nonprofit. Its head was Paul Christiano.', 54, 600, RUST, width=RR-X)
    t(X, y1+146, 'Beth Barnes, head of the testers, in 2024: “We should not be considered to have ‘audited’ GPT-4 or Claude.”', 54, 700, INK, width=RR-X)
    t(X, y1+218, 'They had no “right or responsibility to disclose our findings to anyone outside the labs”.', 54, 550, SEC, width=RR-X)
    # June 29
    y = y1+348
    d.line((L, y-90, RR, y-90), fill=RULE, width=4)
    t(L, y, 'June 29', 92, 800)
    t(X, y-10, 'Its new trust takes effect. Anthropic’s board chose the first five trustees', 66, 760, width=RR-X)
    t(X, y+68, 'after a “year-long search”, and CEO Dario Amodei sat on that board', 66, 760, width=RR-X)
    cw, top = (RR-L-4*24)//5, y+120
    for k, r in enumerate(F):
        x, c = L+k*(cw+24), {'the center': RUST, 'Matheny and RAND': BLUE}.get(r['named in the statement to the Senate'])
        d.rectangle((x, top, x+cw, top+270), fill=c or '#efece3')
        t(x+30, top+92, r['name'], 62, 780, '#ffffff' if c else SEC, width=cw-60)
        line, yy = '', top+158
        for w in r['who, in 2023'].split()+[None]:
            if w is None or d.textlength(line+' '+w, font=font(46, 520)) > cw-60:
                t(x+30, yy, line.strip(), 46, 520, '#ffffff' if c else SEC)
                line, yy = w or '', yy+56
            else:
                line += ' '+w
    # July 25
    y = top+270+150
    half = (RR-L-60)//2
    for x, c in ((L+cw//2, RUST), (RR-cw//2, BLUE)):
        d.line((x, top+270, x, y+130), fill=c, width=14)
    t(W//2, y-24, 'July 25: Anthropic’s CEO asks the Senate', 66, 760, a='m', width=RR-L-2*cw+60)
    t(W//2, y+54, 'for tests by law, and names the center and Matheny', 66, 760, a='m', width=RR-L-2*cw+60)
    ya = crop(L, y+130, 'statement_page_5_tests.png', half, RUST)
    yb = crop(L+half+60, y+130, 'statement_page_3_biology.png', half, BLUE)
    t(L+half+60, yb+68, 'This is about the misuse of biology.', 50, 700, BLUE, width=half)
    t(L+half+60, yb+134, 'Matheny had spoken in March, before the trust.', 50, 550, SEC, width=half)
    y = max(ya, yb+156)+60
    # the count
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+96, 'What the six pages to the Senate say', 66, 760)
    for k, (w, lab) in enumerate((('Alignment Research Center', 'the center, once'), ('Jason Matheny', 'Matheny, once'), ('trustee', '“trustee”'), ('trust', '“trust”'), ('Christiano', '“Christiano”'))):
        x = L+k*(cw+24)
        c = (RUST, BLUE, INK, INK, INK)[k]
        n = t(x, y+270, str(S[w]), 170, 800, c)
        t(x+n+26, y+258, lab, 52, 650, c if k < 2 else SEC, width=cw-n-40)
    t(L, y+352, 'Page 3 says that Anthropic “submitted its models to independent evaluators”, but not who they were.', 58, 700, INK, width=RR-L)
    t(L, y+426, 'Senator Hawley asked Amodei about the “structure of your company”, then about Google’s stake. The trust didn’t come up at the hearing.', 52, 550, SEC, width=RR-L)
    y += 486
    d.line((L, y, RR, y), fill=INK, width=4)
    mid = 1830
    t(L, y+92, 'Good Ventures paid RAND and the center', 62, 760, width=mid-L-60)
    full = 1000
    for k, (lab, v, s, c) in enumerate((('RAND', rand, '$26.7 million', BLUE), ('The center', arc, '$1.5 million', RUST))):
        yy = y+180+k*100
        t(L, yy, lab, 52, 700, c)
        w = round(full*v/rand)
        d.rectangle((L+300, yy-48, L+300+w, yy+14), fill=c)
        t(L+300+w+24, yy, s, 54, 800)
    t(L, y+366, 'Paid by June 30, 2023. Good Ventures is the foundation of Dustin', 48, 500, SEC, width=mid-L-60)
    t(L, y+428, 'Moskovitz and Cari Tuna. Moskovitz was in Anthropic’s first round.', 48, 500, SEC, width=mid-L-60)
    d.line((mid-10, y+40, mid-10, y+440), fill=RULE, width=4)
    t(mid+40, y+92, 'April 2024: the trustee goes to the government', 62, 760, width=RR-mid-40)
    for k, s in enumerate(('Amodei had suggested an agency to oversee the testing:', 'NIST. Christiano left the trust and became Head of', 'AI Safety at NIST’s new institute, to “design and', 'conduct tests of frontier AI models”.')):
        t(mid+40, y+180+k*70, s, 54, 550, SEC, width=RR-mid-40)
    y += 480
    d.line((L, y, RR, y), fill=INK, width=4)
    for k, s in enumerate(('It was no secret: Vox had the five names in an article dated July 17, and Amodei explained the trust on a podcast on August 8. Trustees get no',
                           'shares. The center is one example, for one kind of test. Its testers became METR, where an official says that the money of 2022',
                           'wasn’t used for METR. The Senate committee’s rules for 2023 don’t ask a witness for such ties. Nothing here says on which day a trustee took office.')):
        t(L, y+68+k*62, s, 50, 500, SEC, width=RR-L)
    t(L, y+266, 'Sources   Anthropic, June 2023; its trust agreement; Vox; Senate hearing 118-shrg53503, pages 42 and 44; tax returns of Good Ventures. The marks are ours.', 44, 450, MUTE, width=RR-L)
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
