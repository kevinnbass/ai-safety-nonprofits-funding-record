"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its document and counts again."""
import argparse
import csv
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
TITLE = '# An AI safety group put up $250,000 to "engage storytellers"\n'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(s):
    s = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', s)
    s = html.unescape(re.sub(r'<[^>]+>', ' ', s))
    return re.sub(r'\s+', ' ', s).replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"').strip()


def check(args):
    Q, G, C = [draw_card.table(n) for n in ('quotations', 'gifts_to_pathos_labs', 'what_was_counted')]
    q = {r['what']: r['exact words'] for r in Q}
    n = {r['what']: int(r['number']) for r in C}
    need(len(q) == len(Q) == 18 and len(G) == 5, '18 quotations, 5 gifts')
    need(q['the sum'] == 'Amount recommended $250,000.00' and '77% of showrunners and writers' in q['the 77%'], 'the sum and the 77%')
    total = {k: sum(int(r['dollars']) for r in G if k in r['giver']) for k in ('Soros', 'Omidyar')}
    need(total == {'Soros': 100000, 'Omidyar': 405544} == {'Soros': n['dollars of the Foundation to Promote Open Society'], 'Omidyar': n['dollars of Omidyar Network']}, 'the gifts')
    need(n['gifts of the two givers to Pathos Labs'] == len(G), 'the number of gifts')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith(TITLE) and len(alt) < 1000 and '$100,000' in alt and '$405,544' in alt and '$405,544' in page, 'headline or ALT')
    for r in Q:
        need(f"| {r['what']} | {r['planner']} | \"{r['exact words']}\" | " in page, 'quotation on the page: '+r['what'])
    for r in G:
        need(f"({r['address']}) | {int(r['dollars']):,} | {r['purpose as the return prints it']} |" in page, 'gift on the page')
    for r in C:
        need(f"| {r['what']} | {int(r['number']):,} | {r['rule']} |" in page, 'count on the page: '+r['what'])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        S = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    for r in S:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        T = {r['file']: flat((args.papers/r['file']).read_text(encoding='utf-8')) for r in S if r['file'].endswith('.html')}
        for r in Q:
            t = re.sub(r' ([.,])', r'\1', T[r['file']])
            need(r['exact words'] in t and r['exact words']+'zz' not in t, 'quotation: '+r['what'])
        t = T['popshift_ai_experts.html']
        need((len(re.findall('Expert in:', t)), t.count('Future of Life Institute')) == (n["people on PopShift's list of AI experts"], n['of them from the Future of Life Institute']), 'the experts, counted again')
        L = [x.split('\t') for x in (args.papers/'lake_gifts_to_pathos_labs.tsv').read_text(encoding='utf-8').splitlines() if x and x[0] != '#']
        two = sorted((x[2], x[5], x[6].lower()) for x in L if 'omidyar' in x[0].lower() or 'open society' in x[0].lower())
        need(two == sorted((r['number of the return'], r['dollars'], r['purpose as the return prints it'].lower()) for r in G), 'the gifts, counted again')
        print(len(Q), 'quotations found, the experts and', len(two), 'gifts counted again.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, k = line.split('  ', 1)
        need(digest(ROOT/k) == a, k)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, OSError) as exc:
        sys.exit('count: FAIL: '+str(exc))
