"""Draws CARD.png out of tables/the_99_pages_of_2024.tsv and the_97_pages_of_2023.tsv, the four cuts and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, GREY, ACC, ACCT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#cfc9ba', '#c96442', '#9a3e20'
W, H = 3600, 4110
mx = 110
KICKER = "TIME MAGAZINE'S 100 MOST INFLUENTIAL PEOPLE IN AI"
HEAD = (('First the editor joined the donor.', 206, INK, 210), ('Then the donor joined the list.', 432, ACCT, 222))
SUB = "Cari Tuna, one of the biggest donors to AI safety, on Time's list of 2024. The editor had led the first list, of 2023."
STEPS = ((('Sept. 2023',), 'Time, on its first list.'),
         (('July 2024',), "The donor's group, on its staff page. It was called Open Philanthropy then. A reporter of the first list joined in the same month."),
         (('Sept. 5,', '2024'), "Time's second list."))


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    """pages, pages with a writer's name, notes, and pages by TIME Staff on the first list"""
    A, B = table('the_99_pages_of_2024.tsv'), table('the_97_pages_of_2023.tsv')
    staff = [r['page_on'] for r in A if r['writer_as_printed'] == 'TIME Staff']
    if staff != ['Cari Tuna']:
        raise ValueError('the page by TIME Staff')
    return len(A), len(A) - 1, sum(r['disclosure'] == 'yes' for r in A), sum(r['writer_as_printed'] == 'TIME Staff' for r in B)


def foot():
    n, named, notes, old = numbers()
    five = {5: 'five'}[old]
    return (f"Two other editors led the {2024} list, and no paper that we read says that the editor or the reporter had a hand in the page on Tuna.",
            f"{notes} of the {n} pages carry a disclosure note, {n - notes} don't. On the first list, {five} pages say TIME Staff. The 99 pages: read Dec. 27, 2026. Staff page: Nov. 24.",
            "Sources: Time, Sept. 7, 2023, and Sept. 5, 2024; Coefficient Giving (once Open Philanthropy), staff page.")


def draw():
    from PIL import Image, ImageDraw, ImageFont
    n, named, *_ = numbers()
    im = Image.new('RGB', (W, H), PAPER)
    D = ImageDraw.Draw(im)

    def font(name, size, weight):
        f = ImageFont.truetype(str(O / 'build' / 'fonts' / name), size)
        v = []
        for q in f.get_variation_axes():
            a = q['name'].decode() if isinstance(q['name'], bytes) else q['name']
            v.append(weight if 'eight' in a else min(max(size, q['minimum']), q['maximum']))
        f.set_variation_by_axes(v)
        return f

    serif = lambda s: font('newsreader.woff2', s, 640)
    sans = lambda s, w: font('inter.woff2', s, w)

    def para(x, y, t, f, width, fill, lh):
        cur = ''
        for z in t.split() + [None]:
            k = (cur + ' ' + (z or '')).strip()
            if z is None or D.textlength(k, font=f) > width:
                D.text((x, y), cur, font=f, fill=fill)
                y += lh
                cur = z
            else:
                cur = k
        return y

    def rule(y, title):
        D.line((mx, y, W - mx, y), fill=INK, width=5)
        D.text((mx, y + 26), title, font=sans(66, 700), fill=INK)

    D.text((mx, 76), KICKER, font=sans(58, 600), fill=MUT)
    D.line((mx, 166, W - mx, 166), fill=HAIR, width=4)
    for z, q, c, size in HEAD:
        if D.textlength(z, font=serif(size)) > W - 2 * mx:
            raise ValueError(f'the headline is too wide: {D.textlength(z, font=serif(size))}')
        D.text((mx, q), z, font=serif(size), fill=c)
    para(mx, 742, SUB, sans(62, 400), W - 2 * mx, SEC, 76)
    # ---- panel 1, the days
    y = 850
    rule(y, '1  In the order of the days')
    y += 156
    cx, cw = 900, W - mx - 900

    def cut(name, width):
        c = Image.open(O / 'build' / name).convert('RGB')
        return c.resize((width, round(c.size[1] * width / c.size[0])), Image.LANCZOS)

    for k, ((day, label), files) in enumerate(zip(STEPS, (('cut_2023.png',), ('cut_staff.png',), ('cut_masthead.png', 'cut_tuna.png')))):
        last = k == 2
        cuts = [cut(f, cw) for f in files]
        h = sum(c.size[1] for c in cuts)
        top = y
        for c in cuts:
            im.paste(c, (cx, y))
            y += c.size[1]
        D.rectangle((cx - 2, top - 2, cx + cw + 1, top + h + 1), outline=ACC if last else HAIR, width=8 if last else 4)
        if last:
            D.rectangle((mx, top, mx + 16, top + h), fill=ACC)
        for i, z in enumerate(day):
            D.text((mx + (48 if last else 0), top - (6 if last else 14) + i * 176), z, font=serif(176 if last else 132), fill=ACCT if last else INK)
        if last:
            D.text((mx + 48, top + 376), label, font=sans(56, 600), fill=ACCT)
            y += 50
        else:
            y = para(cx, y + 14, label, sans(56, 400), cw, SEC, 70) + 38
    # ---- panel 2, one square a page
    rule(y, f"2  Who wrote the page? One square for each of the {n} pages on the second list")
    y += 142
    cols, s, gap = 11, 112, 16
    for i in range(n):
        a, b = mx + (i % cols) * (s + gap), y + (i // cols) * (s + gap)
        D.rectangle((a, b, a + s, b + s), fill=GREY if i < n - 1 else ACC)
    end = y + (n // cols) * (s + gap) - gap
    x = mx + cols * (s + gap) + 70
    for num, q, c, big, small in ((str(named), y - 4, INK, "a writer's name", None), (str(n - named), end - 420, ACCT, '"TIME Staff"', 'Cari Tuna')):
        D.text((x, q), num, font=serif(520), fill=c)
        t = x + 690
        D.text((t, q + (282 if small is None else 162)), big, font=serif(160), fill=c)
        if small:
            D.text((t, q + 326), small, font=sans(96, 700), fill=c)
    y = end + 50
    # ---- the foot
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    a, b, c = foot()
    y = para(mx, y + 26, a, sans(52, 600), W - 2 * mx, INK, 68)
    y = para(mx, y + 4, b, sans(48, 400), W - 2 * mx, SEC, 62)
    y = para(mx, y + 4, c, sans(48, 600), W - 2 * mx, SEC, 60)
    print('the last line ends at', round(y), 'of', H)
    if y >= H - 25:
        raise ValueError(f'the card is too long: {y}')
    return im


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
        k = difference(card)
        print(k, 'pixels differ')
        print('card: FAIL' if k else 'card: PASS')
        sys.exit(1 if k else 0)
