"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its document and counts the ads again."""
import argparse
import csv
import hashlib
import html
import json
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
EQUAL = re.compile(r'(?i)[^.\n]*(veteran status|religion|protected (class|characteristic|veteran)|regardless of|strongly encourage applications|equal[- ]opportunity)[^.\n]*[.\n]')


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clean(s):
    s = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', s)
    s = re.sub(r'(?i)</?(p|div|li|h\d|br|ul|section)\b[^>]*>', ' ', s)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).replace('\u2019', "'")


def check(args):
    Q, B, A, T, S = [draw_card.table(n) for n in ('quotations', 'words_in_the_56_ads', 'all_56_ads', 'two_ads_of_the_group', 'six_states')]
    page, limits = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md')]
    need(page.startswith('# They want new AI frozen. First they need conservatives, churches and veterans.\n') and len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1000, 'headline or ALT')
    for r in Q:
        need(r['key'] in ('pay', 'sc_pay', 'place', 'movement', '350', 'teams', 'events', 'dir_ia', 'dir_nv') or r['exact words'] in page, 'quotation on the page: '+r['key'])
    K = {r['key']: r['exact words'] for r in Q}
    need(K['pay'] == K['sc_pay'] == 'Salary range: $60,000–$90,000.' and '$60,000 to $90,000 a year' in page, 'the pay')
    need('62 events in 32 states' in K['events'] and '62 events in 32 states' in page, 'the events')
    need(len(A) == 56, '56 ads')
    for r in B:
        k = r['words']
        need(k == 'zebra quartz' or int(r['ads that have them']) == sum(x[k] == 'yes' for x in A), 'count: '+k)
        need(re.search(r'\| '+k+r'[^|]*\| '+r['ads that have them']+r' \|', page), 'count on the page: '+k)
    c1, c2 = list(T[0])[2:]
    for r in T:
        need(f"| {r['word']} | {r[c1]} | {r[c2]} |" in page, 'two ads on the page: '+r['word'])
    need(len(S) == 6 and all(r['state'] in K['six'] and f"| {r['state']} | {r['what the documents show']} |" in page for r in S), 'six states')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        X = {f: clean((args.papers/f).read_text(encoding='utf-8')) for f in {r['file'] for r in Q}}
        for r in Q:
            need(r['exact words'] in X[r['file']] and r['exact words']+'zz' not in X[r['file']], 'not in its document: '+r['exact words'][:60])
        J = json.loads((args.papers/'ads_56.json').read_text(encoding='utf-8'))
        need([(j['group'], j['title'], j['address']) for j in J] == [(r['group'], r['title'], r['address']) for r in A], 'the 56 ads')
        for r in B:
            n = [j['group']+': '+j['title'] for j in J if r['words'] in (EQUAL.sub('\n', j['text']+'\n') if r['words'] in ('veterans', 'faith') else j['text']).lower()]
            need(len(n) == int(r['ads that have them']) and '; '.join(n) == r['which'], 'counted again: '+r['words'])
        for f, c in (('hic_nhia.html', c1), ('hic_sc2.html', c2)):
            s = X[f].lower()
            s = s[s.index('about the role'):]
            s = s[:s.index('benefits include')]
            need(all(len(s.split(r['word']))-1 == int(r[c]) for r in T), 'counted again in '+f)
        need('freeze' not in X['hic_stiowa.html'].lower() and 'farm' in X['hic_stiowa.html'].lower(), 'the page for Iowa')
        print(len(Q), 'quotations found, 56 ads and the two ads of the group counted again.')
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
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL: '+str(exc))
