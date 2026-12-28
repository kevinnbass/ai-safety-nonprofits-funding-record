"""Counts how many of the four Senate campaigns stand in one ActBlue order, out of ActBlue's raw monthly reports to the Federal Election Commission.
python3 -IB data/count_orders.py N.fec ...     (https://docquery.fec.gov/dcdev/posted/N.fec, several gigabytes each; a file with only the lines of the four campaigns does as well)
An order is what one person (last name, first name, zip code) gave on one day under neighboring numbers, at most 12 apart. ActBlue numbers every gift it handles. No name is printed."""
import re
import sys
from collections import Counter, defaultdict

FOUR = {'C00343871': 'Schiff', 'C00915645': 'Turek', 'C00955609': 'Jackson', 'C00897751': 'Flanagan'}
APART = 12


def orders(path, apart=APART):
    """every order with at least one of the four: a list of (number, campaign, dollars, day, State, employer)"""
    g = defaultdict(list)
    with open(path, 'rb') as f:
        for raw in f:
            if b'SA11AI_' not in raw:
                continue
            p = [c.strip().strip('"') for c in raw.decode('cp1252', 'replace').rstrip('\r\n').split('\x1c')]
            m = re.search(r'\((C\d{8})\)', p[43]) if len(p) > 43 else None
            if m and m[1] in FOUR and p[2].startswith('SA11AI_'):
                g[p[7].upper(), p[8].upper(), p[16][:5], p[19]].append((int(p[2][7:]), FOUR[m[1]], float(p[20]), f'{p[19][:4]}-{p[19][4:6]}-{p[19][6:]}', p[15], p[23]))
    out = []
    for v in g.values():
        v.sort()
        b = [v[0]]
        for x in v[1:]:
            if x[0] - b[-1][0] <= apart:
                b.append(x)
            else:
                out.append(b)
                b = [x]
        out.append(b)
    return out


def names(o):
    return len({x[1] for x in o})


if __name__ == '__main__':
    for q in sys.argv[1:]:
        o = orders(q)
        print(q, len(o), 'orders with at least one of the four; how many of the four:', sorted(Counter(map(names, o)).items()))
        for b in sorted(b for b in o if names(b) == 4 or (names(b) == 3 and min(x[2] for x in b) >= 1000)):
            print('  ', b[0][3], b[0][0], b[-1][0], ', '.join(x[1] for x in b), [x[2] for x in b])
