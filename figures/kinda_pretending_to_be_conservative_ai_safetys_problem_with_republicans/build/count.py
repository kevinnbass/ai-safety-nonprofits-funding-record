"""Checks the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its document and counts the answers again."""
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
TITLE = '# "Kinda pretending to be" conservative: AI safety\'s problem with Republicans\n'
# the percentages in the company's own chart, in the post itself
CHART = {'Moderately progressive': 40.7, 'Strongly progressive': 29.2, 'Centrist': 11.9, 'Something else, in their own words': 9.12, 'Libertarian': 7.29, 'Moderately conservative': 1.22, 'Strongly conservative': 0.608}


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clean(s):
    s = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(script|style)\b.*?</\1>', ' ', s, flags=re.S)))
    return re.sub(r'\s+', ' ', s)


def answers(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.reader(f))[5:]


def check(args):
    Q, V, E = [draw_card.table(n) for n in ('quotations', 'political_views', 'effective_altruists_and_ai_safety')]
    page, limits = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md')]
    need(page.startswith(TITLE+'\n![') and len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1000, 'headline or ALT')
    for q in Q:
        need(q['exact words'] in page, 'not on the page: '+q['exact words'][:60])
    S, A, T = 'AI safety researchers', 'effective altruists', 'together'
    n = {r['political view']: (int(r[S]), int(r[A]), int(r[T])) for r in V}
    whole = n.pop('All answers')
    need(set(n) == set(CHART) and all(a+b == c for a, b, c in n.values()) and tuple(map(sum, zip(*n.values()))) == whole, 'the sums')
    for k, v in n.items():
        need(abs(100*v[2]/whole[2]-CHART[k]) < .051, "the company's own chart: "+k)
        need(f'| {k} | {v[0]} | {v[1]} | {v[2]} |' in page, 'the page: '+k)
    need([n['Moderately conservative'][i]+n['Strongly conservative'][i] for i in range(3)] == [4, 2, 6], 'six conservatives')
    c = {r['how close to AI safety, their own answer']: int(r[A]) for r in E}
    need(c.pop('All answers') == sum(c.values()) == whole[1], 'the effective altruists')
    far = sum(v for k, v in c.items() if "haven't really engaged" in k or "not really familiar" in k)
    need(f'{far} of the {whole[1]} effective altruists' in page, 'not engaged')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        docs = {f: clean((args.papers/f).read_text(encoding='utf-8')) for f in {q['file'] for q in Q}}
        for q in Q:
            need(q['exact words'] in docs[q['file']] and q['exact words']+'zz' not in docs[q['file']], 'not in the document: '+q['exact words'][:60])
        for f, k in (('alignment_data.csv', 0), ('ea_data.csv', 1)):
            R = answers(args.papers/f)
            need(len(R) == whole[k], 'answers in '+f)
            for v in CHART:
                m = sum(r[4] == v for r in R) if v != 'Something else, in their own words' else sum(r[4] not in CHART for r in R)
                need(m == n[v][k], f'{v} in {f}')
            if k:
                need(all(sum(r[7] == z for r in R) == m for z, m in c.items()), 'close to AI safety')
        print(len(Q), 'quotations found,', whole[2], 'answers counted again.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'picture differs: '+name)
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
