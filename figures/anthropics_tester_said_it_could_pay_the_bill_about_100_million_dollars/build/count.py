"""Check the four sums, the words of the rule, the quotations, the page, the papers and all image pixels."""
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
    S, V = rows('the_sums'), {r['part of a word']: int(r['times in the rule text, pages 145 to 153']) for r in rows('words_in_the_rule')}
    equal([int(r['dollars']) for r in S], [13267251, 21381516, 71000000, 100000000], 'the sums')
    equal([V[w] for w in ('fees', 'comput', 'token', 'inference', 'credit', 'discount', 'in kind')], [2, 0, 0, 0, 0, 0, 0], 'the words')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# Anthropic\u2019s tester said it could pay. The bill: about $100 million.', 'headline')
    equal((limits.startswith('# What this page does not show\n'), len(alt) < 1000), (True, True), 'limits, alt')
    if args.papers:
        import subprocess
        t = subprocess.run(['pdftotext', '-f', '145', '-l', '153', str(args.papers/'the_whole_filing_rule_text_on_pages_145_to_153.pdf'), '-'], capture_output=True, text=True).stdout
        equal({w: len(re.findall(w, t, re.I)) for w in V}, V, 'the words in the filing')
        equal([w in ' '.join(t.split()) for w in ('the core terms of its engagement', 'fully completing and funding the Evaluator\u2019s work')], [True, True], 'the terms')
    for r in rows_of(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers and r['file']:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        def read(f):
            s = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'(?s)<(script|style).*?</\1>', '', (args.papers/f).read_text(encoding='utf-8', errors='replace'))))
            return ' '.join(s.replace('*', '').replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"').split())
        x = (args.papers/'metr_return_2025.xml').read_text(encoding='utf-8')
        equal([r['words'] in x for r in S[:2]], [True, True], 'the return')
        for f, w in [(r['paper'], r['words']) for r in S[2:]]+[
                ('metr_approach_20261014.html', 'Though we accept a large amount of free model access, we ensure that we can afford to pay for any free tokens we receive without materially affecting our operations.'),
                ('metr_approach_20261014.html', 'declined offers of funding when an AI company would have influence over us'), ('metr_risk_page.html', 'Companies such as Anthropic, OpenAI, and xAI have provided access and tokens for our evaluations, research, and engineering.'),
                ('metr_report_20261222.html', 'Between Sep 28, 2026 and Dec 11, 2026, a team of researchers from METR was embedded at Anthropic'), ('metr_report_20261222.html', 'over 100 million transcripts'), ('metr_report_20261222.html', 'METR did not request or receive compensation for this assessment.'), ('metr_report_20261222.html', 'spent roughly $100M at public API prices during our investigation'), ('metr_report_20261222.html', 'We applied version 1.1 of METR\'s conflict of interest policy when selecting the team for this project.'),
                ('metr_policy_1_0.txt', 'Use of free compute credits is acceptable.'), ('metr_policy_1_1.txt', 'Use of free compute credits can be acceptable so long as we could afford to entirely lose them without it materially affecting our operations.'), ('metr_return_2025.xml', '2752428'),
                ('notice_federal_register.txt', 'whether the Evaluator is truly independent or economically captured')]:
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
    print('Four sums match; no word on computing in the rule.')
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
