"""Check the steps, the five trustees, the counted words, the payments, the page, the papers and all image pixels."""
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
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check(args):
    S, F, W, G = rows('the_steps'), rows('the_five_trustees'), rows('words_in_the_statement'), rows('paid_by_good_ventures')
    n = list(W[0])[1]
    equal([(r['words'], int(r[n])) for r in W], [('Alignment Research Center', 1), ('Jason Matheny', 1), ('Christiano', 0), ('trustee', 0), ('trust', 0)], 'the words')
    equal((len(F), [r['name'] for r in F if r['named in the statement to the Senate'] != 'no']), (5, ['Paul Christiano', 'Jason Matheny']), 'the trustees')
    equal([sum(int(r['dollars']) for r in G if r['receiver'].startswith(k)) for k in ('RAND', 'Alignment')], [26666667, 1515000], 'the payments')
    equal([r['day'] for r in S], sorted(r['day'] for r in S), 'the order of the steps')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# Anthropic made the head of its \u201cindependent auditing partner\u201d its trustee.', 'headline')
    equal((limits.startswith('# What this page does not show\n'), len(alt) < 1000), (True, True), 'limits, alt')
    for r in rows_of(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers and r['file']:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        def read(f):
            s = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<(script|style).*?</\1>', '', (args.papers/f).read_text(encoding='utf-8', errors='replace'))))
            return re.sub(r' ,', ',', ' '.join(s.replace('*', '').replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"').split()))
        for r in S:
            equal(r['the paper\u2019s own words'].replace('\u2019', "'").replace('\u2018', "'").replace(' ,', ',') in read(r['paper']), True, r['day']+': '+r['the paper\u2019s own words'])
        s = read('statement_amodei.txt')
        equal([len(re.findall(r'\b'+r['words'], s, re.I)) for r in W], [int(r[n]) for r in W], 'the words in the statement')
        for r in F:
            equal(r['name'] in read('vox_20230717.txt') and r['name'] in read('review_20230725.txt'), True, r['name'])
        for f, w in [('hearing_20230725.txt', "They don't control any board seats"), ('vox_20230717.txt', "Dario Amodei, the company's CEO"), ('vox_20230717.txt', 'three of Anthropic\'s five corporate directors'), ('vox_20230717.txt', '"Anthropic\'s board and some observers, a cross-section'), ('vox_20230717.txt', '"modest" compensation, and no equity'),
                ('arc_spin_20230919.txt', 'Paul remained focused on theory, but spent a significant minority of his time overseeing and advising on evaluations work'), ('arc_spin_20230919.txt', 'In 2022 it hired Beth Barnes'), ('arc_spin_20230919.txt', 'Beth Barnes will lead the new organization'), ('arc_spin_20230919.txt', 'has completed independent evaluations of GPT-4 (in partnership with OpenAI) and Claude (in partnership with Anthropic)'), ('barnes_20240530.txt', "it was all under NDA – we didn't have any right or responsibility to disclose our findings to anyone outside the labs"), ('anthropic_ntia_202306.txt', 'work is in early stages; it is still building robust standards and developing the appropriate tooling and expertise to run its audits'),
                ('anthropic_20210528.txt', 'Dustin Moskovitz'), ('commerce_20240416.txt', 'conduct tests of frontier AI models'), ('statement_amodei.txt', 'New AI models should have to pass a rigorous battery of safety tests'), ('clark_answer_20240311.txt', 'Initial Trustees'), ('barnes_20240530.txt', "We should not be considered to have 'audited' GPT-4 or Claude. Those were informal pilots of what an audit might involve"), ('barnes_20240530.txt', "We also didn't have the access necessary to perform a proper evaluation"), ('vox_20230717.txt', 'it will elect a fifth member of the board this fall'), ('anthropic_ntia_202306.txt', 'conflicts of interest that must be addressed'), ('nypost_20260915.txt', "the funding was firewalled and not used for METR's operations")]:
            equal(w in read(f), True, f+': '+w)
        equal(len(re.findall(r'(?i)\btrustees?\b|benefit trust|christiano', read('hearing_20230725.txt'))), 0, 'the trust in the record of the hearing')
        equal((s.count('independent'), s.count('evaluators')), (1, 1), 'the independent evaluators')
        import subprocess
        c = subprocess.run(['pdftotext', '-layout', '-f', '1', '-l', '4', str(args.papers/'hearing_20230725.pdf'), '-'], capture_output=True, text=True).stdout
        equal(('MISCELLANEOUS SUBMISSION FOR THE RECORD' in c, len(re.findall('(?i)question|answer|response', c.split('CONTENTS')[1]))), (True, 0), 'the contents of the record')
        t = read('tax_returns_good_ventures.txt')
        for r in G:
            equal('| '+r['dollars']+' |' in t, True, r['receiver']+' '+r['dollars'])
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
    print('The statement names the center once, Matheny once, a trustee 0 times.')
    print('Card, previews and manifest match.')
    print('count: PASS')


def rows_of(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, AttributeError) as exc:
        sys.exit('count: FAIL — '+str(exc))
