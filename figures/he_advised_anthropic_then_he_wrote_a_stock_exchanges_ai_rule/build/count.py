"""Check the 153 pages, the days, the quotations, the page, the papers and all image pixels."""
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
ROOT = Path(__file__).resolve().parent.parent


def equal(a, b, what):
    if a != b:
        raise ValueError(f'{what}: {str(a)[:160]} / {str(b)[:160]}')


def rows(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check(args):
    R, L = rows('pages_of_the_filing'), rows('timeline')
    n = ('Anthropic', 'OpenAI', 'METR', 'Eric Ries')
    equal([int(r['page']) for r in R], list(range(1, 154)), 'the pages')
    equal([int(r['page']) for r in R if int(r['Anthropic'])], [5, 7, 8, 35, 75, 76, 77, 78, 106], 'Anthropic')
    equal(sum(int(r['Eric Ries']) for r in R), 0, 'Eric Ries')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# He advised Anthropic. Then he wrote a stock exchange\u2019s AI rule.', 'headline')
    equal((limits.startswith('# What this page does not show\n'), len(alt) < 1000), (True, True), 'limits, alt')
    if args.papers:
        import subprocess
        t = subprocess.run(['pdftotext', str(args.papers/'the_whole_filing_rule_text_on_pages_145_to_153.pdf'), '-'], capture_output=True, text=True).stdout.split('\f')[:153]
        w = ('Anthropic', 'OpenAI', r'\bMETR\b', r'\bRies\b')
        equal([[len(re.findall(v, x)) for v in w] for x in t], [[int(r[k]) for k in n] for r in R], 'the pages in the filing')
        k = [' '.join(x.split()) for x in t]
        equal([[i+1 for i, x in enumerate(k) if w in x] for w in ('Anthropic is required to balance', 'would define “Embedded Evaluator” or')], [[7, 77], [18, 88]], 'the proposal printed twice')
    for r in rows_of(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers and r['file']:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        def read(f):
            s = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'(?s)<(script|style).*?</\1>', '', (args.papers/f).read_text(encoding='utf-8', errors='replace'))))
            return ' '.join(s.replace('*', '').replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"').split())
        for f, w in [(r['paper'], r['words']) for r in L if r['words']]+[
                ('notice_federal_register.txt', 'may behave in unintended, misaligned, or autonomous ways, including by taking'), ('notice_federal_register.txt', "One example is Anthropic's establishment of a Long-Term Benefit Trust"),
                ('notice_federal_register.txt', 'may themselves be changed or removed'), ('notice_federal_register.txt', 'they do not establish consistent expectations across the market'),
                ('ries_mns.html', "So you worked directly with Dario on Anthropic's governance structure, the Long-Term Benefit Trust."), ('ries_mns.html', 'I played only a bit part.'), ('ries_247.html', 'a governance advisor to Anthropic since 2021'),
                ('ries_osceo.html', "I don't run it day-to-day anymore"), ('aidp_year.html', 'is an investor in the LTSE'), ('ltse_release.html', 'the first stock exchange listing standards for AI safety'), ('anthropic_series_a.html', 'Dustin Moskovitz'),
                ('exchange_june_8.html', 'Long-Term Stock Exchange Founder Eric Ries advised Anthropic on its long-term governance structure.'), ('nyt_moskovitz.txt', 'Eric Ries, a former Anthropic adviser who helped the company set up a unique corporate structure'),
                ('juniper_ventures.html', "We're backed by people like Reid Hoffman, Woj Zaremba, Eric Ries, Geoff Ralston, Jan Leike, and Elizabeth Yin."), ('juniper_ventures.html', '(pre-seed + series A lead & board)'),
                ('apollo_embedded.txt', 'a pilot towards embedded evaluations with OpenAI'), ('apollo_embedded.txt', 'working towards running full embedded evaluations with multiple AI developers in the future'), ('foundation_layer.txt', 'backed by investors including Reid Hoffman, Eric Ries, and Geoff Ralston'),
                ('ltse_release.html', 'said LTSE Founder Eric Ries')]:
            equal(w in read(f), True, f+': '+w)
        equal([read(f).count('Anthropic') for f in ('traders.html', 'ltse_release.html')], [0, 0], 'Anthropic in the interview and the release')
        print('Papers match.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        equal((ROOT/link).is_file(), True, 'local link '+link)
    import draw_card
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            equal(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, True, 'image '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, f = line.split('  ', 1)
        equal(digest(ROOT/f), h, f)
    print('153 pages: Anthropic on nine, Eric Ries on none.')
    print('Card, previews and manifest match.')
    print('count: PASS')


def rows_of(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, AttributeError) as exc:
        sys.exit('count: FAIL — '+str(exc))
