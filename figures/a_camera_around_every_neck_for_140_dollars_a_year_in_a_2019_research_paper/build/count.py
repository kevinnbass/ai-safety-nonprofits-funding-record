#!/usr/bin/env python3
"""$140 a person a year for everybody: makes tables/ from sources/ (Python 3 alone).
  python3 build/count.py           writes the tables, then tests
  python3 build/count.py --check   writes nothing; counts again, compares tables, page and quotations; exit 1 on any difference
  python3 build/count.py --check vwh=FILE optimal=FILE cherwell=FILE report=FILE   also looks up each quotation in a text that you saved yourself"""
import csv, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PRICE = 140
def tsv(n):
    with open(f'{ROOT}/{n}.tsv', encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
SRC = {r['key']: r for r in tsv('sources')}; QUO = tsv('sources/quotations'); WB = {int(r['year']): r for r in tsv('sources/world_bank_world')}; GRANT = {r['field']: r['value'] for r in tsv('sources/grant')}
def words(about): return next(q['exact_words'] for q in QUO if q['about'] == about)
def people(y): return int(WB[y]['people'])
def bill(y): return people(y) * PRICE
def share(y, k): return f"{100 * bill(y) / int(WB[y][k]):.2f}"
def row(y): return [y, people(y), PRICE, bill(y), share(y, 'gdp_current_us_dollars'), share(y, 'gdp_purchasing_power_current_international_dollars')]
def tables():
    a = [['year', 'people_on_earth', 'dollars_a_person_a_year', 'dollars_a_year_for_everybody', 'percent_of_world_gdp_market_prices', 'percent_of_world_gdp_purchasing_power']] + [row(y) for y in sorted(WB)]
    b = [['order', 'about', 'exact_words', 'source', 'page_or_place', 'address']] + [[q['order'], q['about'], q['exact_words'], SRC[q['source_key']]['what'], q['page_or_place'], SRC[q['source_key']]['address']] for q in QUO]
    return {n: '\n'.join('\t'.join(map(str, r)) for r in t) + '\n' for n, t in (('1_the_bill_for_everybody_2017_2025.tsv', a), ('2_the_words_and_their_pages.tsv', b))}
def page_rows(): return [f'| {y} | {r[1]:,} | ${r[3] / 1e12:.2f} trillion | {r[4]}% | {r[5]}% |' for y in sorted(WB) for r in [row(y)]]
def plain(s):
    s = s.translate(str.maketrans({'\u2019': "'", '\u2018': "'", '\u201c': '"', '\u201d': '"', '\ufb01': 'fi', '\ufb02': 'fl', '\u00ad': '-'}))
    return re.sub(r'\s+', '', s.replace('-', '')).lower()
def check(files):
    bad = []
    def ok(what, got, want=True): print('OK ' if got == want else 'BAD', what, got, '' if got == want else f'wanted {want}'); got == want or bad.append(what)
    for n, x in tables().items():
        with open(f'{ROOT}/tables/{n}', encoding='utf-8') as f: ok('table ' + n, f.read() == x)
    with open(f'{ROOT}/README.md', encoding='utf-8') as f: page = f.read()
    ok('the table on the page', [l for l in page.splitlines() if l.startswith('| 20')] == page_rows())
    ok('people on earth, 2025', people(2025), 8216360214); ok('for everybody, 2025, dollars', bill(2025), 1150290429960); ok('for everybody, 2024, dollars', bill(2024), 1139891397540); ok('for everybody, 2019, dollars', bill(2019), 1088827681060)
    ok('the price stands in the quotation', f'US${PRICE}' in words('the price')); ok('the grant, euros', int(GRANT['eu_contribution_euros']), 2066976); ok('total cost is the EU contribution', GRANT['total_cost_euros'] == GRANT['eu_contribution_euros'])
    ok('quotations', len(QUO), 34); ok('the page has no judgment beside the price', words('no judgment') in page)
    for k, p in files:
        with open(p, encoding='utf-8') as f: t = plain(f.read())
        for q in QUO:
            if q['source_key'] == k: ok(f'{k}: quotation {q["order"]} is in the saved text', plain(q['exact_words']) in t)
        if k == 'report': ok('words on watching in the report', [w for w in ('surveil', 'camera', 'freedomtag', 'totalitar') if w in t], [])
    print('ALL OK' if not bad else f'{len(bad)} BAD'); return bool(bad)
if __name__ == '__main__':
    a = sys.argv[1:]
    if '--check' not in a:
        for n, x in tables().items():
            with open(f'{ROOT}/tables/{n}', 'w', encoding='utf-8') as f: f.write(x)
    sys.exit(check([x.split('=', 1) for x in a if '=' in x]))
