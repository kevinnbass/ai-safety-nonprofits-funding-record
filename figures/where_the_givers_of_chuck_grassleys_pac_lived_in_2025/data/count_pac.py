"""Counts the people who gave to the Hawkeye PAC out of its raw reports to the Federal Election Commission.
python3 -IB data/count_pac.py FOLDER     FOLDER holds N.fec, one file a report (https://docquery.fec.gov/dcdev/posted/N.fec), the numbers are in tables/the_reports.tsv
A person is a name; the names themselves are never printed. Line 11(a) has the gifts that go straight to the PAC, line 12 what comes through the joint Hawkeye Fund.
Memo lines (X) are no money of their own. Two of them move a part of a gift to a second person, who counts as a person."""
import datetime
import sys
from collections import defaultdict
from pathlib import Path


def lines(p):
    t = Path(p).read_bytes().decode('cp1252', 'replace').replace('\r', '').split('\n')
    return [[c.strip().strip('"') for c in x.split('\x1c')] for x in t]


def day(t):
    return datetime.date(int(t[:4]), int(t[4:6]), int(t[6:8]))


def gifts(folder, numbers):
    """report, day, dollars, name, town, state, employer of every gift of a person"""
    out = []
    for n in numbers:
        for p in lines(Path(folder) / f'{n}.fec'):
            if not p[0].startswith('SA11A') or p[5] != 'IND':
                continue
            if len(p) > 42 and p[42] == 'X' and 'REATTRIBUTION' not in p[43].upper():
                continue
            out.append((n, day(p[19]), float(p[20]), (p[7].upper(), p[8].upper().split(' ')[0]), p[14].upper(), p[15].upper(), p[23].upper()))
    return out


def joint(folder, numbers):
    """report, day, dollars, name, town, state of every share of a person in the joint fund, and by year the money that came out of the fund, from people and from PACs"""
    out, net = [], defaultdict(float)
    for n in numbers:
        for p in lines(Path(folder) / f'{n}.fec'):
            if p[0] != 'SA12':
                continue
            if p[5] == 'IND':
                out.append((n, day(p[19]), float(p[20]), (p[7].upper(), p[8].upper().split(' ')[0]), p[14].upper(), p[15].upper()))
            elif p[42] != 'X':
                net[day(p[19]).year] += float(p[20])
    return out, net


def weeks(g):
    """the best seven days in a row"""
    a = sorted((x[1], x[2]) for x in g)
    return sorted({(sum(v for d, v in a if s <= d < s + datetime.timedelta(7)), s) for s, _ in a}, reverse=True)


def by(g, k):
    s, n = defaultdict(float), defaultdict(set)
    for x in g:
        s[k(x)] += x[2]
        n[k(x)].add(x[3])
    return sorted(((round(v), len(n[q]), q) for q, v in s.items()), key=lambda r: (-r[0], r[2]))


if __name__ == '__main__':
    F = Path(sys.argv[1])
    G = gifts(F, sorted((p.stem for p in F.glob('*.fec')), key=int))
    J, net = joint(F, sorted((p.stem for p in F.glob('*.fec')), key=int))
    print('through the joint fund:', len(J), 'shares,', {y: round(v) for y, v in sorted(net.items())}, 'names of 2013 to 2024 with it', len({x[3] for x in G + J if x[1].year < 2025}), 'Iowa', len({x[3] for x in G + J if x[1].year < 2025 and x[5] == 'IA'}), 'Berkeley', sum(x[4].startswith('BERK') for x in J))
    print('years of 2013 to 2024 without Iowa', [y for y in range(2013, 2025) if not any(x[1].year == y and x[5] == 'IA' for x in G + J)])
    old, y25, y26 = ([x for x in G if a <= x[1].year <= b] for a, b in ((2013, 2024), (2025, 2025), (2026, 2026)))
    print('2013 to 2024:', len(old), 'gifts,', len({x[3] for x in old}), 'names, Iowa', len({x[3] for x in old if x[5] == 'IA'}), 'names, Berkeley', sum(x[4].startswith('BERK') and x[5] == 'CA' for x in old), 'gifts, best seven days', [(round(v), str(d)) for v, d in weeks(old)[:3]])
    print('2025:', len({x[3] for x in y25}), 'names,', round(sum(x[2] for x in y25)), 'dollars, best seven days', [(round(v), str(d)) for v, d in weeks(y25)[:2]])
    print(by(y25, lambda x: x[5]))
    print(by(y25, lambda x: (x[4], x[5])))
    print('2026:', round(sum(x[2] for x in y26)), 'Berkeley', sum(x[4].startswith('BERK') for x in y26))
    print('by year', [(y, round(sum(x[2] for x in G if x[1].year == y))) for y in range(2013, 2027)])
