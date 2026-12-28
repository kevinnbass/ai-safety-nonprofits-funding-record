"""Counts the people who gave $500 or more to American Dream for All PAC (C00946483), the leadership PAC of Manny Rutinel, out of its raw reports to the Federal Election Commission, and what they had given to Rutinel's campaign before.
python3 -IB data/count_rutinel.py FOLDER     FOLDER holds N.fec, one file a report (https://docquery.fec.gov/dcdev/posted/N.fec)
Two ways in: straight (line 11), and through the joint fund Manny Rutinel Victory Fund (line 12, the names stand in the memo lines behind each transfer).
A person is a last name (letters only, without hyphens and blanks), the first word of the first name and a State; between the PAC and the campaign the same employer does for the State. An AI safety donor lists an employer of that world in the PAC's own report, or has a paper of the same day or before, with the same first three digits of the zip code. No name is printed."""
import re
import sys
from collections import defaultdict
from pathlib import Path

PAC = ('1978041', '1985889', '1999844', '2008744', '2014294', '2031848', '2036399', '2056549')
CAMPAIGN = ('1886793', '1903273', '1921489', '1943158', '1966670', '1985081', '1996970', '2059020', '2059096', '2059129')
PRIMARY, OPENED = '2026-06-30', '2026-04-06'
WORKS = {'ANTHROPIC': 'Anthropic', 'ANTHROPIC PBC': 'Anthropic', 'OPEN PHILANTHROPY': 'Open Philanthropy', 'AI FUTURES PROJECT': 'the AI Futures Project', 'AVERI': 'AVERI', '80000 HOURS': '80,000 Hours'}
# papers that tie a giver to the AI safety world: a report that prints one of these employers, or a gift to a PAC of that world
LISTED = ('1958064', '2010862', '1908215')
GAVE = {'1908215': 'the PAC of Americans for Responsible Innovation', '1993865': 'the Guardrails Alliance'}


def lines(folder, n):
    for x in (Path(folder) / f'{n}.fec').read_bytes().decode('cp1252', 'replace').replace('\r', '').split('\n'):
        p = [c.strip().strip('"') for c in x.split('\x1c')]
        if len(p) > 24:
            yield p


def person(p):
    return re.sub('[^A-Z]', '', p[7].upper()), re.sub('[^A-Z]', '', (p[8].upper() + ' ').split(' ')[0]), p[15]


def day(p):
    return f'{p[19][:4]}-{p[19][4:6]}-{p[19][6:]}'


def usd(v):
    return f'${v:,.2f}'.replace('.00', '')


def people(folder):
    """one row a person who gave to the PAC, by the day of the first gift"""
    g = defaultdict(list)
    for n in PAC:
        for p in lines(folder, n):
            if p[5] == 'IND' and (p[0] == 'SA11AI' and not (len(p) > 42 and p[42] == 'X') or p[0] == 'SA12'):
                g[person(p)].append((day(p), float(p[20]), 'joint fund' if p[0] == 'SA12' else 'straight', p[23], p[24], p[16][:3], p[16][:5]))
    ties = defaultdict(list)
    for n in {*LISTED, *GAVE}:
        for p in lines(folder, n):
            if p[0].startswith('SA11A') and p[5] == 'IND':
                e = 'METR' if p[23].upper() == 'METR' else WORKS.get(p[23].upper())
                if n in LISTED and e:
                    ties[person(p), p[16][:3]].append((day(p), f'listed {e}'))
                if n in GAVE:
                    ties[person(p), p[16][:3]].append((day(p), f'gave to {GAVE[n]}'))
    out = []
    before, same = campaign(folder), by_employer(folder)
    for k, v in g.items():
        v.sort()
        d = v[0][0]
        why = next((f'lists {WORKS[x[3].upper()]}' for x in v if x[3].upper() in WORKS), '')
        if not why:
            t = {}
            for q, w in sorted({t for t in ties.get((k, v[0][5]), ()) if t[0] <= d}):
                t.setdefault(w, q)
            why = ', '.join(f'{w} ({q})' for w, q in t.items())
        c = sum(a for key in {k} | {q for x in v for q, z in same.get((k[1], employer(x[3])), ()) if q[0] == k[0] or z == x[6] and (q[0].endswith(k[0]) or k[0].endswith(q[0]))} for q, a, e in before[key] if q < d and e == 'P2026')
        out.append(dict(day=d, dollars=round(sum(x[1] for x in v), 2), way=' and '.join(sorted({x[2] for x in v})), state=k[2], kind='AI safety donor' if why else 'Coloradan' if k[2] == 'CO' else 'other', why=why, employer=v[0][3], work=v[0][4], primary=c, last=max(x[0] for x in v)))
    return sorted(out, key=lambda r: (r['day'], r['kind'], r['state'], r['employer'], r['dollars']))


def employer(t):
    """an employer that tells people apart; '' for the words that don't"""
    t = WORKS.get(t.upper(), t.upper())
    return '' if t in ('', 'NOT EMPLOYED', 'SELF EMPLOYED', 'SELF-EMPLOYED', 'RETIRED', 'NONE', 'INFORMATION REQUESTED') else t


def by_employer(folder):
    """first name and employer -> the campaign's donors. Somebody who moved to another State, or whose last name of two words stands with one word in another report, is found by first name, last name and employer, and for half a last name by the zip code, too."""
    out = defaultdict(set)
    for n in CAMPAIGN:
        for p in lines(folder, n):
            if p[5] == 'IND' and employer(p[23]):
                out[person(p)[1], employer(p[23])].add((person(p), p[16][:5]))
    return out


def campaign(folder):
    """what each person had given to the campaign, by all its reports to Nov. 23, 2026: day, dollars, election; refunds taken off"""
    out = defaultdict(list)
    for n in CAMPAIGN:
        for p in lines(folder, n):
            if p[5] == 'IND':
                memo = len(p) > 42 and p[42] == 'X'
                if p[0].startswith('SA11A') and not memo or p[0] == 'SA12' and memo:
                    out[person(p)].append((day(p), float(p[20]), p[17]))
                elif p[0].startswith('SB20A') and not memo:
                    out[person(p)].append((day(p), -float(p[20]), p[17]))
    return out


def by_state(folder, last):
    """named donors of the campaign to a day: State group, people, dollars"""
    s = defaultdict(lambda: [0, 0.0])
    for k, v in campaign(folder).items():
        a = sum(x[1] for x in v if x[0] <= last)
        if a > 0:
            z = {'CO': 'Colorado', 'CA': 'California'}.get(k[2], 'all other places')
            s[z][0] += 1
            s[z][1] += a
    return [(z, s[z][0], round(s[z][1], 2)) for z in ('Colorado', 'California', 'all other places')]


def unnamed(folder):
    """small gifts without a name, report by report (the detailed summary page)"""
    out = []
    for n in PAC:
        h = [c.strip().strip('"') for c in (Path(folder) / f'{n}.fec').read_bytes().decode('cp1252').split('\n')[1].split('\x1c')]
        out.append((n, f'{h[14][:4]}-{h[14][4:6]}-{h[14][6:]}' if len(h[14]) == 8 else '', float(h[30] or 0)))
    return out


def paid(folder):
    """what the PAC gave to campaigns, parties and other committees: day, dollars, who"""
    return sorted((day(p), float(p[20]), p[6]) for n in PAC for p in lines(folder, n) if p[0] in ('SB23', 'SB29'))


if __name__ == '__main__':
    F = sys.argv[1]
    P = people(F)
    for name, R in (('to the primary', [r for r in P if r['day'] <= PRIMARY]), ('to Nov. 23, 2026', P)):
        print(name, len(R), 'people,', sum(r['dollars'] for r in R), 'dollars;', *[(k, sum(r['kind'] == k for r in R), sum(r['dollars'] for r in R if r['kind'] == k)) for k in ('AI safety donor', 'Coloradan', 'other')], '| smallest', min(r['dollars'] for r in R))
    a = [r for r in P if r['day'] <= PRIMARY]
    print(sum(r['primary'] >= 3500 for r in a), 'of the', len(a), 'had given the campaign $3,500 or more for the primary before;', sum(r['primary'] >= 3500 for r in a if r['kind'] == 'AI safety donor'), 'AI safety donors')
    print('list Anthropic:', sum(r['why'] == 'lists Anthropic' for r in a), 'of', sum(r['kind'] == 'AI safety donor' for r in a))
    print('the campaign before the PAC opened:', by_state(F, OPENED), '| to the primary:', by_state(F, PRIMARY))
    print('small gifts without a name:', unnamed(F))
