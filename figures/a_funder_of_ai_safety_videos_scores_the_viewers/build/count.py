"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation and counts again in the saved documents."""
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
OLD, NOW = 'audience score, post of Sept. 12, 2025', 'audience score, table online on Dec. 30, 2026'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def text(p):
    s = p.read_text(encoding='utf-8-sig')
    if p.suffix == '.html':
        s = html.unescape(re.sub('<[^>]+>', ' ', re.sub(r'(?s)<(script|style|head).*?</\1>', ' ', s)))
    return re.sub(r'\s+', ' ', s).translate({0x2019: "'", 0x201c: '"', 0x201d: '"', 0xa0: ' '})


def papers(P, A, Q, N):
    T = {f: text(P[f]) for f in {r['saved file'] for r in Q}}
    for r in Q:
        s = T[r['saved file']]
        need(r['exact words'] in s and r['exact words']+'zz' not in s, 'quotation: '+r['exact words'][:60])
    with P['sheet.csv'].open(encoding='utf-8-sig', newline='') as f:
        v = [r[3] for r in csv.reader(f) if len(r) > 4 and r[3]]
    need(v[0].startswith('Qa') and v[1:] == [r[NOW] for r in A if r[NOW] != 'empty'] == ['1']*11, 'the table online today')
    raw = P['ms_cost_comments.html'].read_text(encoding='utf-8')
    need(len(set(re.findall(r'how-cost-effective-are-ai-safety/comment/(\d+)', raw))) == int(N['comments under the post']), 'the comments')
    print(len(Q), 'quotations found, the table of today and the comments counted again.')


def check(args):
    A, Q, C = [draw_card.table(n) for n in ('audience_scores', 'quotations', 'what_was_counted')]
    B = [r for r in A if r[OLD] != 'not in it']
    for r in B:
        a, f, m, q, v, c, per = [float(x) for x in (r[OLD], *list(r.values())[3:])]
        need(abs(a*f*m-q) < .006 and abs(v*q/c-per) <= .5, 'the row does not multiply through: '+r['channel'])
    N = {r['what']: r['count'] for r in C}
    v = [int(r[OLD]) for r in B]
    need(int(N['channels in the table of the post']) == len(B) == 10 and N['lowest and highest audience score in it'] == f'{min(v)} and {max(v)}' == '2 and 12', 'ten channels, 2 and 12')
    need(int(N['of these, audience score 1']) == sum(r[NOW] == '1' for r in A) == int(N['channels with an audience score in the table online today']), 'today')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# To this AI safety funder, the average viewer is a 1\n') and len(alt) < 1000, 'headline or ALT')
    for r in A:
        need('| '+' | '.join(list(r.values())[:3])+' |' in page, 'row on the page: '+r['channel'])
    for r in C:
        need('| '+' | '.join(r.values())+' |' in page, 'count on the page: '+r['what'])
    for q in re.findall(r'^> (.+)$', page, re.M):
        need(any(q in r['exact words'] for r in Q), 'quoted on the page only: '+q[:60])
    P = {}
    if args.papers:
        P = {digest(p): p for p in args.papers.iterdir() if p.is_file()}
    F = {}
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(r['sha256'] in P, 'no saved document with this hash: '+r['file'])
                F[r['file']] = P[r['sha256']]
    if args.papers:
        papers(F, A, Q, N)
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
