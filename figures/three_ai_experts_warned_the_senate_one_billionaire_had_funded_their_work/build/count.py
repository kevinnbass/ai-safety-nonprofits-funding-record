"""Check the payments, the words in the record, the quotations, the page, the papers and all image pixels."""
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
    R, V, T = rows('payments_of_good_ventures'), {r['word']: int(r['times']) for r in rows('words_in_the_record')}, rows('what_ties_each_to_the_money')
    s = lambda w: sum(int(r['dollars']) for r in R if w in r['receiver'].upper())
    equal((s('BERKELEY'), s('CENTER FOR AI SAFETY')), (9579968, 9185729), 'the payments')
    equal((V['Google'], [V[w] for w in ('Moskovitz', 'Tuna', 'Good Ventures', 'Open Philanthropy')]), (28, [0]*4), 'the words')
    equal(sorted({r['who'] for r in T}), ['Dario Amodei', 'Stuart Russell', 'Yoshua Bengio', 'the Center for AI Safety'], 'the four')
    M = rows('paid_to_mila_after_the_hearing')
    equal((len(M), sum(int(r['dollars']) for r in M), min(r['year_to'] for r in M)), (3, 2936000, '2024-06-30'), 'after the hearing')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# Three AI experts warned the Senate. One billionaire had funded their work.', 'headline')
    equal((limits.startswith('# What this page does not show\n'), len(alt) < 1000), (True, True), 'limits, alt')
    if args.papers:
        t = ''.join((args.papers/f).read_text(encoding='utf-8', errors='replace') for f in ('hearing_20230725.txt', 'statement_russell.txt', 'statement_bengio.txt', 'statement_amodei.txt'))
        equal({w: t.count(w) for w in V}, V, 'the words in the papers')
        f = [l.split(' | ') for l in (args.papers/'tax_returns_good_ventures.txt').read_text(encoding='utf-8').split('\n')[2:] if l]
        equal([list(r.values()) for r in R], f, 'the returns')
    for r in rows_of(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers and r['file']:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        read = lambda f: ' '.join(html.unescape((args.papers/f).read_text(encoding='utf-8', errors='replace')).split())
        for f, w in (('donor_life_sciences_20140107.txt', 'We’ve recently started paying Dario for work that is focused on GiveWell’s priorities.'), ('donor_life_sciences_20140107.txt', 'a specially earmarked grant from Good Ventures'), ('anthropic_20210528.txt', 'Dustin Moskovitz'),
                     ('chai_launch_20160829.txt', '$5,555,550'), ('chai_launch_20160829.txt', 'led by Professor Stuart Russell'), ('donor_old_pages.txt', 'recommended a grant of $17,000 to the publicity firm Press Shop to support expenses related to publicizing Professor Stuart Russell’s book'),
                     ('donor_mila_2017.txt', '$1.6 million of this grant will support Professor Yoshua Bengio and his co-investigators'), ('donor_mila_2017.txt', 'we’ve found significant overlap between his perspective on AI safety and ours'),
                     ('donor_report_20200911.txt', 'one of our technical advisors, Dario Amodei'), ('donor_awards_archive.csv', 'recommended a grant of $50,000 to Mila - Quebec Artificial Intelligence Institute to support a workshop on human-level artificial intelligence, led by Professor Jacob Steinhardt'),
                     ('donor_awards_archive.csv', 'recommended a grant of $11,955,246 over five years to UC Berkeley'), ('tax_returns_mila.txt', 'RESEARCH ON SAFE AI FOR HUMANITY'), ('cais_signers_print.txt', 'Dustin Moskovitz'), ('cais_release_20230530.txt', 'May 30, 2023'), ('hearing_20230725.txt', 'who controls this technology currently and who\'s developing it'), ('hearing_20230725.txt', 'Google owns a significant stake in your company'),
                     ('ferriss_20230810.txt', 'I know the Anthropic team really well, closely involved with them.'), ('forbes_india_20260214.txt', 'dispel any perception of conflict of interest'), ('moskovitz_20260330.txt', 'Our Anthropic shares are entirely in our foundation - no personal benefit.'), ('chai_about.txt', 'sponsored by Open Philanthropy')):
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
    print('$9,579,968 and $9,185,729 paid; Moskovitz 0 times in the record.')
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
