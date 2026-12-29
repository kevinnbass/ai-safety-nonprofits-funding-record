"""Check the 20 reports, the gift, the quotations, the page, the papers and all image pixels."""
import argparse
import csv
import hashlib
import html
import re
import sys
from collections import defaultdict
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


WORDS = ('Good Ventures', 'Open Philanthropy', 'Coefficient Giving', 'Schwartz Reisman', '700,000', 'Moskovitz')


def check(args):
    R, G = rows('twenty_news_reports'), rows('the_gift_in_the_papers')
    equal((len(R), {r['names_the_gift'] for r in R}, min(r['day'] for r in R), max(r['day'] for r in R)), (20, {'no'}, '2026-08-06', '2026-11-18'), 'the 20 reports')
    equal((sum(int(r['hinton_in_the_text']) <= 2 for r in R), len({r['address'] for r in R})), (5, 20), 'five short ones')
    equal([r['dollars'] for r in G], ['700000']*3+['936000']*2, 'the gifts')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# The AI godfather’s mission has a $700,000 donor that gains from Anthropic.', 'headline')
    equal((all(r['address'] in page for r in R), limits.startswith('# What this page does not show\n'), len(alt) < 1000, 'No paper found says that Hinton gets any of it.' in page), (True,)*4, 'page, limits, alt')
    if args.papers:
        stories = {r['address']: r['file'] for r in rows_of(ROOT/'sources.tsv')}
        for r in R:
            text = (args.papers/stories[r['address']]).read_text(encoding='utf-8', errors='replace')
            equal([w for w in WORDS if w.lower() in text.lower()], [], 'the six words in '+r['outlet'])
            equal(len(re.findall('Hinton', text.split('DESCRIPTION:', 1)[-1])), int(r['hinton_in_the_text']), 'Hinton in '+r['outlet'])
    for r in rows_of(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers and r['file']:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        read = lambda f: ' '.join(html.unescape(re.sub('<[^>]*>', ' ', (args.papers/f).read_text(encoding='utf-8', errors='replace'))).split())
        for f, w in (('toronto_20260116.txt', 'supports Hinton’s work as a high-profile global ambassador for AI safety'), ('toronto_20260116.txt', 'the public must understand the dangers so they can provide a counter pressure on our politicians'), ('toronto_20260116.txt', "a member of Anthropic's alignment team"), ('moskovitz_20260826.txt', 'GV is itself a beneficiary of that wave (via Anthropic and a number of other investments)'),
                     ('moskovitz_20260330.txt', 'Our Anthropic shares are entirely in our foundation - no personal benefit.'), ('donor_old_page.txt', '$700,000 over three years to the University of Toronto'), ('tax_return_good_ventures.txt', 'PUBLIC AI SAFETY ENGAGEMENT'), ('story_2026-09-14_abc_australia.txt', 'that may decrease the value of [Anthropic]'), ('story_2026-09-14_abc_australia.txt', '"very sensible"'),
                     ('story_2026-09-17_nbc_news_via_nbc_new_york.txt', 'Maybe a year, but not much more than a year'), ('lawzero_launch_20250603.txt', 'have made donations to the project as part of its incubation phase')):
            equal(w in read(f), True, f+': '+w)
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
    print('20 news reports, none names the gift of $700,000.')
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
