"""Draws CARD.png and three previews: the demand of a letter, its eight signers with a tie to AI-safety money, and the other eleven."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5000, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, FILL = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#f5e3da'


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

    def crop(name, x, y, width):
        with Image.open(ROOT/'build/crops'/name) as z:
            z = z.convert('RGB')
            h = round(z.height*width/z.width)
            z = z.resize((width-6, h-6), Image.Resampling.LANCZOS)
        d.rectangle((x, y, x+width, y+h), fill='#bdb6a6')
        im.paste(z, (x+3, y+3))
        return y+h

    S, M = table('the_19_signers'), table('the_money_and_its_days')
    NAME = 'name, if the signer leads a group or holds office'
    tied = [r for r in S if r['tie to AI-safety money'] == 'yes']
    rest = [r for r in S if r not in tied]
    need((len(S), len(tied), len(rest)) == (19, 8, 11), '8 of 19')

    def group(g):
        return [r for r in tied if g in r['signed as']+r['the tie'] and r['the tie'] == [q['the tie'] for q in tied if q['signed as'].endswith(g)][0]
                or g == 'Future of Life Institute' and r['how much'] == 'leads the donor']

    def usd(who):
        return next(f"${int(m['dollars']):,}" for m in M if m['group'] == who and m['what'] == 'grant, recommended')

    def who(x, y, r, g, size=66, width=1380):
        role = r['signed as'].replace(', '+g, '')
        n = r[NAME]
        if n:
            x += t(x, y, n+',', size, 760)+16
            width -= d.textlength(n+',', font=font(size, 760))+16
        t(x, y, role, size, 500, INK, width=width)

    t(L, 200, f'{len(S)} asked lawmakers about AI money.', 214, 600, serif=True, width=RR-L)
    t(L, 412, f'{len(tied)} have ties of their own.', 214, 600, RUST, serif=True, width=RR-L)
    t(L, 520, f'{len(tied)} of the {len(S)} signers of a letter to three leaders of the Florida House, April 27, 2026, have a tie to AI-safety money:', 62, 500, SEC, width=RR-L)
    t(L, 598, 'here, money from two nonprofits that work on the big risks of AI. The letter doesn’t mention it.', 62, 500, SEC, width=RR-L)
    d.line((L, 640, RR, 640), fill=INK, width=4)

    # 1 the demand
    t(L, 732, '1  What the letter demands of the lawmakers, in its own words', 72, 780)
    y = crop('demand.png', L, 770, 2620)
    for k, s in enumerate(('Leading the Future is a', 'political network funded', 'by AI investors.', '', 'It had just endorsed the', 'three lawmakers.', '', 'The letter’s chapter on it', 'is “The Money Trail”.')):
        t(2780, 826+70*k, s, 56, 500, SEC, width=RR-2780)

    # 2 the signers
    y += 40
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 92
    t(L, y, f'2  The {len(tied)} signers with a tie to AI-safety money', 72, 780)
    y += 36
    XR, XL = 1560, L+44
    loan, ypa, fam, lead = [group(g) for g in ('Humans First', 'Young People’s Alliance', 'Institute for Family Studies', 'Future of Life Institute')]
    need([len(g) for g in (loan, ypa, fam, lead)] == [3, 2, 1, 2], 'the four groups')

    def block(title, height, big, lines):
        d.rectangle((L, y, RR, y+height), fill=FILL)
        d.rectangle((L, y, L+12, y+height), fill=RUST)
        t(XL, y+76, title, 58, 650, RUST)
        t(XR, y+92, big, 92, 640, RUST, serif=True, width=RR-XR-30)
        for k, s in enumerate(lines):
            t(XR, y+170+72*k, s, 58, 550, INK, width=RR-XR-30)

    h = 376
    block('Humans First', h, 'A loan, size not told', (
        'Humans First started with a loan from the Center for AI Safety. One of', 'its strategists told NBC News of it on March 19, before the letter.',
        'In August it wasn’t repaid. Kremer declined to say how much it is.'))
    for k, r in enumerate(loan):
        who(XL, y+178+88*k, r, 'Humans First')
    y += h+22
    h = 530
    block('Young People’s Alliance', h, usd('Young People’s Alliance Education Fund'), (
        'A grant that the Future of Life Institute lists for the Alliance’s', 'education fund. The page went up on May 12, after the letter, and',
        'doesn’t say when the grant was made. The institute had planned to', 'decide that round of grants in June 2025.'))
    for k, r in enumerate(ypa):
        who(XL, y+178+88*k, r, 'Young People’s Alliance')
    b = crop('hiner.png', XL, y+304, 800)
    t(XL+830, y+390, 'The page of the grant', 50, 500, SEC)
    t(XL+830, y+452, 'names Hiner.', 50, 500, SEC)
    need(b < y+h-10, 'the grant page reaches too low')
    y += h+22
    h = 268
    block('Institute for Family Studies', h, usd('Institute for Family Studies'), (
        'A grant that the Future of Life Institute lists for this institute.', 'The money went out in 2025, before the letter.'))
    who(XL, y+178, fam[0], 'Institute for Family Studies')
    y += h+22
    h = 500
    block('Future of Life Institute', h, 'They lead the institute', (
        'Aguirre signed as its CEO. Tegmark’s signature doesn’t name it.', 'The institute’s own page on Tegmark does:'))
    b = crop('signed.png', XL, y+112, 1380)
    t(XL, b+62, 'The two signatures in the letter', 50, 500, SEC)
    b2 = crop('chair.png', XR, y+274, 1200)
    need(max(b+62, b2) < y+h-6, 'the signatures reach too low')
    y += h+42

    # 3 the other eleven
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 92
    t(L, y, f'3  For the other {len(rest)} no tie is shown here. They may have none.', 72, 780)
    y += 24
    half = (len(rest)+1)//2
    for k, r in enumerate(rest):
        x, b = (L, 1690)[k//half], y+72+80*(k % half)
        n = r[NAME]
        w = 1510 if x == L else RR-x
        if n:
            x2 = t(x, b, n+',', 54, 700)+14
            t(x+x2, b, r['signed as'], 54, 450, SEC, width=w-x2)
        else:
            t(x, b, r['signed as'], 54, 450, SEC, width=w)
        d.line((x, b+24, x+w, b+24), fill=RULE, width=3)
    y += 80*half+44
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, wt, col in (('The institute says that it takes no money from AI companies. The signers don’t write Florida’s laws.', 600, INK),
                       ('No paper here shows that money changed anybody’s view. Gifts from persons and companies aren’t on tax returns by name.', 600, INK),
                       ('Grants are sums that the institute lists as recommended. Signers who lead no group stand by role. Marks in the cut-outs are ours.', 450, SEC)):
        y += 72
        t(L, y, s, 56, wt, col, width=RR-L)
    return im.crop((0, 0, W, int(y+48)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size, round(p.height/p.width, 3))
