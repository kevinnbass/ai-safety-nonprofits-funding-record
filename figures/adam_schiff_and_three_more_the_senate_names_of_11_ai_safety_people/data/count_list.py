"""Counts who gave to the same four Senate campaigns in a single day, and who gave Jack Reed how much in a single day, out of the raw reports to the Federal Election Commission.
python3 -IB data/count_list.py FOLDER     FOLDER holds N.fec, one file a report (https://docquery.fec.gov/dcdev/posted/N.fec): the four below, and Reed's eight in FOLDER/reed
A person is a last name, the first word of the first name and a State; the names themselves are never printed. Memo lines (X) are no money of their own."""
import sys
from collections import Counter, defaultdict
from pathlib import Path

FOUR = {'2026014': 'Adam Schiff', '2027547': 'Josh Turek', '2026344': 'Troy Jackson', '2026364': 'Peggy Flanagan'}
REED = ('1886867', '1901919', '1938532', '1940042', '1964002', '2005024', '2010067', '2023779')


def gifts(path):
    """person, day, dollars, town, State, employer, occupation"""
    for x in Path(path).read_bytes().decode('cp1252', 'replace').replace('\r', '').split('\n'):
        p = [c.strip().strip('"') for c in x.split('\x1c')]
        if p[0].startswith('SA11A') and len(p) > 24 and p[5] == 'IND' and not (len(p) > 42 and p[42] == 'X'):
            yield (p[7].upper(), (p[8].upper() + ' ').split(' ')[0], p[15]), f'{p[19][:4]}-{p[19][4:6]}-{p[19][6:]}', float(p[20]), p[14], p[15], p[23], p[24]


def four(folder):
    """everybody with a gift to all four campaigns in a single day: day, town, State, employer, occupation, the four sums"""
    s, e = defaultdict(lambda: defaultdict(float)), {}
    for n in FOUR:
        for k, d, v, town, st, emp, occ in gifts(Path(folder) / f'{n}.fec'):
            s[k, d][n] += v
            e[k, d] = (town, st, emp, occ)
    return sorted((d, *e[k, d], *(v[n] for n in FOUR)) for (k, d), v in s.items() if len(v) == 4)


def reed(folder):
    """how many people gave Reed this sum in a single day: Counter, and the days of the sum of $6,500"""
    s, e = defaultdict(float), {}
    for n in REED:
        for k, d, v, town, st, emp, occ in gifts(Path(folder) / 'reed' / f'{n}.fec'):
            s[k, d] += v
            e[k, d] = (town, st, emp)
    return Counter(round(v) for v in s.values()), sorted((d, *e[k, d]) for (k, d), v in s.items() if v == 6500)


if __name__ == '__main__':
    a = four(sys.argv[1])
    print(len(a), 'people gave to all four in a single day,', sum(min(x[5:]) >= 1000 for x in a), 'of them $1,000 or more to each')
    for x in a:
        if min(x[5:]) >= 1000:
            print(x)
    c, r = reed(sys.argv[1])
    print('Reed, a single day:', sorted(((v, n) for v, n in c.items() if v >= 5000), reverse=True))
    print(r)
