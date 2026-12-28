"""Counts the people whose money reached First in Texas PAC (C00812586), the leadership PAC of Representative Nathaniel Moran, out of its raw reports to the Federal Election Commission.
python3 -IB data/count_moran.py FOLDER     FOLDER holds N.fec, one file a report (https://docquery.fec.gov/dcdev/posted/N.fec)
Two ways in: straight (line 11), and through the joint fund Moran Victory Fund (line 12, the names stand in the memo lines behind each transfer).
A person is a last name, the first word of the first name and a State; where the PAC's reports print two middle initials for one such name, they are two people. A last name of two words may stand in two fields; then the zip code has to agree. No name is printed."""
import re
import sys
from collections import defaultdict
from pathlib import Path

PAC = ('1908926', '1956264', '1949039', '1955023', '1969516', '1977220', '2055212', '2055221', '2055232', '2055243', '2055257', '2055283', '2055295')
FIRST, LAST = '2026-08-20', '2026-09-24'
# papers that tie a giver to the AI safety world: gifts to Public First, to the PAC of Americans for Responsible Innovation, to the Guardrails Alliance, to the AI Policy Network's PAC; and one report that prints METR as the employer
GAVE = {'2020829': 'Public First', '2020830': 'Public First', '1908215': 'the PAC of Americans for Responsible Innovation', '1940636': 'the PAC of Americans for Responsible Innovation', '1965780': 'the PAC of Americans for Responsible Innovation', '1982202': 'the PAC of Americans for Responsible Innovation', '1993865': 'the Guardrails Alliance', '2000570': "the AI Policy Network's PAC", '2006889': "the AI Policy Network's PAC"}
LISTED = ('1908215', '1982202', '1938660')
WORKS = {'ANTHROPIC': 'Anthropic', 'ANTRHOPIC': 'Anthropic', 'REDWOOD RESEARCH': 'Redwood Research'}
TURQUOISE, PF = ('2014353', '2033430'), ('2020829', '2020830')


def lines(folder, n):
    for x in (Path(folder) / f'{n}.fec').read_bytes().decode('cp1252', 'replace').replace('\r', '').split('\n'):
        p = [c.strip().strip('"') for c in x.split('\x1c')]
        if len(p) > 24:
            yield p


def person(p):
    return p[7].upper(), (p[8].upper() + ' ').split(' ')[0], p[15]


def day(p):
    return f'{p[19][:4]}-{p[19][4:6]}-{p[19][6:]}'


def straight(folder, reports):
    """gifts of people, line 11, without memo lines: person, day, dollars, employer, report, zip code"""
    for n in reports:
        for p in lines(folder, n):
            if p[0].startswith('SA11A') and p[5] == 'IND' and not (len(p) > 42 and p[42] == 'X'):
                yield person(p), day(p), float(p[20]), p[23].upper(), n, p[16][:5]


def two_people(folder):
    """names under which the PAC's reports print two different middle initials"""
    m = defaultdict(set)
    for n in PAC:
        for p in lines(folder, n):
            if p[5] == 'IND' and p[9]:
                m[person(p)].add(p[9][0].upper())
    return {k for k, v in m.items() if len(v) > 1}


def gifts(folder):
    """every gift of a person that reached the PAC: person, day, dollars, straight or joint fund, employer, occupation, report"""
    out, two = [], two_people(folder)
    for n in PAC:
        for p in lines(folder, n):
            if p[5] == 'IND' and (p[0].startswith('SA11A') or p[0] == 'SA12'):
                out.append((person(p) + ((p[9][:1].upper(),) if person(p) in two else ()), day(p), float(p[20]), 'joint fund' if p[0] == 'SA12' else 'straight', p[23], p[24], n))
    return sorted(out, key=lambda g: (g[1], g[0]))


def two_words(folder):
    """person -> the same person with the middle name as the first half of the last name, and the zip code"""
    return {person(p): ((f'{p[9]} {p[7]}'.upper(), (p[8].upper() + ' ').split(' ')[0], p[15]), p[16][:5]) for n in PAC for p in lines(folder, n) if p[5] == 'IND' and p[9]}


def why(folder):
    """person -> why we count that person, by a paper of the same day or before"""
    g = gifts(folder)
    ties = defaultdict(list)
    back = {x: k for k, x in two_words(folder).items()}
    for n, to in GAVE.items():
        for k, d, v, e, _, z in straight(folder, [n]):
            ties[back.get((k, z), k)].append((d, f'gave to {to}'))
    for n in LISTED:
        for k, d, v, e, _, z in straight(folder, [n]):
            if e == 'METR':
                ties[back.get((k, z), k)].append((d, 'listed METR'))
    out = {}
    for k, d, v, w, e, o, n in g:
        if e.upper() in WORKS:
            out[k] = f'works at {WORKS[e.upper()]}'
        elif k not in out:
            t = sorted({x for x in ties.get(k, ()) if x[0] <= d})
            if t:
                day1 = {}
                for x in t:
                    day1.setdefault(x[1], x[0])
                out[k] = ', '.join(f'{x} ({q})' for x, q in day1.items())
    return out


def kinds(folder):
    """the people of the PAC in three kinds: AI safety donors, Texans, others"""
    y = why(folder)
    k = {g[0] for g in gifts(folder)}
    ai = {x for x in k if x in y}
    tx = {x for x in k - ai if x[2] == 'TX'}
    return ai, tx, k - ai - tx


def the_rule_of_the_joint_fund(folder):
    """the eleven who came through the joint fund: given to the fund, passed to the campaign, passed to the PAC"""
    ai = {k[:3] for k in kinds(folder)[0]}
    out = defaultdict(lambda: [0.0, 0.0, 0.0])
    for i, n, code in ((0, '2024287', 'SA11AI'), (1, '2023958', 'SA12'), (2, '2055257', 'SA12')):
        for p in lines(folder, n):
            if p[0] == code and p[5] == 'IND' and person(p) in ai and not (i == 0 and p[42] == 'X'):
                out[person(p)][i] += float(p[20])
    return sorted(tuple(v) for v in out.values() if v[2])


def pacs(folder):
    """gifts of other PACs: day, dollars, who"""
    return sorted((day(p), float(p[20]), p[6]) for n in PAC for p in lines(folder, n) if p[0] == 'SA11C')


def elsewhere(folder, ai):
    """what the AI safety donors had given Public First, and Turquoise PAC, the PAC of Senator Ben Ray Luján, in the five weeks"""
    ai = {k[:3] for k in ai}
    a = [(d, v) for k, d, v, e, n, z in straight(folder, PF) if k in ai]
    b = [(d, v) for k, d, v, e, n, z in straight(folder, TURQUOISE) if k in ai and FIRST <= d <= LAST]
    return sorted(a), sorted(b)


if __name__ == '__main__':
    F = sys.argv[1]
    G, (ai, tx, rest) = gifts(F), kinds(F)
    total = lambda s: sum(g[2] for g in G if g[0] in s)
    print(len(ai | tx | rest), 'people,', round(total(ai | tx | rest), 2), 'dollars')
    for n, s in (('AI safety donors', ai), ('Texans', tx), ('others', rest)):
        d = sorted(g[1] for g in G if g[0] in s)
        print(' ', len(s), n, round(total(s), 2), 'dollars, from', d[0], 'to', d[-1])
    print(len({g[0] for g in G if g[0] in tx and FIRST <= g[1] <= LAST}), 'Texans from', FIRST, 'to', LAST)
    p = pacs(F)
    print(len(p), 'gifts of other PACs,', sum(x[1] for x in p), 'dollars')
    a, b = elsewhere(F, ai)
    print('through the joint fund, given, to the campaign, to the PAC:', the_rule_of_the_joint_fund(F))
    print('Public First:', a, '| Turquoise PAC:', b)
