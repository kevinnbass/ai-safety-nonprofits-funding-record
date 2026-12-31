"""Draws CARD.png and the previews: the words of the ad with its address, a line of the earlier ads, the page that opens at that address now, and how much of the super PAC's money of 2026 came from that nonprofit."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, L, RR = 3600, 110, 3490
PAPER, INK, SEC, MUTE, RULE, RUST, MARK, WHITE = '#faf9f5', '#141413', '#4a4843', '#6f6b62', '#d8d2c4', '#a63a18', '#f8e08a', '#ffffff'
AD = '1011484811394663'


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
    im = Image.new('RGB', (W, 4500), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 48, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    A, G, H = table('the_127_ads'), table('gifts_of_june_2026'), table('what_opens')
    ad = next(r for r in A if r['library number'] == AD)
    shown = sum(int(r['times shown, lower end']) for r in A)
    gifts = [r for r in G if r['kind'] == 'money']
    total = sum(float(r['dollars']) for r in gifts)
    need(len(A) == 127 and shown == 7190500 and total == 9700000 and len(gifts) == 4, 'the numbers')
    need(len({r['words of the ad'] for r in A}) == 2, 'two texts')
    need(H[0]['address'] == 'https://votebores.nyc/' and H[-1]['where it sends you, or the title of the page'] == 'Public First Action', 'what opens')

    t(L, 212, 'The ads said votebores.nyc.', 214, 600, serif=True, width=RR-L)
    t(L, 432, 'It now opens the super PAC’s biggest funder.', 214, 600, RUST, serif=True, width=RR-L)
    d.line((L, 510, RR, 510), fill=INK, width=5)

    # 1: the ad
    t(L, 616, 'June 2026: the super PAC’s ad', 84, 780)
    t(RR, 616, 'words of the ad, from Meta’s library', 60, 480, SEC, a='r')
    top = 660
    d.rectangle((L, top, RR, top+860), fill=WHITE, outline=RULE, width=4)
    x = L+60
    q = ad['words of the ad'].replace("'", '’')
    cut = q.index(' He’ll')
    t(x, top+140, '“'+q[:cut], 118, 500, serif=True, width=RR-x-60)
    t(x, top+280, q[cut+1:]+'”', 118, 500, serif=True)
    t(x, top+430, ad['headline'], 84, 700)
    f = font(236, 780)
    wd = d.textlength(ad['address under the ad'], font=f)
    d.rectangle((x-14, top+492, x+wd+18, top+732), fill=MARK)
    d.text((x, top+682), ad['address under the ad'], fill=INK, font=f, anchor='ls')
    t(x, top+812, 'Paid for by '+ad['paid for by'], 66, 500, SEC)
    y = top+860+86
    t(L, y, f'{len(A)} entries with two texts lead to this address, shown at least {shown/1e6-.05:.1f} million times, June 12 to 25, 2026.', 66, 560, width=RR-L)
    y += 96
    early = table('the_8_earlier_ads')
    line = 'Right-wing billionaires are trying to buy our future.'
    need(len(early) == 8 and all(r['words of the ad'].startswith(line) for r in early), 'the earlier ads')
    t(L, y, 'The super PAC’s earlier ads, Feb. 27 to March 12, 2026: “'+line+'”', 66, 560, width=RR-L)
    y += 70
    d.line((L, y, RR, y), fill=INK, width=5)

    # 2: the page
    y += 106
    t(L, y, 'Dec. 31, 2026: what votebores.nyc opens', 84, 780)
    t(RR, y, 'top of the page, and “About Us”', 60, 480, SEC, a='r')
    y += 44
    with Image.open(ROOT/'build/crops/head.png') as z:
        z = z.convert('RGB')
        z = z.resize((RR-L, round(z.height*(RR-L)/z.width)), Image.Resampling.LANCZOS)
    im.paste(z, (L, y))
    y += z.height
    with Image.open(ROOT/'build/crops/about.png') as z:
        z = z.convert('RGB')
        m = Image.new('RGB', z.size, WHITE)
        ImageDraw.Draw(m).rectangle(BAND, fill=MARK)
        z = ImageChops.multiply(z, m)
        k = 1.25
        z = z.resize((round(z.width*k), round(z.height*k)), Image.Resampling.LANCZOS)
    d.rectangle((L, y, RR, y+z.height+60), fill=WHITE)
    im.paste(z, (L+50, y+30))
    d.rectangle((L, y-1, RR, y+z.height+60), outline=RULE, width=4)
    y += z.height+60+70
    d.line((L, y, RR, y), fill=INK, width=5)

    # 3: the money of 2026, to scale
    took = float(table('what_the_super_pac_took_in_2026')[0]['dollars taken in'])
    gave = sum(float(r['dollars']) for r in table('from_public_first_action_2026'))
    need(took == 21025723.37 and round(gave, 2) == 15398985.04, 'the money of 2026')
    y += 106
    t(L, y, f'2026: most of the super PAC’s ${took/1e6:.0f} million came from this nonprofit', 84, 780, width=RR-L)
    y += 60
    x = L+gave/took*(RR-L)
    d.rectangle((L, y, x-5, y+230), fill=RUST)
    d.rectangle((x+5, y, RR, y+230), fill=MUTE)
    t(L+34, y+104, f'at least ${int(gave/1e5)/10:.1f} million', 96, 760, WHITE)
    t(L+34, y+186, f'from Public First Action, ${total/1e6:.1f} million of it in June', 62, 520, WHITE)
    t(x+39, y+104, 'the rest', 96, 760, WHITE)
    t(x+39, y+186, 'to Nov. 23, 2026', 62, 520, WHITE)
    y += 340
    t(L, y, 'Its spokesperson, April 2026: “Public First Action doesn’t disclose its donors.”', 78, 560, serif=True, width=RR-L)
    y += 60
    d.line((L, y, RR, y), fill=RULE, width=4)
    for s in ('That money is not the price of these ads: Meta’s ranges for the 127 add up to $92,000 to $118,000. By its own policy',
              'the registry blanks the owner’s name. Alex Bores’s campaign has its own website, alexbores.nyc.',
              'Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.',
              'It says that its money can’t be used to influence elections. No filing says whose money paid for the ads.',
              'Sources: Meta’s ad library, to Nov. 24, 2026; votebores.nyc; the super PAC’s reports to the FEC and the FEC’s summary; ABC News, April 2, 2026.'):
        y += 72
        t(L, y, s, 56, 450, SEC, width=RR-L)
    return im.crop((0, 0, W, int(y+60)))


BAND = (62, 286, 1584, 390)


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
