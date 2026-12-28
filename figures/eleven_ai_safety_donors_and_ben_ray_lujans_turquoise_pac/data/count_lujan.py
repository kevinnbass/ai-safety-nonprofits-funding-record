"""Counts the gifts of people to Senator Ben Ray Luján's campaign (People for Ben, C00443689) and leadership PAC (Turquoise PAC, C00517235), out of their raw reports to the Federal Election Commission.
python3 -IB data/count_lujan.py FOLDER     FOLDER holds N.fec, one file a report (https://docquery.fec.gov/dcdev/posted/N.fec)
A person is a last name, the first word of the first name and a State. Memo lines (X) are no money of their own. No name is printed."""
import re
import sys
from collections import defaultdict
from pathlib import Path

PAC = ('1909323', '1943143', '1955707', '1955729', '1970241', '1978088', '1986004', '2000755', '2009093', '2014353', '2033430', '2058625', '2058812')
CAMPAIGN = ('1887899', '2026330', '2026394', '2026456', '2026501', '2026568', '2026614', '2027329', '2039261', '2058965')
ARI = ('1940636', '1965780', '2055542')
FIRST, LAST = '2026-08-27', '2026-09-30'


def lines(folder, reports):
    for n in reports:
        for x in (Path(folder) / f'{n}.fec').read_bytes().decode('cp1252', 'replace').replace('\r', '').split('\n'):
            p = [c.strip().strip('"') for c in x.split('\x1c')]
            if p[0].startswith('SA11') and len(p) > 24 and not (len(p) > 42 and p[42] == 'X'):
                yield p


def people(folder, reports):
    """person, day, dollars, town, State, employer, occupation"""
    for p in lines(folder, reports):
        if p[0].startswith('SA11A') and p[5] == 'IND':
            yield (p[7].upper(), (p[8].upper() + ' ').split(' ')[0], p[15]), f'{p[19][:4]}-{p[19][4:6]}-{p[19][6:]}', float(p[20]), p[14], p[15], p[23], p[24]


def both(folder):
    """everybody who gave to the PAC and to the campaign in the five weeks: day and dollars of the PAC, town, State, employer, occupation, day and dollars of the campaign; and how many people the campaign's reports name in these weeks"""
    c, t = defaultdict(list), defaultdict(list)
    for r, w in ((CAMPAIGN, c), (PAC, t)):
        for k, d, *x in people(folder, r):
            if FIRST <= d <= LAST:
                w[k].append((d, *x))
    out = []
    for k in set(c) & set(t):
        a, b = t[k][0], c[k][0]
        out.append((a[0], sum(x[1] for x in t[k]), a[2], a[3], a[4], a[5], b[0], sum(x[1] for x in c[k])))
    return sorted(out), len(c), {k for k in set(c) & set(t)}


def pac(folder):
    """all gifts of people to the PAC: day, dollars, is it one of those who gave to both in the five weeks, person"""
    k11 = both(folder)[2]
    return sorted((d, v, k in k11, k) for k, d, v, *x in people(folder, PAC))


def orders(path, apart=12):
    """ActBlue orders with Luján's campaign or PAC in them (one person, one day, numbers at most 12 apart): how many, and those with both"""
    g = defaultdict(list)
    with open(path, 'rb') as f:
        for raw in f:
            p = [c.strip().strip('"') for c in raw.decode('cp1252', 'replace').rstrip('\r\n').split('\x1c')]
            m = re.search(r'\((C00443689|C00517235)\)', p[43]) if len(p) > 43 else None
            if m and p[2].startswith('SA11AI_'):
                g[p[7].upper(), p[8].upper(), p[16][:5], p[19]].append((int(p[2][7:]), 'campaign' if m[1] == 'C00443689' else 'PAC', float(p[20]), f'{p[19][:4]}-{p[19][4:6]}-{p[19][6:]}', p[23]))
    n, out = 0, []
    for v in g.values():
        v = sorted(set(v))
        b = [v[0]]
        for x in v[1:] + [None]:
            if x and x[0] - b[-1][0] <= apart:
                b.append(x)
                continue
            n += 1
            if len({y[1] for y in b}) == 2:
                out.append(b)
            b = [x]
    return n, sorted(out, key=lambda b: b[0])


def through_the_joint_fund(folder):
    """people whose money reached the PAC through the Lujan Victory Fund: person, day, dollars, State (line 12, memo lines)"""
    out = []
    for n in PAC:
        for x in (Path(folder) / f'{n}.fec').read_bytes().decode('cp1252', 'replace').replace('\r', '').split('\n'):
            p = [c.strip().strip('"') for c in x.split('\x1c')]
            if p[0] == 'SA12' and p[5] == 'IND':
                out.append(((p[7].upper(), (p[8].upper() + ' ').split(' ')[0], p[15]), f'{p[19][:4]}-{p[19][4:6]}-{p[19][6:]}', float(p[20]), p[15]))
    return sorted(out, key=lambda x: x[1])


def gifts_of_the_group(folder):
    """what the PAC of Americans for Responsible Innovation gave to the Lujan Victory Fund and to the campaign: day, dollars, receiver, report"""
    out = []
    for n in ARI:
        for x in (Path(folder) / f'{n}.fec').read_bytes().decode('cp1252', 'replace').replace('\r', '').split('\n'):
            p = [c.strip().strip('"') for c in x.split('\x1c')]
            if p[0] == 'SB23' and len(p) > 24 and p[24] in ('C00720565', 'C00443689', 'C00517235'):
                out.append((f'{p[19][:4]}-{p[19][4:6]}-{p[19][6:]}', float(p[20]), p[6], n))
    return sorted(out)


if __name__ == '__main__':
    F = sys.argv[1]
    b, n, k = both(F)
    print(n, 'people named by the campaign in the five weeks,', len(b), 'of them gave to the PAC, too')
    for x in b:
        print('  ', *x)
    g = pac(F)
    print(len(g), 'gifts of people to the PAC,', sum(x[1] for x in g), 'dollars; the 11:', sum(x[1] for x in g if x[2]), '; before', FIRST, len({x[3] for x in g if x[0] < FIRST}), 'people')
    j = through_the_joint_fund(F)
    print(len({x[0] for x in j}), 'people through the joint fund,', sum(x[2] for x in j), 'dollars')
    if (Path(F) / 'actblue_lujan.lines').exists():
        n, o = orders(Path(F) / 'actblue_lujan.lines')
        print(n, 'orders,', len(o), 'with both')
