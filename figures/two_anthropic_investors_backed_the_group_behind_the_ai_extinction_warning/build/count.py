"""Check the three investors, the 33 reports, the quotations, the page, the papers and all image pixels."""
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
    I, R = rows('the_three_investors'), rows('thirty_three_reports')
    equal([(r['who'], int(r['dollars'])) for r in I if r['dollars']], [('Sam Bankman-Fried', 6500000), ('Dustin Moskovitz', 5160000+4025729), ('Jaan Tallinn', 4571000)], 'the sums')
    G = [r for r in rows('the_payments') if r['from'] == 'Jaan Tallinn']
    equal((len(G), sum(int(r['dollars']) for r in G), sum(int(r['dollars']) for r in G if r['to'] == 'Center for AI Safety'), min(r['day'] for r in G), max(r['day'] for r in G)), (9, 4571000, 1350000, '2023-08-22', '2024-12-13'), 'the gifts of Tallinn')
    equal([(r['who'], r['from']) for r in I if r['kind'] == 'signed'], [('Dustin Moskovitz', '2023-05-30'), ('Jaan Tallinn', '2023-05-30')], 'the signers')
    names = [k for k in R[0] if k.startswith('times ') and k != 'times "extinction"']
    equal((len(R), len(names), sum(int(r[k]) for r in R for k in names)), (33, 7, 0), 'the reports')
    equal((min(r['day'] for r in R), max(r['day'] for r in R), min(int(r['times "extinction"']) for r in R) > 0), ('2023-05-30', '2023-06-06', True), 'the days')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# Two Anthropic investors backed the group behind the AI extinction warning.', 'headline')
    equal((limits.startswith('# What this page does not show\n'), len(alt) < 1000), (True, True), 'limits, alt')
    for r in rows_of(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers and r['file']:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        def read(f):
            s = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'(?s)<(script|style).*?</\1>', '', (args.papers/f).read_text(encoding='utf-8', errors='replace'))))
            return ' '.join(s.replace('*', '').replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"').split())
        J = [[html.unescape(' '.join(re.sub(r'<[^>]+>', ' ', c).split())) for c in re.findall(r'(?s)<td[^>]*>(.*?)</td>', x)] for x in re.findall(r'(?s)<tr[^>]*>(.*?)</tr>', (args.papers/'tallinn_donations.html').read_text(encoding='utf-8'))]
        equal([(r[0], r[5], r[3].replace(',', '')) for r in J if len(r) == 7 and r[5].startswith('Center for AI Safety')], [(r['day'], r['to'], r['dollars']) for r in G], 'the list of Tallinn')
        equal(min(r['words in the paper'] in read(r['paper']) for r in I), True, 'the words of the three')
        for f, w in [('center_release_20230530.txt', 'Mitigating the risk of extinction from AI should be a global priority alongside other societal-scale risks such as pandemics and nuclear war.'),
                ('anthropic_20220429.txt', 'has raised $580 million in a Series B'), ('ftx_motion_excerpt.txt', 'between May and September 2022, CAIS received at least $6.5 million in transfers of debtor funds'),
                ('tax_returns_payers.txt', 'CENTER FOR AI SAFETY | 4025729 | GENERAL SUPPORT | 2023-06-30'), ('ftx_disclosure_20231216.txt', 'Examples of resolutions completed to date include'), ('ftx_disclosure_20231216.txt', 'Center for AI Safety for $5.2 million'),
                ('time_uk_institute.txt', 'wanted to know more about why the CEOs had signed what he saw as a worrying declaration arguing that AI was as risky as pandemics or nuclear war'),
                ('downing_street_20230607.txt', 'the first major global summit on AI safety'), ('downing_street_20230607.txt', 'Last week dozens of leading experts warned about the potential for AI to endanger humanity in similar ways to pandemics or nuclear weapons.'),
                ('center_faq.txt', 'The statement was created independent of any input from the AI industry.'), ('center_20261118.txt', 'Anthropic is not a safe AI company'), ('award_list.txt', '5160000 | 2022-11-16 | 2023-03-06'), ('award_list.txt', '4025729 | 2023-04-18'), ('award_list.txt', '1433000 | 2023-02-02'),
                ('politico_20231013.txt', 'a group that received a $5.2 million grant from Open Philanthropy late last year')]:
            equal(w in read(f), True, f+': '+w)
        for f, w in (('center_return_2022.xml', '<CYContributionsGrantsAmt>6658500<'), ('center_return_2023.xml', '<PersonNm>Jaan Tallin<'), ('center_return_2023.xml', 'partial refund of 2022 grant = -$5259802')):
            equal(w in (args.papers/f).read_text(encoding='utf-8'), True, f+': '+w)
        equal([int(l.split(' | ')[3]) for l in (args.papers/'openai_gifts.txt').read_text(encoding='utf-8').splitlines()], [333333, 333333, 333334], 'the gifts of OpenAI')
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
    print('Three sums match; 33 reports, none names any of the three.')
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
