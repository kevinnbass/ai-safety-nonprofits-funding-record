"""Draws CARD.png out of the tables, the photographed passage and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5200
mx = 110
KICK = "A COVID TRIAL IN LONDON, ITS CAMPAIGNERS AND ANTHROPIC'S SAFETY POLICY"
HEAD = ('18 of 36 healthy volunteers', 'got Covid. On purpose.')
FOOT = ("The British government paid for the study, an ethics committee approved it, and the volunteers agreed in writing. Six got an antiviral drug once tests had found the virus. All 36 finished it healthy. The smell came back within 90 days for all but three, who were getting better. "
        "No paper says that the campaign moved the government. The new policy still has two cases in which Anthropic would delay.")
SOURCES = "Sources: Imperial College London; Britain's Health Research Authority; eClinicalMedicine, September 21, 2024; Coefficient Giving's archive of grant pages, May and November 2020; Anthropic, Responsible Scaling Policy 1.0, page 4; Holden Karnofsky on LessWrong, February 24, 2026."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    v = lambda t: int(t.strip('$').replace(',', ''))
    A, T = table('the_awards.tsv'), table('the_trial.tsv')
    if [(r['month'], r['dollars'], r['grant_investigator_on_the_page']) for r in A[:2]] != [('May 2020', '$500,000', 'Holden Karnofsky'), ('November 2020', '$600,000', 'Holden Karnofsky')] or sum(v(r['dollars']) for r in A) != 7100000:
        raise ValueError('the awards')
    if [r['people'] for r in T] != ['36', '18', '16', '13', '3', '36']:
        raise ValueError('the study')


def draw():
    from PIL import Image, ImageDraw, ImageFont
    numbers()
    im = Image.new('RGB', (W, H), PAPER)
    D = ImageDraw.Draw(im)
    cache = {}

    def font(name, size, weight):
        if (name, size, weight) not in cache:
            f = ImageFont.truetype(str(O / 'build' / 'fonts' / name), size)
            v = []
            for q in f.get_variation_axes():
                n = q['name'].decode() if isinstance(q['name'], bytes) else q['name']
                v.append(weight if 'eight' in n else min(max(size, q['minimum']), q['maximum']))
            f.set_variation_by_axes(v)
            cache[name, size, weight] = f
        return cache[name, size, weight]

    serif = lambda s, w=640: font('newsreader.woff2', s, w)
    sans = lambda s, w: font('inter.woff2', s, w)

    def wrap(t, f, width):
        out, cur = [], ''
        for z in t.split():
            k = (cur + ' ' + z).strip()
            if D.textlength(k, font=f) > width:
                out.append(cur)
                cur = z
            else:
                cur = k
        return out + [cur]

    def para(x, y, t, f, width, fill, lh):
        for line in wrap(t, f, width):
            D.text((x, y), line, font=f, fill=fill)
            y += lh
        return y

    def title(y, t, x=mx, x2=W - mx):
        D.line((x, y, x2, y), fill=INK, width=5)
        D.text((x, y + 26), t, font=sans(62, 700), fill=INK)

    def mid(x, y, t, f, fill):
        D.text((x - D.textlength(t, font=f) / 2, y), t, font=f, fill=fill)

    D.text((mx, 80), KICK, font=sans(56, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    s = 226
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    D.text((mx, 212), HEAD[0], font=serif(s), fill=INK)
    y = 212 + round(s * 1.14)
    D.text((mx, y), HEAD[1], font=serif(s), fill=ACCT)
    y += round(s * 1.14) + 74

    full = W - 2 * mx

    def photo(x, y, name, w):
        with Image.open(O / 'build' / 'crops' / name) as f:
            p = f.convert('RGB')
        p = p.resize((round(w - 60), round((w - 60) * p.size[1] / p.size[0])), Image.LANCZOS)
        D.rectangle((x, y, x + w, y + p.size[1] + 60), fill=p.getpixel((2, p.size[1] - 3)), outline=HAIR, width=4)
        im.paste(p, (x + 30, y + 30))
        return y + p.size[1] + 60

    # panel 1: 36 people
    title(y, '1  36 healthy people, 18 to 30 years old, got the virus as drops in the nose')
    y += 160
    n, r = 18, 78
    step = (full - 2 * r) / (n - 1)
    for i in range(36):
        cx, cy = mx + r + (i % n) * step, y + r + (i // n) * 196
        if i < 13:
            D.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ACCT)
        elif i < 18:
            D.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ACC)
        else:
            D.ellipse((cx - r, cy - r, cx + r, cy + r), fill=PAPER, outline=GREY, width=8)
    y += 2 * 196 + 6
    x = mx
    for col, line, big, word in (((ACCT, ACC), None, '18', 'infected'), (ACCT, None, '13', 'of them lost their smell for a while, by Imperial\'s count'), (PAPER, GREY, '18', 'not infected')):
        if isinstance(col, tuple):
            D.ellipse((x, y + 44, x + 62, y + 106), fill=col[0])
            x += 74
            col = col[1]
        D.ellipse((x, y + 44, x + 62, y + 106), fill=col, outline=line or col, width=6)
        D.text((x + 86, y), big, font=serif(130), fill=INK)
        w = D.textlength(big, font=serif(130))
        D.text((x + 86 + w + 26, y + 52), word, font=sans(58, 600), fill=SEC)
        x += 86 + w + 26 + D.textlength(word, font=sans(58, 600)) + 130
    y += 214

    # panel 2: the campaign
    title(y, '2  What Open Philanthropy gave the campaign for such trials in 2020')
    y += 140
    y = para(mx, y, 'Two awards to the campaign, 1Day Sooner. Both award pages name one investigator:', sans(56, 600), full, SEC, 72) + 26
    gap = 90
    cw = (full - gap) // 2
    for k, (m, d) in enumerate((('May 2020', '$500,000'), ('November 2020', '$600,000'))):
        x = mx + k * (cw + gap)
        D.rectangle((x, y, x + cw, y + 430), fill='#ffffff', outline=HAIR, width=4)
        D.text((x + 44, y + 30), m, font=sans(54, 600), fill=MUT)
        D.text((x + 44, y + 122), d, font=serif(150), fill=ACCT)
        D.text((x + 44, y + 330), '\u201cGrant Investigator: Holden Karnofsky\u201d', font=sans(60, 700), fill=INK)
    y += 430 + 58

    # panel 3: the policy
    title(y, "3  Who led the rewrite of Anthropic's safety policy")
    y += 136
    D.text((mx, y), 'Before: version 1.0, September 2023', font=sans(56, 600), fill=SEC)
    y = photo(mx, y + 84, 'policy.png', full) + 40
    D.text((mx, y), 'After: Karnofsky on the day of version 3.0, February 24, 2026. That promise is gone.', font=sans(56, 600), fill=ACCT)
    y = photo(mx, y + 84, 'change.png', full) + 60
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 28, FOOT, sans(48, 400), W - 2 * mx, MUT, 62) + 8
    y = para(mx, y, SOURCES, sans(48, 600), W - 2 * mx, SEC, 62)
    print('the last line ends at', round(y), 'of', H)
    if y + 50 > H:
        raise ValueError(f'the card is too long: {y}')
    return im.crop((0, 0, W, round(y) + 50))


def difference(im):
    """how many pixels of CARD.png are not as drawn"""
    from PIL import Image, ImageChops
    with Image.open(O / 'CARD.png') as f:
        old = f.convert('RGB')
    if old.size != im.size:
        return im.size[0] * im.size[1]
    d = ImageChops.difference(old, im)
    if not d.getbbox():
        return 0
    r, g, b = d.split()
    return im.size[0] * im.size[1] - ImageChops.lighter(ImageChops.lighter(r, g), b).histogram()[0]


if __name__ == '__main__':
    card = draw()
    if '--write' in sys.argv:
        card.save(O / 'CARD.png')
        print('card written')
    else:
        n = difference(card)
        print(n, 'pixels differ')
        print('card: FAIL' if n else 'card: PASS')
        sys.exit(1 if n else 0)
