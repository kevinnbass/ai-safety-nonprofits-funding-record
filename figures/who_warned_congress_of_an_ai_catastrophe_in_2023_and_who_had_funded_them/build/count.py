"""Counts this page again from its tables and stops at a changed number.  python3 -IB build/count.py --check
With copies of the papers in one folder: python3 -IB build/count.py --papers FOLDER"""
import csv, hashlib, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
O = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(O/'build'))
from people import people
F = []


def need(ok, what):
    if not ok:
        F.append(what)


def rows(n, base=O, quoting=csv.QUOTE_NONE):
    return list(csv.DictReader(open(base/n, encoding='utf-8', newline=''), delimiter='\t', quoting=quoting))


W, A, S = rows('tables/WHOLE.tsv'), rows('tables/awards.tsv'), rows('sources.tsv')
P = people(O/'tables'/'WHOLE.tsv')
T, LIM, ALT = ((O/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
need(len(W) == 144 and len({r['address'] for r in W}) == 37 and len(P) == 120, '144 appearances, 37 hearings, 120 people')
need(all(r['mark'] in 'ABCD' and r['second_mark'] in ('A', 'B', 'C', 'D', '-') and r['words'] for r in W), 'a mark or words missing')
app = {g: (sum(r['mark'] == 'A' for r in W if r['group'] == g), sum(r['group'] == g for r in W)) for g in ('tie', 'no tie', 'unclear', 'government')}
need(app == {'tie': (11, 22), 'no tie': (6, 105), 'unclear': (1, 2), 'government': (5, 15)}, f'appearances {app}')
ppl = {g: tuple(sum(p[k] for p in P.values() if p['group'] == g) for k in ('warned', 'clear', 'loose'))+(sum(p['group'] == g for p in P.values()),) for g in ('tie', 'no tie', 'unclear')}
need(ppl == {'tie': (9, 6, 11, 16), 'no tie': (6, 0, 10, 102), 'unclear': (1, 0, 1, 2)}, f'people {ppl}')
print('people (warned, clear, also second mark, all):', ppl)
print('appearances (warned, all):', app)
for s in ('| **16** | **9** | **6** |', '| **102** | **6** | **0** |', '| 2 | 1 | 0 |', '11 of 22 with the tie, 6 of 105 without', '| 9 of 16 | 6 of 102 |', '| 6 of 16 | 0 of 102 |', '| 11 of 16 | 10 of 102 |', '| 10 of 18 | 6 of 102 |', '| 9 of 16 | 7 of 104 |'):
    need(s in T, 'README: '+s)
need('9 of 16' in ALT and '6 of 102' in ALT and '6 are dark red' in ALT and '3 light red' in ALT, 'ALT')
total = {}
for a in A:
    if a['paper'] == "the donor's list":
        total[a['employer']] = total.get(a['employer'], 0)+int(a['dollars'])
need(total['CSET, Georgetown'] == 105250000 and sum(int(a['dollars']) for a in A if a['employer'] == 'RAND' and a['dated'] < '2023-03-08') == 55751 and '$55,751' in LIM, 'CSET or RAND')
first = {}
for r in W:
    if r['group'] == 'tie' and r['worked_at'] != 'Anthropic':
        first[r['worked_at']] = max(first.get(r['worked_at'], ''), r['day'])
for e, d in first.items():
    mine = [a for a in A if a['employer'] == e]
    need(mine and all(a['dated'].replace('year to ', '') < d for a in mine), 'an award of '+e+' is missing or later than the hearing')
if '--papers' in sys.argv:
    D = Path(sys.argv[sys.argv.index('--papers')+1])
    for s in S:
        if s['file'] != '-':
            need((D/s['file']).exists() and hashlib.sha256((D/s['file']).read_bytes()).hexdigest() == s['sha256_of_the_saved_file'], 'paper '+s['file'])
    L = {r['record']: r for r in rows('funder_list_2026-12-23.tsv', D, csv.QUOTE_MINIMAL)}
    for a in A:
        if a['paper'] == "the donor's list":
            r = L[a['record_or_return']]
            need((r['dated'], int(float(r['dollars'])), r['title']) == (a['dated'], int(a['dollars']), a['purpose_in_the_paper']), 'award '+a['record_or_return'])
    M = {}
    for n in ('blind_1.tsv', 'blind_2.tsv', 'added_3.tsv'):
        for r in rows(n, D):
            M.setdefault(r['day'], []).append((r['mark'], r['second_mark'] or '-'))
    for d in M:
        need(sorted(M[d]) == sorted((r['mark'], r['second_mark']) for r in W if r['day'] == d), 'marks of '+d)
if '--check' in sys.argv and (O/'MANIFEST.sha256').exists():
    for l in (O/'MANIFEST.sha256').read_text().splitlines():
        h, n = l.split('  ', 1)
        need(hashlib.sha256((O/n).read_bytes()).hexdigest() == h, 'changed file '+n)
print('FAILED: '+'; '.join(F) if F else 'all numbers hold')
sys.exit(bool(F))
