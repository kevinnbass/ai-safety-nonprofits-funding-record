"""The awards of Open Philanthropy, now Coefficient Giving, to 1Day Sooner, out of the archive of its grant pages.
python3 -IB data/count_covid.py FOLDER     FOLDER holds the saved papers of sources.tsv"""
import csv
import re
import sys
from pathlib import Path

ABOUT = (('for COVID-19 human challenge trials', 'Covid trials'), ('several neglected diseases', 'trials for several neglected diseases'), ('indoor air sanitization', 'trials for several diseases, clean indoor air'), ('related scientific, regulatory, and policy measures', 'trials in general, rules and policy'))


def awards(folder):
    out = []
    for r in csv.DictReader(open(Path(folder) / 'cg_grants_archive.csv', encoding='utf-8')):
        if r['Organization Name'] != '1Day Sooner':
            continue
        month, year = r['Date'].split()
        who = re.search(r'Grant Investigator: (\w+ \w+)', r['Details'])
        out.append((int(year), month, '$' + r['Amount'].strip('$').split('.')[0], next(b for a, b in ABOUT if a in r['Details']), who[1] if who else 'not named'))
    M = 'January February March April May June July August September October November December'.split()
    return [(f'{m} {y}', d, w, p) for y, m, d, w, p in sorted(out, key=lambda r: (r[0], M.index(r[1])))]


def tables(folder):
    return {'the_awards.tsv': (['month', 'dollars', 'what_the_page_is_about', 'grant_investigator_on_the_page'], awards(folder))}


if __name__ == '__main__':
    A = awards(sys.argv[1])
    v = lambda t: int(t.strip('$').replace(',', ''))
    print(len(A), 'awards', sum(v(a[1]) for a in A), '| in 2020', sum(v(a[1]) for a in A if a[0].endswith('2020')))
    for a in A:
        print('  ', a)
