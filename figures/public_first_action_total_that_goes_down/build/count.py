"""python3 -IB build/count.py --check   holds README.md and LIMITS.md against the tables, does the subtractions and the days again, and finds every quotation of the page in tables/quotations.tsv."""
import csv, datetime, hashlib, re
from pathlib import Path
P = Path(__file__).resolve().parents[1]
def rd(n):
    with open(P / n, encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
R, L = ((P / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md'))
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
T, Q = rd('tables/totals.tsv'), rd('tables/quotations.tsv')
S, W = {r['source_id']: r for r in rd('sources.tsv')}, {r['id']: r for r in Q}
day = lambda s: datetime.date(*map(int, s.split('-')))
# the totals
ok([r['day'] for r in T] == ['2026-02-25', '2026-04-02', '2026-06-30', '2026-08-20', '2026-08-27', '2026-09-24', '2026-10-09', '2026-10-14'], 'the days')
for r in T:
    a = int(r['anthropic_announced_by_then_millions']); ok(a == 20 * ((day(r['day']) >= datetime.date(2026, 2, 12)) + (day(r['day']) >= datetime.date(2026, 7, 21))), 'what Anthropic had announced by ' + r['day'])
    n = re.findall(r'\$(\d+) million', r['as_said']); w = W[r['quotation_id']]; ok(len(n) == 1 and w['source_id'] == r['source_id'] and re.search(r'\$' + n[0] + r' mill', w['words']), 'as said and as quoted, ' + r['day'])
    if r['millions']: ok(int(n[0]) == int(r['millions']) and int(r['millions']) - a == int(r['everybody_else_millions_our_subtraction']), 'the subtraction of ' + r['day'])
    else: ok('half' in r['as_said'] and 'half' in w['words'] and not r['everybody_else_millions_our_subtraction'], 'the half')
    e = r['everybody_else_millions_our_subtraction']; ok('| {} | [{}]({}) | {} | {} | ${} million | {} |'.format(r['day'], r['who_to_whom'], S[r['source_id']]['address'], r['as_said'], r['what_it_covers'], a, '$' + e + ' million' if e else '') in R, 'the row of ' + r['day'])
sec = R[R.index('## The totals that were found'):R.index('## In their words')]; ok(len(re.findall(r'(?m)^\| \d{4}-', sec)) == len(T), 'as many rows as totals')
aug, sep = (next(r for r in T if r['day'] == d) for d in ('2026-08-27', '2026-09-24'))
d, n = int(aug['millions']) - int(sep['millions']), (day(sep['day']) - day(aug['day'])).days
ok('went down by ${} million in {} days'.format(d, n) in R and 'larger than ${} million'.format(d) in L, 'the difference'); ok('from ${} million in August to ${} million in September'.format(aug['millions'], sep['millions']) in R.splitlines()[0], 'the title')
ok('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.' in R, 'the sentence on the forty million')
ok('additional' in W['Q06']['words'] and 'que incluye al super PAC' in W['Q08']['words'], 'the super PAC in the two totals')
jun, okt = (int(next(r for r in T if r['day'] == d)['millions']) for d in ('2026-06-30', '2026-10-09')); g = okt - jun
ok('from ${} million in June to ${} million, that is by ${} million. In July Anthropic alone announced $20 million.'.format(jun, okt, g) in R and '${} million less $20 million, minus ${} million.'.format(g, 20 - g) in R, 'since June')
# the quotations
for q in Q: ok(q['source_id'] in S and '"' + q['words'] + '"' in R, q['id'] + ' is not in README.md'); ok('](' + S[q['source_id']]['address'] + ')' in R, 'address of ' + q['source_id'])
rest = '\n'.join(l for l in R.splitlines() if not l.startswith('!['))
for q in sorted(Q, key=lambda q: -len(q['words'])): rest = rest.replace('"' + q['words'] + '"', '')
ok('hope to raise' in W['Q15']['words'] and '75' not in ' '.join(r['as_said'] for r in T), 'the goal of March is not a total')
lim = L.replace('"' + W['Q15']['words'] + '"', ''); ok(lim != L, 'the words of March in LIMITS.md')
ok('"' not in rest and '"' not in lim, 'a quotation that the table has not: ' + rest[max(0, rest.find('"') - 40):rest.find('"') + 60])
for x in re.findall(r'\]\((?!http)([^)#]+)\)', R + L): ok(x == 'CARD.png' or (P / x).exists(), 'link ' + x)
lst = P / 'SHA256SUMS'
if lst.exists():
    for l in lst.read_text().splitlines(): h, n = l.split('  '); ok(n == 'README.md' or hashlib.sha256((P / n).read_bytes()).hexdigest() == h, 'the hash of ' + n)
print(', '.join('{} {}'.format(r['day'], r['millions'] or 'half') for r in T)); print(len(Q), 'quotations'); print('count: PASS')
