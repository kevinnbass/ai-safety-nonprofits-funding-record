"""Check tables, page, card and all pixels. --papers FOLDER looks up every quotation in its saved page."""
import argparse
import csv
import hashlib
import html
import re
import sys
from datetime import date
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = 'Superhuman AI was due by 2000, then by 2020. New date: 2027.'
TODAY = date(2026, 12, 30)


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(t).lower())


def day(s):
    m = re.fullmatch(r'(?:(\w+) )(?:(\d+), )?(\d{4})', s)
    months = 'January February March April May June July August September October November December'.split()
    return date(int(m[3]), months.index(m[1])+1, int(m[2] or 28))


def check(args):
    C, N, X = [draw_card.table(n) for n in ('the_calendar', 'the_next_dates', 'other_passages')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(C), len(N), len(X)) == (5, 9, 25), 'a row is missing')
    gone, still = [r for r in C if r['state'] == 'passed'], [r for r in C if r['state'] == 'open']
    need((len(gone), len(still)) == (2, 3), 'two passed, three open')
    over = [day(r['the date']) for r in gone]
    need(over == sorted(over) and over[-1] < TODAY, 'a date that has not passed')
    need([r['leaf year'] for r in gone] == [str(x.year) for x in over] == re.findall(r'\d{4}', TITLE)[:2], 'the passed years')
    need(still[0]['who'] == 'Vernor Vinge' and still[0]['leaf year'] == '2030' and '2030' in still[0]['the sentences around it'], "Vinge's outer date")
    need(all(r['leaf year'] == '2027' == re.findall(r'\d{4}', TITLE)[2] and '2027' in r['its words'] and '2027' in r['the date'] for r in still[1:]), 'the open year')
    need(len({r['who'] for r in C}) == 5, 'the people')
    odds = [int(x) for r in N for x in re.findall(r'(\d+)% -', r['its words'])]
    need(odds == [15, 15, 15] and any(r['the date'].startswith(str(sum(odds))+'%') for r in N), 'the odds')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE), 'headline or ALT')
    for r in C:
        need(r['its words'] in page and r['its words'] in alt and r['what it was'] in page, 'a date on the page: '+r['number'])
        need(r['address'] in page, 'an address on the page')
    for r in N:
        need(r['its words'] in page and r['address'] in page, 'a date left off the card: '+r['who'])
    said = [flat(r[c]) for r in C for c in ('its words', 'the sentences around it', 'what it was')] + [flat(r['its words']) for r in N+X]
    words_ok = {'agi', 'withinthirtyyears', 'ourfinalinvention', 'singularity', 'superhumanai', 'ultraintelligentmachine', 'powerfulai', 'aresearcher'}
    for name, words in (('the page', page), ('the limits', limits)):
        for line in words.splitlines():
            for quoted in re.findall(r'"([^"]+)"', line) if not re.match(r'(Said |> )', line) else []:
                need(flat(quoted) in words_ok or any(flat(quoted) in w for w in said), name+' quotes what is in no table: '+quoted[:60])
    for name, words in (('the page', page), ('the limits', limits), ('the description', alt)):
        need(not re.search(r'\b(lied|liar|fool|fools|everybody was wrong)\b', words, re.I), name+' says too much')
    need(all(x in page for x in ("doesn't prove the next one wrong", 'left 55% for later', 'it is still open', 'not a count of all', 'moved closer')), 'a limit is missing')
    need("doesn't show that the next date is wrong" in limits, 'a limit is missing')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text, n = {}, 0
        for r, cols in [(r, ('its words', 'the sentences around it')) for r in C]+[(r, ('its words',)) for r in N+X]:
            f = r['saved file']
            text.setdefault(f, flat((args.papers/f).read_text(encoding='utf-8', errors='replace')))
            for c in cols:
                need(flat(r[c]) in text[f], f+': '+r[c][:60])
                n += 1
        need(flat('Yudkowsky never said this sentence') not in ''.join(text.values()), 'control')
        print(n, 'passages found in', len(text), 'saved pages; a made-up sentence is not found.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for n, im in draw_card.pictures():
        with Image.open(ROOT/n) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+n)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, n = line.split('  ', 1)
        need(digest(ROOT/n) == a, n)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL — '+str(exc))
