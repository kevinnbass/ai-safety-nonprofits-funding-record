"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its document and counts the words again."""
import argparse
import csv
import hashlib
import html
import json
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def text(p, page=''):
    if p.suffix == '.pdf':
        s = subprocess.run(['pdftotext', *(['-f', page, '-l', page] if page else []), str(p), '-'], capture_output=True, text=True, check=True).stdout
    else:
        s = re.sub(r'(?s)<(script|style|head)\b.*?</\1>', ' ', p.read_text(encoding='utf-8'))
        s = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'</?(a|em|strong|span)\b[^>]*>', '', s)))
    return re.sub(r'\s+', ' ', s.replace('\u200b', '')).replace('\u2019', "'")


def check(args):
    Q, C, B = [draw_card.table(n) for n in ('quotations', 'what_was_counted', 'class_and_memos')]
    page, limits = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md')]
    need(page.startswith("# A plan to halt America's top AI. Now they teach Congress.\n\n![") and len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1100, 'headline or ALT')
    K, N = {r['key']: r['exact words'] for r in Q}, {r['what']: int(r['number']) for r in C}
    need(len(K) == len(Q), 'keys')
    for r in Q:
        need(r['exact words'] in page, 'quotation on the page: '+r['key'])
    memos = [r for r in B if r['title of the memo'] != 'none']
    need([r['place among the memos'] for r in memos] == list('12345') and [r['place in the class'] for r in B] == list('1234567'), 'the order')
    need([r['topic of the class'] for r in B] == [K[f'class{i}'] for i in range(1, 8)] and [r['title of the memo'] for r in memos] == [K[f'memo{i}'] for i in range(1, 6)], 'the pairs')
    need((N['Topics of the class'], N['Memos for the new Congress'], N['Memos whose subject is a topic of the class'], N['Topics of the class without a memo']) == (len(B), 5, len(memos), len(B)-len(memos)), 'the count of the pairs')
    need(f"${N['Dollars awarded in May 2026']:,}" in page, 'the award on the page')
    for r in C:
        need(f"| {r['what']} | {int(r['number']):,} |" in page, 'the number on the page: '+r['what'])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        X = {k: text(args.papers/k[0], k[1]) for k in {(r['saved file'], r['page']) for r in Q}}
        for r in Q:
            s = X[r['saved file'], r['page']]
            need(r['exact words'] in s and r['exact words']+'zz' not in s, 'not in its document: '+r['key'])
        f = args.papers/'congressional-ai-fellowship.html'
        s, raw = X[f.name, ''].lower(), f.read_text(encoding='utf-8')
        for k, v in N.items():
            w = re.search(r'The words "(.+?)"', k)
            need(not w or s.count(w.group(1).lower()) == v, 'counted again: '+k)
        need(N['The words "Congress"'] > 0 and len(re.findall(r'href="[^"]*/research/', raw)) == N['Links to the plan or a memo'], 'the links')
        need(raw.count('<li><p') == N['Topics of the class'], 'the topics')
        home = (args.papers/'home.html').read_text(encoding='utf-8')
        need(len(re.findall(r'href="[^"]*/research/', home)) >= 6, 'the control: the front page has links to plan and memos')
        g = [r for r in json.loads((args.papers/'coefficient_giving_rows.json').read_text(encoding='utf-8')) if r['award_year'] == 2026]
        need([r['grant_amount'] for r in g] == [N['Dollars awarded in May 2026']], 'the award')
        info = subprocess.run(['pdfinfo', str(args.papers/'iaps_break_glass.pdf')], capture_output=True, text=True, check=True).stdout
        need(int(re.search(r'Pages:\s+(\d+)', info).group(1)) == N['Pages of the plan'], 'the pages of the plan')
        print(len(Q), 'quotations found, the words counted again.')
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
    except (ValueError, KeyError, AttributeError) as exc:
        sys.exit('count: FAIL: '+str(exc))
