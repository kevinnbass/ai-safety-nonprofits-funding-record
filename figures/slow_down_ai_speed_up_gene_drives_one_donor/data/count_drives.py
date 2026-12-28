"""Open Philanthropy's awards for gene drives, now Coefficient Giving's, and what Good Ventures Foundation paid for them.
python3 -IB data/count_drives.py FOLDER     FOLDER holds the saved papers of sources.tsv
Counted are the awards with the words "gene drive" in the title, and the two to the African Union's development agency, whose pages name gene-drive mosquitoes."""
import csv
import sys
from pathlib import Path

usd = lambda v: f'${float(v):,.0f}'
SHORT = {'New Partnership for Africa’s Development': "the African Union's development agency", 'African Union Development Agency': "the African Union's development agency", 'Foundation for the National Institutes of Health': 'Foundation for the National Institutes of Health'}


def rows(folder, name):
    return list(csv.DictReader(open(Path(folder) / name, encoding='utf-8'), delimiter='\t'))


def awards(folder):
    out = [r for r in rows(folder, 'funder_list_2026-12-23.tsv') if 'gene drive' in r['title'].lower() or r['grantee'] in SHORT and 'Africa' in r['grantee']]
    return sorted(((r['dated'], usd(r['dollars']), SHORT.get(r['grantee'], r['grantee']), r['title']) for r in out))


def paid(folder):
    """only what was paid; one more line of the return for 2019 is $1,000,000 approved for later, and it is these payments"""
    return [(r['period_begin'], r['period_end'], usd(r['dollars']), "the African Union's development agency" if 'AFRICAN UNION' in r['receiver'] else r['receiver'], r['purpose']) for r in sorted(rows(folder, 'good_ventures_gene_drive_grants.tsv'), key=lambda r: (r['receiver'] != 'AFRICAN UNION DEVELOPMENT AGENCY', r['period_begin'])) if r['status'] == 'PF-paid']


def tables(folder):
    return {
        'the_awards.tsv': (['day', 'dollars', 'to', 'title'], awards(folder)),
        'the_foundation_paid.tsv': (['year_from', 'year_to', 'dollars', 'to', 'purpose_as_printed'], paid(folder)),
    }


if __name__ == '__main__':
    F = sys.argv[1]
    v = lambda t: int(t.strip('$').replace(',', ''))
    A = awards(F)
    print(len(A), 'awards', sum(v(a[1]) for a in A), '| African Union', sum(v(a[1]) for a in A if 'African Union' in a[2]), '| after August 2025', sum(v(a[1]) for a in A if a[0] > '2025-08-31'))
    for n, (h, L) in tables(F).items():
        print(n, h)
        for r in L:
            print('  ', r)
