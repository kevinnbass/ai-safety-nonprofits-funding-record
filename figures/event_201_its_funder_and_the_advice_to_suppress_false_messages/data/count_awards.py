"""The awards of Open Philanthropy, now Coefficient Giving, to the Johns Hopkins Center for Health Security, out of the donor's
public list and the archive of its older grant pages, and what the award of September 2019 is made of, out of Good Ventures' tax returns.
python3 -IB data/count_awards.py FOLDER     FOLDER holds the saved papers of sources.tsv"""
import csv
import sys
from pathlib import Path

M = 'January February March April May June July August September October November December'.split()
CENTER = 'Johns Hopkins Center for Health Security'


def awards(folder):
    csv.field_size_limit(10 ** 8)
    out = []
    for r in csv.DictReader(open(Path(folder) / 'funder_list_2026-12-23.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
        if CENTER in r['grantee']:
            y, m, d = r['dated'].split('-')
            out.append((int(y), int(m), float(r['dollars']), r['title'].split(' (Dr.')[0], 'the list'))
    listed = {(y, m, d) for y, m, d, t, s in out}
    for r in csv.DictReader(open(Path(folder) / 'cg_grants_archive.csv', encoding='utf-8')):
        if 'Center for Health Security' in r['Organization Name'] and 'Johns Hopkins' in r['Organization Name'] + r['Details']:
            m, y = r['Date'].split()
            k = (int(y), M.index(m) + 1, float(r['Amount'].strip('$').replace(',', '')))
            if k not in listed:
                out.append((*k, r['Grant'].split(' \u2014 ')[-1], 'the archive of older pages only'))
    return [(f'{M[m - 1]} {y}', f'${d:,.0f}', t, 'before' if (y, m) < (2019, 10) else 'after', s) for y, m, d, t, s in sorted(out)]


def september_2019(folder):
    out = []
    for r in csv.DictReader(open(Path(folder) / 'good_ventures_johns_hopkins.tsv', encoding='utf-8'), delimiter='\t'):
        if r['schedule'] == 'PF-paid' and (r['purpose'].startswith('WORK ON BIOSECURITY') or (r['purpose'].startswith('HEALTH SECURITY SCHOLARS') and r['tax_year'] == '2021')):
            out.append((r['period_end'], f"${int(r['amount']):,}", r['purpose'], r['object_id']))
    return out


def tables(folder):
    return {'the_awards.tsv': (['month', 'dollars', 'what_for', 'before_or_after_the_exercise', 'where_it_stands'], awards(folder)),
            'the_award_of_september_2019_in_the_tax_returns.tsv': (['year_to', 'paid', 'purpose_on_the_return', 'number_of_the_return_at_the_IRS'], september_2019(folder))}


if __name__ == '__main__':
    v = lambda t: int(t.strip('$').replace(',', ''))
    A, B = awards(sys.argv[1]), september_2019(sys.argv[1])
    print(len(A), 'awards', sum(v(a[1]) for a in A), '| before the exercise', sum(v(a[1]) for a in A if a[3] == 'before'), '| after', sum(v(a[1]) for a in A if a[3] == 'after'))
    for a in A + B:
        print('  ', a)
    print('the award of September 2019 in the returns', sum(v(b[1]) for b in B))
