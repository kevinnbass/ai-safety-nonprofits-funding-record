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
    R, V, T = rows('payments_of_good_ventures'), {r['word']: int(r['times']) for r in rows('words_in_the_record')}, rows('from_the_hearing_to_the_bill')
    s = {k: sum(int(r['dollars']) for r in R if r['counted_for'] == k) for k in ('CSET', 'RAND', 'CSIS', 'Georgetown, not CSET')}
    equal(s, {'CSET': 84860000, 'RAND': 26666667, 'CSIS': 45000, 'Georgetown, not CSET': 1685625}, 'the payments')
    equal(s['CSET']+s['RAND']+s['CSIS'], 111571667, 'the sum')
    equal((V['RAND'] > 0, [V[w] for w in ('Moskovitz', 'Tuna', 'Good Ventures', 'Open Philanthropy')]), (True, [0]*4), 'the words')
    equal([r['day'] for r in T], sorted(r['day'] for r in T), 'the days')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# Three experts warned Romney about AI. One donor paid all their employers.', 'headline')
    equal((limits.startswith('# What this page does not show\n'), len(alt) < 1000), (True, True), 'limits, alt')
    if args.papers:
        t = ''.join((args.papers/f).read_text(encoding='utf-8', errors='replace') for f in ('hearing_20230919.txt', 'statement_murdick.txt'))
        equal({w: t.count(w) for w in V}, V, 'the words in the papers')
        f = [l.split(' | ') for l in (args.papers/'tax_returns_good_ventures.txt').read_text(encoding='utf-8').split('\n')[2:] if l]
        equal([list(r.values())[:5] for r in R], f, 'the returns')
    for r in rows_of(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers and r['file']:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        read = lambda f: ' '.join(html.unescape(re.sub('<[^>]*>', ' ', (args.papers/f).read_text(encoding='utf-8', errors='replace'))).split())
        for f, w in (('hearing_20230919.txt', 'It has underscored the fright that exists in my soul that this is a very dangerous development.'), ('hearing_20230919.txt', 'the point in which a lone actor can cause a pandemic killing millions'), ('hearing_20230919.txt', 'I am in the camp of being more terrified about AI'),
                     ('hearing_20230919.txt', 'could be held from further development and release until safety and security issues are adequately resolved'), ('anthropic_20210528.txt', 'Dustin Moskovitz'), ('anthropic_trust_20230919.txt', 'Published Sep 19, 2023'), ('anthropic_trust_20230919.txt', 'Jason Matheny'),
                     ('cset_matheny_20210309.txt', 'CSET Founding Director Jason Matheny'), ('letter_20240416.txt', '(Testimony of Jeff Alstott)'), ('bill_s5616.txt', 'may prohibit deployment of a covered frontier artificial intelligence model'), ('bill_s5616.txt', 'imprisonment for a period of not more than 10 years'),
                     ('letter_20240416.txt', 'Frontier model developers would undergo evaluation and obtain a license from the oversight entity prior to release.'), ('statement_romney_page33.txt', 'Should the U.S. consider a licensing regime'),
                     ('donor_awards_archive.csv', 'recommended a planning grant of $118,307 to the Center for Strategic and International Studies to explore possible projects related to AI accident risk in the context of technology competition'), ('statement_murdick.txt', 'may exaggerate the threat'), ('cset_20210825.txt', 'main funder'), ('rand_annual_report_2023.txt', '$390M'), ('forbes_india_20260214.txt', 'was moved into a non-profit vehicle in early 2025'), ('moskovitz_20260330.txt', 'Our Anthropic shares are entirely in our foundation - no personal benefit.')):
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
    print('$111,571,667 paid to three employers; the donor 0 times in the record.')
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
