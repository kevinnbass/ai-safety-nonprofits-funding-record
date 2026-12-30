"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation and reads the numbers again in the saved documents."""
import argparse
import csv
import hashlib
import html
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
COLS = ('guardrails, % yes', 'regulations, % yes', 'a slowdown, % yes', 'guardrails minus slowdown, points')


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def text(p):
    if p.suffix == '.pdf':
        s = subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, check=True).stdout.decode('utf-8')
    else:
        s = p.read_text(encoding='utf-8-sig')
        if p.suffix == '.html':
            s = html.unescape(re.sub('<[^>]+>', ' ', re.sub(r'(?s)<(script|style|head).*?</\1>', ' ', s)))
    return re.sub(r'\s+', ' ', s).translate({0x2019: "'", 0x2bc: "'", 0x201c: '"', 0x201d: '"', 0xfb00: 'ff'})


def papers(folder, R, Q, C):
    T = {f: text(folder/f) for f in {r['saved file'] for r in Q}}
    for r in Q:
        need(r['exact words'] in T[r['saved file']] and r['exact words']+'zz' not in T[r['saved file']], 'quotation: '+r['exact words'][:60])
    memo = T['athena_nov_memo.txt']
    part = memo[memo.index('Total support Share who'):memo.index('Net support')]
    # the memo's order: regulations, guardrails, slowdown; first all adults, then the six states
    for r in R:
        v = [int(n) for n in re.search(re.escape(r['group'])+r' ((?:\d+% ?){6})', part).group(1).replace('%', '').split()]
        v = v[:3] if r['asked'] == 'US adults' else v[3:]
        need([int(r[k]) for k in COLS[:3]] == [v[1], v[0], v[2]], 'the memo has another number: '+r['group'])
    P = {r['who says it']+', '+r['day of the document']: T[r['saved file']].lower() for r in Q if r['who says it'] == "Independent Women's Voice"}
    n = 0
    for r in C:
        if r['where'] in P:
            need(P[r['where']].count(r['what']) == int(r['count']), 'counted again: '+r['what'])
            n += 1
    need(n == 3 and 'zebra' not in ' '.join(P.values()), 'three word counts and the control')
    print(len(Q), 'quotations found,', len(R)*3, 'numbers read again,', n, 'word counts made again.')


def check(args):
    R, Q, C = [draw_card.table(n) for n in ('three_words_by_group', 'quotations', 'what_was_counted')]
    need(len(R) == 12 and all(int(r[COLS[0]])-int(r[COLS[2]]) == int(r[COLS[3]]) for r in R), 'the subtraction')
    V = {(r['asked'], r['group']): [int(r[k]) for k in COLS] for r in R}
    need(V['US adults', 'Trump 2024 voters'] == [77, 69, 59, 18] and V['US adults', 'Harris 2024 voters'] == [89, 88, 85, 4], 'the six bars')
    for s in ('US adults', 'six battleground states'):
        need(max((v[3], g) for (a, g), v in V.items() if a == s)[1] == 'Trump 2024 voters', 'the largest gap')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# The word that loses Trump voters on AI rules\n') and len(alt) < 1000, 'headline or ALT')
    for r in R:
        need('| '+' | '.join([r['asked'], r['group']]+[r[k] for k in COLS])+' |' in page, 'row on the page: '+r['group'])
    for r in C:
        need('| '+' | '.join((r['where'], r['what'], r['count']))+' |' in page, 'count on the page: '+r['what'])
    for q in re.findall(r'^> (.+)$', page, re.M):
        need(any(q in r['exact words'] for r in Q), 'quoted on the page only: '+q[:60])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        papers(args.papers, R, Q, C)
    for link in re.findall(r'\]\((?!<?https?:)([^)#]+)[^)]*\)', page+limits):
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
