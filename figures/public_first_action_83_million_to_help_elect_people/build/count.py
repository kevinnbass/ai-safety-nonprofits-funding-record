"""python3 -IB build/count.py --check   holds README.md and LIMITS.md against the tables, adds up the federal reports, and finds every quotation of the page in tables/quotations.tsv."""
import csv, hashlib, re
from pathlib import Path
P = Path(__file__).resolve().parents[1]
def rd(n):
    with open(P / n, encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
R, L = ((P / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md'))
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
T, Q, F, X = rd('tables/three_statements.tsv'), rd('tables/quotations.tsv'), rd('tables/federal_reports.tsv'), rd('tables/second_transcription.tsv')
S, W = {r['source_id']: r for r in rd('sources.tsv')}, {r['id']: r for r in Q}
# the three statements
ok([r['day'] for r in T] == ['2026-07-21', '2026-10-09', '2026-12-07'] and [int(r['dollars']) for r in T] == [40000000, 83000000, 83000000], 'the three statements')
for r in T: ok('| {} | {} | {} | ${:,} |'.format(r['day'], r['who'], r['what'], int(r['dollars'])) in R, 'the row of ' + r['day'])
ok('spent $83 million to help elect people' in W['Q02']['words'] and 'risen to $83 million' in W['Q06']['words'] and 'cannot be used to influence the election' in W['Q09']['words'], 'the three quotations')
ok('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.' in R, 'the sentence on the forty million')
# the federal reports
c = lambda x: round(float(x) * 100); usd = lambda v: ('-' if v < 0 else '') + '${:,}'.format((abs(v) + 50) // 100)
for r in F: ok('| {} | {} | {} |'.format(r['who'], r['what'], usd(c(r['dollars']))) in R, 'the row of ' + r['who'] + ', ' + r['what'])
al, up = sum(c(r['dollars']) for r in F), sum(c(r['dollars']) for r in F if c(r['dollars']) > 0)
ok('| **Together** | | **{}** |'.format(usd(al)) in R and 'That is {:.0f} percent of $83 million. With nothing taken off it is {}, {:.0f} percent.'.format(al / 83e6, usd(up), up / 83e6) in R and up * 2 < 8300000000 and 'show {:.0f} percent of it'.format(al / 83e6) in L, 'the sum of the federal reports')
# the minutes and the second transcription
for q in Q: ok(bool(q['minute_in_the_show']) == (q['source_id'] in ('S1', 'S11')), 'the minute of ' + q['id']); ok(q['source_id'] not in ('S1', 'S11') or '**{}, {}:** "{}"'.format(q['minute_in_the_show'], {'Todd': 'Chuck Todd', 'Carson': 'Brad Carson'}[q['speaker']], q['words']) in R, 'the line of ' + q['id'])
fl = lambda s: re.sub(r'[^a-z0-9]+', ' ', s.lower()).split()
for r in X: n = len(fl(W[r['quotation_id']]['words'])); ok(int(r['words']) == n and n * .9 <= int(r['of_them_found_in_order']) <= n, 'the second transcription of ' + r['quotation_id'])
ok([r['quotation_id'] for r in X] == ['Q02', 'Q03', 'Q11', 'Q04', 'Q05', 'Q12', 'Q13', 'Q14', 'Q15', 'Q16'] and 'spent 83 million to help elect people' in X[0]['what_it_wrote'], 'the second transcription')
A = next(l for l in R.splitlines() if l.startswith('![')); ok(all(x in A for x in ('with cannot be used to influence the election of any candidate marked', '$43 million from everybody else and $40 million from Anthropic', 'We spent $83 million to help elect people')), 'the picture line')
ok('the name Anthropic is said 4 times, at 2:28, 25:33, 25:54 and 29:' in R, 'the minutes of the name')
# the quotations
for q in Q: ok(q['source_id'] in S and '"' + q['words'] + '"' in R, q['id'] + ' is not in README.md'); ok('](' + S[q['source_id']]['address'] + ')' in R, 'address of ' + q['source_id'])
rest = '\n'.join(l for l in R.splitlines() if not l.startswith('!['))
for q in sorted(Q, key=lambda q: -len(q['words'])): rest = rest.replace('"' + q['words'] + '"', '')
ok('"' not in rest and '"' not in L, 'a quotation that the table has not: ' + rest[max(0, rest.find('"') - 40):rest.find('"') + 60])
for x in re.findall(r'\]\((?!http)([^)#]+)\)', R + L): ok(x == 'CARD.png' or (P / x).exists(), 'link ' + x)
lst = P / 'SHA256SUMS'
if lst.exists():
    for l in lst.read_text().splitlines(): h, n = l.split('  '); ok(n == 'README.md' or hashlib.sha256((P / n).read_bytes()).hexdigest() == h, 'the hash of ' + n)
print(usd(al), 'in the federal reports, {:.0f} percent of $83 million,'.format(al / 83e6), len(Q), 'quotations'); print('count: PASS')
