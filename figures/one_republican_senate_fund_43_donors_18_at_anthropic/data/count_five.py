"""Follows the gifts to One Team Senate Majority (C00897918) from its own report for July to September 2026 into the reports of its members, all of them raw reports to the Federal Election Commission.
python3 -IB data/count_five.py FOLDER     FOLDER holds N.fec, one file a report (https://docquery.fec.gov/dcdev/posted/N.fec)
In a member's report the fund's transfer is a line of its own (12, and 17 for the party's legal account), and the givers behind it stand as memo lines (X). No name is printed."""
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

FUND = 'C00897918'
REPORT = '2024256'
SENATORS = {'C00895763': 'Ashley Moody', 'C00896092': 'Ashley Moody', 'C00532465': 'Mike Rounds', 'C00571976': 'Mike Rounds', 'C00896019': 'Jon Husted', 'C00896688': 'Jon Husted',
            'C00570994': 'Dan Sullivan', 'C00571000': 'Dan Sullivan', 'C00832436': 'Pete Ricketts', 'C00832501': 'Pete Ricketts',
            'C00850610': 'ROGERS FOR SENATE', 'C00762328': 'Ashley for Iowa', 'C00632323': 'Kansans for Marshall', 'C00027466': 'NRSC'}  # MR PAC is Mike Rogers's PAC and Fight On PAC Ashley Hinson's, DOC's PAC Roger Marshall's, by the fund's own form
FIVE = ('Ashley Moody', 'Mike Rounds', 'Jon Husted', 'Dan Sullivan', 'Pete Ricketts')
ELSEWHERE = {'2026545': 'Tim Scott', '2022366': 'Tom Cotton', '2025759': 'Roger Wicker'}


def lines(path):
    for x in Path(path).read_bytes().decode('cp1252', 'replace').replace('\r', '').split('\n'):
        p = [c.strip().strip('"') for c in x.split('\x1c')]
        if len(p) > 20:
            yield p


def letters(t):
    return re.sub(r'[^A-Z]', '', t.upper())


def person(p):
    """last name (behind a hyphen only its last part) and first word of the first name; a trust by its name"""
    if p[5] != 'IND':
        return letters(p[6]) + '|'
    return letters(p[7].split('-')[-1]) + '|' + (re.sub(r'[^A-Z ]', '', p[8].upper()).split() or [''])[0]


def earlier(p):
    """a memo line dated in 2025 or in January to June 2026"""
    return '20250101' <= p[19] < '20260701'


def memo(p):
    return len(p) > 42 and p[42] == 'X'


def day(s):
    return f'{s[:4]}-{s[4:6]}-{s[6:]}'


def home(p):
    """first name, zip code, house number and the start of the street, only to find the same donor again"""
    return (re.sub(r'[^A-Z ]', '', p[8].upper()).split() or [''])[0], p[16][:5], re.match(r'\d*', p[12])[0], letters(p[12])[:6]


def gave(folder):
    """donor: [(day, dollars)], the employer, and other ways to the same donor (the people behind a trust, the name the wrong way round, the same first name and address), out of the fund's own report. The lines of WinRed are memo lines and no donors"""
    g, e, other, trust = defaultdict(list), {}, {}, None
    for p in lines(Path(folder) / f'{REPORT}.fec'):
        if not p[0].startswith('SA11') or len(p) < 44:
            continue
        k = person(p)
        if not memo(p):
            g[k].append((day(p[19]), round(float(p[20]), 2)))
            e[k] = p[23].upper()
            if p[5] == 'IND':
                other[letters(p[8].split()[0]) + '|' + letters(p[7].split('-')[-1])] = k
                other[home(p)] = k
            trust = k if p[5] == 'ORG' else trust
        elif 'TRUST' in p[43].upper():
            other[k] = trust
    return g, e, other


def followed(folder, strangers=None):
    """donor, committee number, its name, dollars, report: the memo lines behind the fund's transfers in the members' reports.
    A line counts by the transfer it hangs on. A line with an earlier date is an earlier gift only where the donor would otherwise have more followed than given."""
    g, _, other = gave(folder)
    out, old = [], []
    for f in sorted(Path(folder).glob('*.fec')):
        if f.stem == REPORT or f.stem in ELSEWHERE:
            continue
        head = f.read_bytes()[:3000].decode('cp1252', 'replace').split('\n')[1].split('\x1c')
        cmte, name = head[1].strip('"'), head[2].strip('" ')
        own, memos = set(), []
        for p in lines(f):
            if p[0] in ('SA12', 'SA17'):
                p += [''] * (44 - len(p))
                if memo(p):
                    memos.append(p)
                elif FUND in p or 'ONE TEAM' in p[6].upper():
                    own.add(p[2])
        itself = {person(p) for p in memos if p[5] == 'ORG'}  # a trust with a line of its own: the lines of the people behind it are the same money
        for p in memos:
            if p[3] not in own and 'ONE TEAM' not in p[43].upper():
                continue
            k = person(p)
            if k not in g:
                k = other.get(k) or (other.get(home(p)) if p[5] == 'IND' else None)
                if k in itself:
                    continue
            if k in g:
                (old if earlier(p) else out).append((k, cmte, name, round(float(p[20]), 2), f.stem))
            elif strangers is not None and not earlier(p):
                strangers.append((f.stem, p[5], p[19], p[20], p[7], p[8]))
    for x in old:
        if sum(y[3] for y in out if y[0] == x[0]) + x[3] <= sum(v for _, v in g[x[0]]) + .01:
            out.append(x)
    return out


def picture(folder):
    """one row a donor: Anthropic or not, days, dollars, what was followed to whom"""
    g, e, _ = gave(folder)
    to = defaultdict(lambda: defaultdict(float))
    for k, c, n, v, r in followed(folder):
        to[k][SENATORS.get(c, n)] += v
    for k in to:
        if sum(to[k].values()) > sum(v for _, v in g[k]) + .01:
            raise ValueError('a donor with more followed than given')
    return [dict(person=k, anthropic='ANTHROPIC' in e[k], first=min(g[k])[0], last=max(g[k])[0], dollars=round(sum(v for _, v in g[k]), 2), gifts=g[k], to=dict(to[k])) for k in sorted(g, key=lambda k: (min(g[k])[0], sum(v for _, v in g[k])))]


def elsewhere(folder):
    """gifts of the 18 to the funds and committees of Scott, Cotton and Wicker, July 13 to August 6, 2026: donor, senator, day, dollars, report"""
    a = {x['person'] for x in picture(folder) if x['anthropic']}
    return sorted((person(p), s, day(p[19]), round(float(p[20]), 2), n) for n, s in ELSEWHERE.items() for p in lines(Path(folder) / f'{n}.fec') if p[0].startswith('SA11') and p[5] == 'IND' and not memo(p) and person(p) in a and '20260713' <= p[19] <= '20260806')


if __name__ == '__main__':
    P = picture(sys.argv[1])
    A, O = [x for x in P if x['anthropic']], [x for x in P if not x['anthropic']]
    print(len(P), 'donors,', round(sum(x['dollars'] for x in P), 2), 'dollars;', len(A), 'at Anthropic,', round(sum(x['dollars'] for x in A), 2))
    print('of the 18 followed to one or two of the five:', sum(bool(set(x['to']) & set(FIVE)) for x in A), '; to any other senator or candidate through this fund:', sum(bool(set(x['to']) - set(FIVE) - {'NRSC'}) for x in A))
    S, N = Counter(), Counter()
    for x in A:
        for s, v in x['to'].items():
            S[s] += v
            N[s] += 1
    print({s: (N[s], round(S[s], 2)) for s in S}, 'not found', round(sum(x['dollars'] for x in A) - sum(S.values()), 2))
    T = [x for x in O if set(x['to']) - {'NRSC'}]
    print(len(T), 'others with a senator or candidate,', sum(bool(set(x['to']) - set(FIVE) - {'NRSC'}) for x in T), 'of them outside the five,', sum('ROGERS FOR SENATE' in x['to'] for x in T), 'at Mike Rogers')
    W = elsewhere(sys.argv[1])
    print(len({w[0] for w in W}), 'of the 18 gave to Scott, Cotton or Wicker, too:', Counter(s for _, s in {(w[0], w[1]) for w in W}))
