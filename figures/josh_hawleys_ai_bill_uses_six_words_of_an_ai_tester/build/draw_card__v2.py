"""Draws CARD__v2.png and three previews from tables/the_passages.tsv."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, L, RR = 3600, 100, 3500
PAPER, INK, SEC, RULE, RUST, MARK = '#faf9f5', '#141413', '#4a4843', '#cfc9bb', '#b23a14', '#ffe27a'
SAME = 'hiding its true capabilities and objectives'
TITLE = ('Josh Hawley’s 2025 AI bill uses', 'six words of an AI tester.')
# the panel of the later and earlier words: day, who, key of the passage, first and last word shown, the part to underline
OTHERS = [('Nov. 2024', 'Report by Apollo Research and others', 'scheming_first', 'hiding their true capabilities and objectives', 'capabilities and objectives'),
          ('July 2026', 'A House bill, by Maloy and Jacobs', 'scheming_house', 'Hiding a capability or objective', 'capability or objective'),
          ('Sept. 2026', 'A bill by Bernie Sanders', 'scheme_ban', 'The capacity to scheme, deceive', 'scheme, deceive'),
          ('Sept. 2026', 'Head of Apollo Research, to the Senate', 'apollo_again', 'concealing their true capabilities or intentions', 'true capabilities or intentions'),
          ('Sept. 2026', 'Hawley, introducing Apollo Research', 'hawley_intro', 'specializing in AI scheming behaviors', 'scheming behaviors')]
DOES = [('Test', 'The Energy Department tests the biggest AI models. Scheming is on its list.', 'incident', 'scheming behavior'),
        ('No release', 'A developer that stays out of the tests can’t release the model for use across state lines or abroad.', 'no_release', 'No person may deploy an advanced artificial intelligence system for use in interstate or foreign commerce unless'),
        ('$1 million a day', 'That is the lowest fine.', 'fine', 'not less than $1,000,000 per day')]
LINE = [('Hawley’s bill', 'Above it, test duties begin. Not passed.', 'size'),
        ('California’s law', 'Above it, the rules for the most powerful AI begin.', 'compute_ca'),
        ('New York’s law', 'The same, from January 1, 2027.', 'compute_ny')]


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
    im = Image.new('RGB', (W, 5000), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size, w=550, c=INK, a='l', serif=False):
        need(size >= 40, 'too small: '+s)
        n = d.textlength(s, font=font(size, w, serif))
        need(x+n <= RR+5 if a == 'l' else x-n >= L, 'too wide: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return n

    def lines(s, size, width, w, serif):
        out, line = [], ''
        for z in s.split():
            if line and d.textlength(line+' '+z, font=font(size, w, serif)) > width:
                out.append(line)
                line = z
            else:
                line = (line+' '+z).strip()
        return out+[line]

    def para(x, y, s, size, width, w=450, c=INK, lh=1.2, serif=False, most=9):
        ls = lines(s, size, width, w, serif)
        need(len(ls) <= most, 'too long: '+s)
        for z in ls:
            t(x, y, z, size, w, c, serif=serif)
            y += size*lh
        return y-size*lh

    def marked(x, y, before, size, width):
        """a passage whose last words are the six shared ones, on yellow"""
        words, n = (before+' '+SAME).split(), len(SAME.split())
        f, line, ls = font(size, 500, True), [], []
        for i, z in enumerate(words):
            if line and d.textlength(' '.join(words[line[0]:i+1])+'”', font=f) > width:
                ls.append(line)
                line = []
            line.append(i)
        ls.append(line)
        for line in ls:
            on = [i for i in line if i >= len(words)-n]
            s = ' '.join(words[i] for i in line)
            if on:
                pre = ' '.join(words[i] for i in line if i not in on)
                x1 = x+(d.textlength(pre+' ', font=f) if pre else 0)
                d.rectangle((x1-8, y-size*.8, x+d.textlength(s, font=f)+8, y+size*.26), fill=MARK)
            t(x, y, s+('”' if line[-1] == len(words)-1 else ''), size, 500, serif=True)
            y += size*1.24
        return y

    q = {r['key']: r for r in table('the_passages')}

    def has(key, words):
        need(words.lower() in q[key]['its words'].lower(), 'not in its passage: '+words)
        return words

    has('scheming_def', SAME)
    has('scheming_bill', SAME)
    y = 235
    t(L, y, TITLE[0], 212, 600, serif=True)
    y += 212
    t(L, y, TITLE[1], 212, 600, RUST, serif=True)
    y += 122
    t(L, y, 'They explain what “scheming” is: an AI deceives the people who build it or run it.', 78, 500, SEC)
    # 1 the two passages
    y += 62
    top, mid, tall = y, 1800, 1190
    d.rectangle((L, top, RR, top+tall), fill='#ffffff', outline=RULE, width=4)
    d.line((mid, top+45, mid, top+tall-180), fill=RULE, width=4)
    has('scheming_def', 'covertly pursues misaligned goals,')
    has('scheming_bill', 'to deceive human designers or operators, including by')
    for x, who, day, b in ((L+55, 'The AI tester', 'Apollo Research, report of December 2024', '“… covertly pursues misaligned goals,'),
                           (mid+55, 'The bill', 'Senators Hawley and Blumenthal, September 2025', '“… to deceive human designers or operators, including by ...')):
        t(x, top+112, who, 96, 720)
        t(x, top+196, day, 62, 500, SEC)
        marked(x, top+348, b, 124, 1590)
    d.line((L+55, top+tall-142, RR-55, top+tall-142), fill=RULE, width=4)
    t(L+55, top+tall-52, 'The bill’s definition is wider. The bill doesn’t say where the six words come from.', 74, 620)
    y = top+tall+120
    # 2 the same idea elsewhere
    t(L, y, '“Scheming”, before and after the bill', 88, 720)
    y += 36
    for day, who, key, words, part in OTHERS:
        d.line((L, y, RR, y), fill=RULE, width=3)
        y += 88
        t(L, y, day, 64, 500, SEC)
        t(L+400, y, who, 64, 600)
        has(key, words)
        x, before = 1930, '“'+words[:words.index(part)]
        x += d.textlength(before, font=font(74, 500, True))
        d.rectangle((x-6, y+16, x+d.textlength(part, font=font(74, 500, True))+4, y+24), fill=RUST)
        t(1930, y, '“'+words+'”', 74, 500, serif=True)
        y += 42
    d.line((L, y, RR, y), fill=INK, width=6)
    # 3 what the bill does, 4 the line
    y += 112
    left, right = y, y
    t(L, left, 'What the bill orders', 88, 720)
    left += 40
    for head, what, key, words in DOES:
        has(key, words)
        d.line((L, left, 1700, left), fill=RULE, width=3)
        t(L, left+104, head, 104, 640, RUST, serif=True)
        left = para(L, left+186, what, 62, 1590, 500, most=2)+46
    X = 1860
    t(X, right, 'Which AI is big enough to count?', 88, 720)
    right += 40
    d.line((X, right, RR, right), fill=RULE, width=3)
    need('10\\26\\' in q['size']['its words'] and '10^26' in q['compute_ca']['its words'] and '10º26' in q['compute_ny']['its words'], 'one line in three texts')
    t(X, right+98, f'{10**26:,}', 84, 640, RUST, serif=True)
    right = para(X, right+180, 'More calculations than that to train it. All three say so:', 58, 1640, 500, SEC, most=2)+42
    for who, what, key in LINE:
        t(X, right+52, who, 64, 680)
        right = para(X+560, right+52, what, 60, 1080, 500, most=2)+26
    has('compute_def', 'an imperfect proxy for risk')
    para(X, right+66, 'GovAI, which argued for such lines, calls the count “an imperfect proxy for risk”.', 60, 1640, 500, serif=True, most=2)
    right += 66+72
    y = max(left, right)+34
    d.line((L, y, RR, y), fill=INK, width=6)
    y += 74
    y = para(L, y, 'The report was public. The bill names no company. Some rules of California and New York are only for companies with more than $500 million a year. Apollo Research worked under a nonprofit in 2024 and is a company now.', 56, 3400, 520, lh=1.25)
    y += 70
    t(L, y, 'Sources: the bills, the laws, two reports, the testimony and the transcript of Sept. 30, 2026, all linked on the page. The marks are mine.', 48, 450, SEC)
    h = int(y+60)
    print('height', h, round(h/W, 3))
    need(h <= W*1.2, 'too high: %d' % h)
    return im.crop((0, 0, W, h))


def pictures():
    im = draw()
    yield 'CARD__v2.png', im
    for w in (1000, 430, 390):
        yield f'preview{w}__v2.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__':
    if '--write' in sys.argv:
        for n, im in pictures():
            im.save(ROOT/n, optimize=False)
