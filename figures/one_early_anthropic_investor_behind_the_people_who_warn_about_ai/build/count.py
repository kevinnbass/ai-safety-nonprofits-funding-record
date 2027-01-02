#!/usr/bin/env python3
"""Counts the recommendations that name Jaan Tallinn as a source and writes tables/.
  python3 build/count.py           writes the tables, then tests
  python3 build/count.py --check   writes nothing; exit 1 when a digit has changed
  python3 build/count.py --check --list FILE   also compares every row with the fund's page, saved by you
Python 3, standard library only.
How it counts: an amount with the sign for a matching pledge is conditional and stays out. In a row with two sources the
list has two amounts in the order of the names; only the amount that belongs to Tallinn is counted for Tallinn."""
import csv, html, os, re, sys
from collections import defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ME = 'Jaan Tallinn'
def tsv(n):
    with open(f'{ROOT}/sources/{n}.tsv', encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
ROWS, NAMES, KINDS = tsv('list_rows'), {r['name_on_the_list']: r['group_in_this_count'] for r in tsv('names')}, {r['group']: r['kind'] for r in tsv('kinds')}
def split(a):
    rec = pledge = 0
    for n, dag in re.findall(r'\$([\d,]+)(‡?)', a):
        if dag: pledge += int(n.replace(',', ''))
        else: rec += int(n.replace(',', ''))
    return rec, pledge
E = []  # year, group, alone?, Tallinn's sum, Tallinn's pledge, the other source's sum, the other source
for r in ROWS:
    who = re.split(r' & | and ', r['source']); parts = [split(p) for p in r['amount_as_printed'].split(' and ')]
    assert len(who) == len(parts) and ME in who and len(who) < 3, r
    i = who.index(ME); two = len(who) == 2
    E.append((re.search(r'20\d\d', r['round']).group(), NAMES[r['organization']], not two, *parts[i], sum(parts[1 - i]) if two else 0, who[1 - i] if two else ''))
ORDER = ['forecast', 'pause or laws', 'test', 'advise governments', 'chips', 'reporters', 'research']
THREE = ('2024', '2025', '2026')
def line(e, label):
    a, b = [x for x in e if x[2]], [x for x in e if not x[2]]
    return [label, len(a), len({x[1] for x in a}), sum(x[3] for x in a), sum(x[4] for x in a), len(b), len({x[1] for x in b}), sum(x[3] for x in b), sum(x[4] for x in b), sum(x[5] for x in b), len({x[1] for x in e}), sum(x[3] for x in e)]
HEAD = ['year', 'rows_tallinn_only', 'groups_tallinn_only', 'dollars_tallinn_only', 'matching_pledges_not_counted', 'rows_with_a_second_source', 'groups_with_a_second_source', 'dollars_tallinns_part', 'matching_pledges_tallinns_part_not_counted', 'dollars_second_source', 'groups_together', 'dollars_tallinn_together']
def by_year():
    ys = sorted({e[0] for e in E})
    return [HEAD] + [line([e for e in E if e[0] == y], y) for y in ys] + [line([e for e in E if e[0] in THREE], '2024 to 2026'), line(E, f'{ys[0]} to {ys[-1]}')]
def groups():
    d = defaultdict(lambda: [0, 0, 0, 0, 0, set()])
    for y, g, alone, v, p, o, _ in E:
        if y in THREE: x = d[g]; x[THREE.index(y)] += v; x[3] += p; x[4] += o; x[5].add(_)
    return {g: (*x[:3], sum(x[:3]), x[3], x[4], ', '.join(sorted(x[5] - {''}))) for g, x in d.items()}
G = groups()
def members(k): return sorted((g for g in G if KINDS.get(g) == k), key=lambda g: (-G[g][3], g))
def total(k=None): return sum(v[3] for g, v in G.items() if (KINDS.get(g) == k if k else g in KINDS))
def by_kind():
    t = [['kind', 'groups', 'dollars_2024_to_2026', 'largest_group', 'dollars_of_the_largest_group']]
    for k in ORDER: m = members(k); t.append([k, len(m), total(k), m[0], G[m[0]][3]])
    rest = [g for g in G if g not in KINDS]
    return t + [['the seven kinds together', len([g for g in G if g in KINDS]), total(), '', ''], ['other: all other groups, on AI or not', len(rest), sum(G[g][3] for g in rest), max(rest, key=lambda g: G[g][3]), max(G[g][3] for g in rest)], ['all', len(G), sum(v[3] for v in G.values()), '', '']]
def by_group():
    o = sorted(G, key=lambda g: (ORDER.index(KINDS[g]) if g in KINDS else 9, -G[g][3], g))
    return [['group', 'kind', '2024', '2025', '2026', 'dollars_together', 'matching_pledges_not_counted', 'dollars_of_a_second_source_not_counted', 'second_source']] + [[g, KINDS.get(g, 'other'), *G[g]] for g in o]
def out(t): return '\n'.join('\t'.join(map(str, r)) for r in t) + '\n'
TABLES = {'1_by_year': by_year, '2_by_kind': by_kind, '3_by_group': by_group}
def check(f=None):
    bad = []
    def ok(what, got, want):
        print('OK ' if got == want else 'BAD', what, got, '' if got == want else f'wanted {want}'); got == want or bad.append(what)
    for n, t in TABLES.items():
        with open(f'{ROOT}/tables/{n}.tsv', encoding='utf-8') as h: ok('table ' + n, h.read() == out(t()), True)
    ok('every group of a kind is on the list for 2024 to 2026', [g for g in KINDS if g not in G], [])
    ok('no row lost', sum(v[3] for v in G.values()), sum(e[3] for e in E if e[0] in THREE))
    s = [e for e in E if e[0] == '2025']
    ok("the fund's own total for 2025, $34.33 million, pledges included", round(sum(e[3] + e[4] for e in s) / 1e6, 2), 34.33)
    for what, want in WANT.items(): ok(what, eval(what, globals()), want)
    if f:
        with open(f, encoding='utf-8') as h: p = h.read()
        L = [[re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', x))).strip() for x in re.findall(r'(?is)<td[^>]*>(.*?)</td>', tr)] for tr in re.findall(r'(?is)<tr.*?</tr>', p)]
        ok("every row of the fund's page with Tallinn", sorted(r for r in L if r and ME in r[1]) == sorted(list(r.values()) for r in ROWS), True)
    print('ALL OK' if not bad else f'{len(bad)} BAD'); return bool(bad)
WANT = {
    'total()': 39859000, 'len([g for g in G if g in KINDS])': 51,
    'sum(e[3] for e in E if e[0] == "2026") + sum(e[4] for e in E if e[0] == "2026")': 38655000 + 12790000,
    "[total(k) for k in ORDER]": [4395000, 5807000, 4204000, 5334000, 2244000, 1910000, 15965000],
    "[G[g][3] for g in ('AI Futures Project', 'PauseAI', 'METR', 'Palisade Research', 'Amodo Design', 'Tarbell Center for AI Journalism', 'Legal Advocates for Safe Science and Technology', 'Institute for AI Policy and Strategy (IAPS)')]": [3345000, 1055000, 1099000, 1078000, 1094000, 1910000, 665000, 465000],
    'sum(e[3] for e in E if e[2])': 155210706, 'sum(e[3] for e in E if not e[2])': 17514000}
if __name__ == '__main__':
    a = sys.argv[1:]
    if '--check' not in a:
        os.makedirs(f'{ROOT}/tables', exist_ok=True)
        for n, t in TABLES.items():
            with open(f'{ROOT}/tables/{n}.tsv', 'w', encoding='utf-8') as h: h.write(out(t()))
    sys.exit(check(a[a.index('--list') + 1] if '--list' in a else None))
