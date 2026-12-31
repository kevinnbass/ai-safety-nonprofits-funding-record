"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its document and counts again."""
import argparse
import csv
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent

FORM = ('Strongly progressive', 'Moderately progressive', 'Centrist', 'Moderately conservative', 'Strongly conservative', 'Libertarian')


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clean(s):
    return re.sub(r'\s+', ' ', s).replace('\u2019', "'").replace('here !', 'here!')


def check(args):
    Q, W, A, M = [draw_card.table(n) for n in ('quotations', 'what_was_counted', 'the_alliance_at_its_start', 'moskovitz_to_ff_pac')]
    S = [r for r in W if r['kind'] == 'survey']
    V = draw_card.table('survey_answers')
    need([(int(r['number']), int(r['out of'])) for r in S] == [(2, 207), (4, 122)], 'the survey')
    for r in S:
        of = [v['political orientation'] for v in V if v['group'] == r['what']]
        need((sum(k in ('Moderately conservative', 'Strongly conservative') for k in of), len(of)) == (int(r['number']), int(r['out of'])), 'the survey, answer by answer: '+r['what'])
    need(len(V) == 329 and (min(v['day'] for v in V), max(v['day'] for v in V)) == ('2024-02-02', '2024-03-12'), 'the days of the survey')
    need(len(M) == 8 and sum(int(r['dollars']) for r in M) == 50000000, 'the eight gifts')
    page, limits = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md')]
    need(page.startswith('# AI safety\'s biggest donor had "millions" for new groups on the right\n\n![') and len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1000, 'headline or ALT')
    need('6 of 329 called themselves conservative' in page and '$50,000,000' in page, 'numbers on the page')
    need(all(r['line'] in page and r['what it is'] in page for r in A), 'the first tax return on the page')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        src = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    for r in src:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {r['document']: clean((args.papers/r['file']).read_text(encoding='utf-8')) for r in src if r['file'].endswith(('.txt', '.md'))}
        for r in Q:
            s = text[r['document']]
            need(r['exact words'] in s and r['exact words']+'zz' not in s, 'not found: '+r['exact words'][:60])
        doc = {'the forum page of Nov. 2024': 'Effective Altruism Forum', 'the essay of Oct. 2025': 'AI Safety and Security Need More Funders', 'the call for proposals': 'Call for proposals on AI governance'}
        for r in W:
            if r['kind'] == 'words':
                word, where = re.fullmatch('"(.+)" on (.+)', r['what']).groups()
                need(len(re.findall(re.escape(word), text[doc[where]], re.I)) == int(r['number']), r['what'])
        for name, group in (('ea_data.csv', 'effective altruists'), ('alignment_data.csv', 'AI safety researchers')):
            with (args.papers/name).open(encoding='utf-8-sig', newline='') as f:
                given = [x[4].strip() if x[4].strip() in FORM else 'another answer, in own words' for x in list(csv.reader(f))[5:]]
            need(given == [v['political orientation'] for v in V if v['group'] == group], 'the answers in '+name)
        ns = {'e': 'http://www.irs.gov/efile'}
        first = ET.parse(args.papers/'future_tech_insights_990ez_2024.xml').getroot()
        need(first.find('.//e:TaxPeriodBeginDt', ns).text == '2024-08-20' and first.find('.//e:ContributionsGiftsGrantsEtcAmt', ns).text == '100000', 'the first tax return')
        need(first.find('.//e:Filer//e:AddressLine1Txt', ns).text == '182 HOWARD STREET 225', 'the address')
        for name, sum_ in (('open_philanthropy_action_fund_990_2024.xml', '100000'), ('good_ventures_990pf_2024_2025.xml', '1000000')):
            row = [x for x in ET.parse(args.papers/name).getroot().iter() if any(y.tag.endswith('RecipientBusinessName') and 'FUTURE TECH INSIGHTS' in ''.join(y.itertext()) for y in x)]
            need(len(row) == 1 and sum_ in [y.text for y in row[0]] and any(f'${int(sum_):,}' in r['what it is'] for r in A), 'the gift in '+name)
        gifts = list(csv.DictReader((args.papers/'moskovitz_to_ff_pac.tsv').open(encoding='utf-8'), delimiter='\t'))
        need([(r['day'], int(float(r['dollars']))) for r in gifts] == [(r['day'], int(r['dollars'])) for r in M], 'the eight gifts, read again')
        print(len(Q), 'quotations found, words and sums counted again.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for row in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, k = row.split('  ', 1)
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
        sys.exit('count: FAIL — '+str(exc))
