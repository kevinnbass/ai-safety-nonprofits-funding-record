"""python3 -IB build/count.py --check   adds up the tables, holds README.md, LIMITS.md and summary.tsv against them, and finds every quotation of the page in tables/quotations.tsv."""
import csv, hashlib, re
from pathlib import Path
P = Path(__file__).resolve().parents[1]
def rd(n):
    with open(P / n, encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
R, L = ((P / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md'))
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
cents = lambda x: round(float(x) * 100)
usd = lambda c: '${:,}'.format((c + 50) // 100)
pay, ppl, rep, said, Q = rd('tables/from_public_first_action.tsv'), rd('tables/people_in_the_super_pacs.tsv'), rd('tables/reports.tsv'), rd('tables/what_the_group_has_said.tsv'), rd('tables/quotations.tsv')
S, Z = {r['source_id']: r for r in rd('sources.tsv')}, [(r['what'], r['value']) for r in rd('tables/summary.tsv')]
OWN = {'C00928374', 'C00928390', 'C00930503'}; F = {r['report']: r for r in rep}
# the payments
al, own = sum(cents(r['dollars']) for r in pay), sum(cents(r['dollars']) for r in pay if r['committee_id'] in OWN)
com = {}
for r in pay: com.setdefault(r['committee'], []).append(r)
ok(len(com) == 7 and len({r['committee_id'] for r in pay}) == 7, 'seven committees')
for k, v in com.items(): ok('| {} | {} | {} |'.format(k, min(x['day'] for x in v), usd(sum(cents(x['dollars']) for x in v))) in R, 'the row of ' + k)
ok(R.count(usd(al)) == 2 and usd(own) in R, 'the sums of the payments')
# the people
an = [r for r in ppl if 'anthropic' in r['employer_as_printed'].lower()]; tot, ant = sum(cents(r['dollars']) for r in ppl), sum(cents(r['dollars']) for r in an)
names, ann = {r['name'].upper() for r in ppl}, {r['name'].upper() for r in an}
ok({r['committee_id'] for r in ppl} <= OWN, 'only the three super PACs')
ok('there are {}, with {}. {} of that, {:.0f} percent, is from {} people'.format(len(names), usd(tot), usd(ant), 100 * ant / tot, len(ann)) in R, 'the sentence on the people'); ok('The {} people in the super PACs may be among the 1,000, so $43 million may include their {}.'.format(len(names), usd(tot)) in L, 'the same in LIMITS.md')
per = {}
for r in ppl: k = r['name'].title(); per.setdefault(k, [0, []]); per[k][0] += cents(r['dollars']); r['employer_as_printed'] in per[k][1] or per[k][1].append(r['employer_as_printed'])
for k, v in per.items(): ok('| {} | {} | {} |'.format(k, ' and '.join(v[1]), usd(v[0])) in R, 'the row of ' + k)
sec = R[R.index('## The people who have names'):R.index('## The other side')]; ok(len(re.findall(r'(?m)^\| (?!Name|---)', sec)) == len(per), 'as many rows as people')
# the second road: the sums that each committee prints itself
one, small = 0, 0
for r in rep:
    ok(r['address'].endswith('/' + r['report'] + '.fec'), 'address of ' + r['report'])
    if r['committee_id'] not in OWN: continue
    ind = sum(cents(x['dollars']) for x in ppl if x['report'] == r['report']); p11 = sum(cents(x['dollars']) for x in pay if x['report'] == r['report'] and x['line'] == 'SA11AI'); p17 = sum(cents(x['dollars']) for x in pay if x['report'] == r['report'] and x['line'] == 'SA17')
    ok(ind + p11 == cents(r['line_11a_i_named_people_and_firms']), 'line 11(a)(i) of ' + r['report'])
    d = cents(r['line_17_other_receipts']) - p17; ok(d == (900000 if r['report'] == '2020738' else 0), 'line 17 of ' + r['report']); one += ind; small += cents(r['line_11a_ii_small_gifts'])
ok(one == tot and usd(small) + ' together' in L, 'the sums of the committees'); ok(all(x['report'] in F for x in ppl + pay), 'a report that is not listed')
kind = sum(cents(r['dollars']) for r in pay if 'in-kind' in r['what'].lower()); ok(usd(kind) + ' of it is staff time and a consultant' in L, 'the work given in kind')
# what the group has said
for r in said: ok('| {} | [{}]({}) | {} | {} |'.format(r['day'], r['who_to_whom'], S[r['source_id']]['address'], r['raised'], r['on_the_donors']) in R, 'the row of ' + r['day'])
ok(len(said) == 7 and [r['day'] for r in said] == sorted(r['day'] for r in said) and 83 - 40 == 43, 'the days')
ok('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.' in R, 'the sentence on the forty million')
want = ['{:.2f}'.format(al / 100), '{:.2f}'.format(own / 100), str(len(pay)), str(len(names)), '{:.2f}'.format(tot / 100), str(len(ann)), '{:.2f}'.format(ant / 100), '{:.1f}'.format(100 * ant / tot), '83000000', '40000000', '43000000']
ok([v for _, v in Z] == want, 'summary.tsv')
c = R[R.index('The totals do not fit.'):R.index('## $30 million for political committees')]
val = lambda d: re.findall(r'\$(\d+) million', next(r['raised'] for r in said if r['day'] == d))
ok('It was ${} million in August and ${} million in September and October.'.format(val('2026-08-20')[0], val('2026-09-24')[0]) in c and val('2026-09-24')[0] == val('2026-10-09')[0] and 'risen by ${} million since June'.format(int(val('2026-10-09')[0]) - int(val('2026-10-09')[1])) in c and val('2026-10-09')[1] == val('2026-06-30')[0], 'the sentence on the totals'); ok('Corrected on Dec. 22, 2026: ' in c and 'went down once' in c and 'went down once, between August 27 and September 24' in L, 'the correction')
# the quotations
for q in Q: ok(q['source_id'] in S and q['words'] in R, q['id'] + ' is not in README.md'); ok('](' + S[q['source_id']]['address'] + ')' in R, 'address of ' + q['source_id'])
rest = '\n'.join(l for l in R.splitlines() if not l.startswith('!['))
for q in sorted(Q, key=lambda q: -len(q['words'])): rest = rest.replace('"' + q['words'] + '"', '')
ok('"' not in rest and '"' not in L, 'a quotation that the table has not: ' + rest[max(0, rest.find('"') - 40):rest.find('"') + 60])
for x in re.findall(r'\]\((?!http)([^)#]+)\)', R + L): ok(x == 'CARD.png' or (P / x).exists(), 'link ' + x)
lst = P / 'SHA256SUMS'
if lst.exists():
    for l in lst.read_text().splitlines(): h, n = l.split('  '); ok(n == 'README.md' or hashlib.sha256((P / n).read_bytes()).hexdigest() == h, 'the hash of ' + n)
print(len(pay), 'payments', usd(al) + ',', len(names), 'people', usd(tot) + ',', '{:.1f} percent Anthropic'.format(100 * ant / tot)); print('count: PASS')
