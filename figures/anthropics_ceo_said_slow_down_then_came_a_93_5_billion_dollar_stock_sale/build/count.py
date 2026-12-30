"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every passage in its document and counts the models again."""
import argparse
import csv
import datetime
import hashlib
import html
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = "Anthropic's CEO said slow down. Then came a $93.5 billion stock sale."
CARD = 'what, as on the card'
CALL = datetime.date(2026, 9, 12)


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(t).lower())


def plain(name, t):
    if name.endswith('.html'):
        t = re.sub(r'<[^>]+>', '', re.sub(r'(?s)<(script|style)\b.*?</\1>', ' ', t))
    if name in ('001.txt', '058.txt'):  # a court filing without margin numbers, page headers, its footnote and broken words
        keep = []
        for line in t.replace('\f', '\n').split('\n'):
            line = re.sub(r'^\s*\d{1,2}(?=\s|$)', '', line).strip()
            if line and not re.fullmatch(r'[\d\s]+', line) and not re.match(r'Case \d:26-cv-10693|\d:26-cv-10693-NC$|“Frontier” refers|CLASS ACTION COMPLAINT$|ANTHROPIC’S MOTION TO DISMISS$', line):
                keep.append(line)
        t = re.sub(r'frontier1', 'frontier', re.sub(r'-\n', '', '\n'.join(keep)))
    return html.unescape(t)


def check(args):
    M, S, X, Z = [draw_card.table(n) for n in ('the_moves', 'the_passages', 'the_six_models', 'other_days')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(M), len(S), len(X), len(Z)) == (9, 39, 6, 6), 'a row is missing')
    words = {r['key']: r['its words'] for r in S}
    address = {r['key']: r['address'] for r in S}
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE), 'headline or ALT')
    for r in M:
        k, what = r['key of the passage'], r[CARD]
        need(len(what.split()) <= 12, 'more than twelve words: '+what)
        need(address[k] == r['address'], 'a move with another document: '+what)
        need(f"| {r['move']} | {r['day']} | {r['who']} | {what} | [{r['document']}]({r['address']}) |" in page, 'a move on the page: '+what)
        need(what in alt, 'a move in the description: '+what)
        for q in re.findall('“([^”]+)”', what):
            need(flat(q) in flat(words[k]), 'the card quotes what the passage does not say: '+q)
        for n in re.findall(r'\$[\d.]+ billion', what):
            need(n in words[k], 'the card has another sum: '+n)
    for r in Z:
        k, what = r['key of the passage'], r['what']
        need(address[k] == r['address'] and f"| {r['day']} | {r['who']} | {what} | [{r['document']}]({r['address']}) |" in page, 'another day on the page: '+what)
        for x in re.findall('“([^”]+)”', what):
            need(flat(x) in flat(words[k]), 'a day quotes what the passage does not say: '+x)
        for n in re.findall(r'\$[\d.]+ billion', what):
            need(n in words[k], 'a day has another sum: '+n)
    for r in X:
        need(f"| {r['day']} | {r['model']} | {r['days after the call']} |" in page and ' '.join(r['model'].split()[1:3]) in alt, 'a model on the page')
    need('from November to January' in words['delay'] and 'significantly greater capabilities' in words['law'], 'the delay to January or the much stronger model')
    need('more than a month' in words['s1delay'] and flat('collaborating with governments and does not describe our own') in flat(words['turn']), 'the two passages for investors')
    need(words['turn'] in alt and words['turn'] in page and words['s1delay'].split(' to allow')[0] in alt and words['s1delay'] in page, 'a passage is cut')
    need('60 to 90 days' in words['law'] and 'at least six weeks' in words['delay'], 'the delay or the waiting period')
    days = [datetime.date.fromisoformat(r['day']) for r in X]
    need([(d-CALL).days for d in days] == [int(r['days after the call']) for r in X] and max(days) == datetime.date(2026, 12, 21), 'the days of the models')
    need(sum(d <= datetime.date(2026, 11, 9) for d in days) == 4 and (max(days)-CALL).days == 100, 'four by November 9, six in a hundred days')
    said = [flat(x) for x in words.values()]
    for name, t in (('the page', page), ('the limits', limits), ('the description', alt)):
        for q in re.findall(r'"([^"]+)"', t)+re.findall('“([^”]+)”', t):
            need(any(flat(q) in w for w in said) or q.startswith('We Must Pace the Frontier'), name+' quotes what is in no table: '+q[:60])
        for n in re.findall(r'\$[\d.]+ (?:billion|million)', t):
            need(n in ('$1.96 billion', '$2 billion') or any(n in w for w in words.values()), name+' has a sum that is in no table: '+n)
        need(not re.search(r'\b(lied|hid|bribed|fraud)\b', t, re.I), name+' says too much')
    need(round(23648646*83/1e9, 2) == 1.96, 'the part of the founders')
    need(7*3378378 == 23648646 and round((980e6+147e6)*83/1e9, 1) == 93.5, 'the seven founders or the whole sale')
    need(all(x in page for x in ('1. **The call was for all the leading AI companies.**', 'called for a slower pace in AI, for all the leading AI companies', 'delayed the training of a new model by more than a month', 'renewed the pledge on the first day of trading', 'signed, not paid', 'would bind Anthropic, too', 'is not proven')), 'a limit is missing')
    need(not re.search(r'never said that Anthropic|biggest on record,', page+alt), 'a sentence that a reader found wrong is back')
    need('law would bind Anthropic, too' in alt and 'made for the sale' in alt, 'a limit is missing in the description')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {n: flat(plain(n, (args.papers/n).read_text(encoding='utf-8', errors='replace'))) for n in {r['saved file'] for r in S}}
        for r in S:
            need(flat(r['its words']) in text[r['saved file']], r['saved file']+': '+r['its words'][:60])
        # the second way: the models out of the release notes, day by day, without the table
        notes = re.sub(r'\s+', ' ', plain('x.html', (args.papers/'release_notes.html').read_text(encoding='utf-8', errors='replace')))
        month = 'January|February|March|April|May|June|July|August|September|October|November|December'
        marks = [(m.start(), datetime.datetime.strptime(m[0], '%B %d, %Y').date()) for m in re.finditer(rf'(?:{month}) \d{{1,2}}, 20\d\d(?=\s*We)', notes)]+[(len(notes), None)]
        found = set()
        for (a, d), (b, _) in zip(marks, marks[1:]):
            for m in re.finditer(r"We['’]ve (?:also )?launched Claude (Opus|Sonnet|Haiku|Fable) (\d(?:\.\d)?)", notes[a:b]):
                if CALL < d <= datetime.date(2026, 12, 21):
                    found.add((d.isoformat(), f'Claude {m[1]} {m[2]}'))
        need(found == {(r['day'], ' '.join(r['model'].split()[:3])) for r in X}, f'the release notes give other models: {sorted(found)}')
        print(len(S), 'passages found in their documents; the release notes give the same six models.')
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
