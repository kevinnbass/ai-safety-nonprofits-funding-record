"""Draws CARD.png out of the tables, the photographed passage and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5400
mx = 110
KICK = 'PROMETHEUS SCIENCE BOWL, A QUIZ FOR MIDDLE AND HIGH SCHOOL, 2022 AND 2023'
HEAD = ('They asked schoolkids why an AI', 'would fight its kill switch.')
FOOT = ("The quiz was free, teams signed up, and it named its givers itself: Open Philanthropy, now Coefficient Giving, and Sam Bankman-Fried's Future Fund. Five of six questions are math and science, and some of the 360 are plain biology or astronomy. It holds no tournaments now. "
        "The $10.9 million are nine awards whose pages name nobody older than high school students, the quiz among them. Awards are not payments. For the camp the donor names its good opinion of the teachers first.")
SOURCES = "Sources: the quiz's 45 published packets and its page on its goals; Open Philanthropy's own file of its awards and its page of May 2016 on the camp SPARC."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    v = lambda t: float(t.strip('$').replace(',', ''))
    S, A = table('the_questions_by_subject.tsv'), table('the_awards.tsv')
    if sum(int(r['questions']) for r in S) != 2158 or sum(int(r['questions']) for r in S if r['subject'] in ('X-Risk', 'Longtermism')) != 360:
        raise ValueError('the questions')
    if [sum(v(r['dollars']) for r in A if r['nobody_older_than_high_school'] == 'yes'), sum(v(r['dollars']) for r in A if r['kind'] == 'essay contest'), sum(v(r['dollars']) for r in A if r['kind'] == 'the quiz')] != [10891775, 344852, 97500]:
        raise ValueError('the awards')
    return S


def draw():
    from PIL import Image, ImageDraw, ImageFont
    subjects = numbers()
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

    NAVY, GREY2 = '#1f3b57', '#b9b3a4'

    def photo(y, name, k=1.0):
        with Image.open(O / 'build' / 'crops' / name) as f:
            p = f.convert('RGB')
        w = (full - 50) * k
        p = p.resize((round(w), round(w * p.size[1] / p.size[0])), Image.LANCZOS)
        D.rectangle((mx, y, W - mx, y + p.size[1] + 48), fill='#ffffff', outline=HAIR, width=4)
        im.paste(p, (mx + 25, y + 24))
        return y + p.size[1] + 48

    # panel 1: the question, and the right answer
    title(y, '1  A question of 2023 with its answer, photographed from the quiz')
    y = photo(y + 124, 'kill.png', .86) + 50

    # panel 2: one in six
    title(y, '2  One in six of its 2,158 questions stands under "X-Risk" or "Longtermism"')
    y += 142
    n = sum(int(r['questions']) for r in subjects)
    x = mx
    names = {'Earth and Space': 'Earth, space'}
    for r in subjects:
        w = full * int(r['questions']) / n
        hot = r['subject'] in ('X-Risk', 'Longtermism')
        D.rectangle((x, y, x + w - (0 if r['subject'] == 'X-Risk' else 5), y + 130), fill=ACC if hot else '#cfcabc')
        if not hot:
            mid(x + w / 2, y + 40, names.get(r['subject'], r['subject']), sans(48, 500), INK)
        x += w
    mid(mx + full * 180 / n, y + 40, 'X-Risk, Longtermism', sans(48, 700), '#ffffff')
    y += 130 + 48

    # panel 3: one donor
    title(y, "3  One donor: Dustin Moskovitz's group, Open Philanthropy")
    y += 134
    for big, t in (('The quiz', '$97,500, awarded in February 2022.'), ('The book', "$344,852 for an essay contest on The Precipice. The quiz asked for that book's most pressing threat: AI."), ('The reading list', 'One text is called "Why an AI takeover is likely". It was written by somebody at Open Philanthropy.'), ('High schoolers', '$10.9 million for camps, courses, scholarships and this quiz.')):
        D.text((mx, y - 4), big, font=serif(82), fill=ACCT)
        y = max(para(mx + 700, y + 8, t, sans(54, 500), full - 700, INK, 70), y + 78) + 26
    y += 14
    D.text((mx, y), "What it expected of a summer camp for high schoolers, on its own page of 2016:", font=sans(50, 700), fill=SEC)
    y = photo(y + 78, 'why.png') + 34
    y += 14
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 28, FOOT, sans(46, 400), W - 2 * mx, MUT, 59) + 6
    y = para(mx, y, SOURCES, sans(46, 600), W - 2 * mx, SEC, 59)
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
