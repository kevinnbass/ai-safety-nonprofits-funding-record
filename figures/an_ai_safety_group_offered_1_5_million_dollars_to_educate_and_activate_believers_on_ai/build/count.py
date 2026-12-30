"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its saved document and counts again."""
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


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clean(p):
    s = re.sub(r'(?is)<(script|style|noscript|svg)\b.*?</\1>', ' ', p.read_text(encoding='utf-8', errors='replace'))
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).replace('\u2019', "'").replace('\u200b', '')


def check(args):
    Q, P, C = [draw_card.table(n) for n in ('quotations', 'projects_16', 'counted')]
    n = {r['what']: int(r['number']) for r in C}
    total = {k: sum(int(r['dollars recommended']) for r in P if k in ('all', r['in the text'])) for k in ('all', 'yes', 'no')}
    need(len(P) == n['projects with an amount'] == 16, '16 projects')
    need([total[k] for k in ('all', 'yes', 'no')] == [n['dollars recommended, '+k] for k in ('all projects', 'the six in the text', 'the other ten')], 'the sums')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# An AI safety group offered $1.5 million to "educate and activate" believers\n') and len(alt) < 1100, 'headline or ALT')
    need(all(f'${v:,}' in page for v in total.values()) and f"${total['all']:,}" in alt, 'the sums on the page')
    for r in P:
        need(f"| ${int(r['dollars recommended']):,} | \"{r['exact words of its summary']}\" |" in page, 'the page: '+r['project'])
    text = ' '.join(q['exact words'] for q in Q)+' '.join(r['exact words of its summary'] for r in P)+' Amount recommended '
    for s in re.findall(r'^> (.+)$', page, re.M)+re.findall(r'"([^"\n]{12,})"', page.split('\n', 1)[1]):
        need(s in text or s.lower() == 'educate and activate', 'quotation on the page without a row: '+s)
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        S = {r['address']: r for r in csv.DictReader(f, delimiter='\t')}
    need({q['address'] for q in Q} == set(S), 'the documents')
    if args.papers:
        T = {}
        for a, r in S.items():
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
            T[a] = clean(args.papers/r['file'])
        for q in Q:
            need(q['exact words'] in T[q['address']], 'quotation: '+q['exact words'][:60])
            need(q['exact words']+'zz' not in T[q['address']], 'control')
        call = T['https://futureoflife.org/grant-program/rfp-on-religious-projects/']
        got = {}
        for part in call[call.index('Recipients Project title'):call.index('Request for Proposal I.')].split('Project title ')[1:]:
            name, rest = part.split(' Amount recommended $', 1)
            got[name] = (int(rest.split('.', 1)[0].replace(',', '')), rest.split('Project Summary ', 1)[1])
        need(set(got) == {r['project'] for r in P}, 'the recipients')
        for r in P:
            need(got[r['project']][0] == int(r['dollars recommended']) and r['exact words of its summary'] in got[r['project']][1], 'recipient: '+r['project'])
        words = call[call.index('Request for Proposal I.'):call.index('Our other grant programs')].lower()
        for what, w in (('words that begin with educat', r'\beducat'), ('words that begin with activat', r'\bactivat'), ('grassroots', r'\bgrassroots\b'), ('red lines', r'\bred lines\b')):
            need(len(re.findall(w, words)) == n['the call: '+what], 'counted again: '+what)
        print(len(Q), 'quotations found, 16 recipients and', len(C), 'numbers counted again.')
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
