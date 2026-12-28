"""Awards of Open Philanthropy, now Coefficient Giving, to eight groups that would abolish the police, prisons or ICE,
and to three more that called for defunding, out of the archive of its older grant pages.
python3 -IB data/count_awards.py FOLDER     FOLDER holds the saved papers of sources.tsv"""
import csv
import sys
from pathlib import Path

M = 'January February March April May June July August September October November December'.split()
POLICE_OR_PRISONS = ('National Council for Incarcerated and Formerly Incarcerated Women and Girls', 'Dignity and Power Now', 'Community Justice Exchange', 'Project NIA', 'Grassroots Leadership', 'HEARD')
ICE = ('Texas Organizing Project', 'Mijente')
ABOLISH = POLICE_OR_PRISONS + ICE
DEFUND = ('Impact Justice', "People's Action", 'Vera Institute of Justice')
FIND = {'HEARD': ('HEARD', 'Helping Educate to Advance'), 'Vera Institute of Justice': ('Vera Institute',), 'National Council for Incarcerated and Formerly Incarcerated Women and Girls': ('National Council for Incarcerated',)}
OTHER = ('Education Fund', 'Action Institute', 'PAC')


def awards(folder):
    csv.field_size_limit(10 ** 8)
    out = []
    for r in csv.DictReader(open(Path(folder) / 'cg_grants_archive.csv', encoding='utf-8-sig')):
        if r['Focus Area'] != 'Criminal Justice Reform':
            continue
        g = (r['Grant'] + ' ' + r['Organization Name']).replace('\u2019', "'")
        who = [n for n in ABOLISH + DEFUND if any(k in g for k in FIND.get(n, (n,)))]
        if not who or any(k in r['Organization Name'] or k in r['Grant'].split(' \u2014 ')[0] for k in OTHER):
            continue
        m, y = r['Date'].split()
        out.append((who[0], int(y), M.index(m) + 1, round(float(r['Amount'].strip('$').replace(',', ''))), r['Grant'].split(' \u2014 ')[-1].strip()))
    order = {n: i for i, n in enumerate(ABOLISH + DEFUND)}
    return [(n, 'police or prisons' if n in POLICE_OR_PRISONS else 'ICE' if n in ICE else 'defund', f'{M[m - 1]} {y}', f'${d:,}', t) for n, y, m, d, t in sorted(out, key=lambda q: (order[q[0]], q[1], q[2], q[3]))]


def tables(folder):
    A, H = awards(folder), ['group', 'would_abolish', 'month', 'dollars', 'title_of_the_page']
    return {'the_awards.tsv': (H, [a for a in A if a[1] != 'defund']),
            'three_more_that_called_for_defunding.tsv': (H[:1] + H[2:], [a[:1] + a[2:] for a in A if a[1] == 'defund'])}


if __name__ == '__main__':
    A = awards(sys.argv[1])
    v = lambda t: int(t.strip('$').replace(',', ''))
    for n in ABOLISH + DEFUND:
        a = [x for x in A if x[0] == n]
        print(n, len(a), f'${sum(v(x[3]) for x in a):,}', a[0][2], 'to', a[-1][2])
    for k in ('police or prisons', 'ICE', 'defund'):
        print(k, len([x for x in A if x[1] == k]), f"${sum(v(x[3]) for x in A if x[1] == k):,}")
