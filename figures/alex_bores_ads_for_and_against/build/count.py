"""python3 -IB build/count.py --check   adds up every ad again and holds README.md and LIMITS.md against the tables."""
import csv, re
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
P = Path(__file__).resolve().parents[1]; M = ['', 'Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']; dd = lambda d: '{} {}, {}'.format(M[int(d[5:7])], int(d[8:]), d[:4]); u = lambda x: '{:,.0f}'.format(D(x)); ml = lambda x: '${:.1f} million'.format(D(x) / 1000000)
def rd(n):
    with open(P / n, encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
def ok(x, w):
    if not x: raise SystemExit('count: FAIL ' + w)
A, Y, C, G, O, R_, Q = (rd('tables/' + n + '.tsv') for n in ('every_ad', 'day_by_day', 'counted_twice', 'gifts_to_three_groups', 'the_other_candidates', 'reports', 'quotations')); S = rd('sources.tsv')
R, L = ((P / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')); W = {s['source_id']: s['address'] for s in S}; T = Counter()
for a in A: ok(a['for_or_against'] in ('for', 'against') and re.fullmatch(r'\d{4}-\d\d-\d\d', a['day']) and any(a['report'] == r['report'] and a['group'] == r['group'] for r in R_), 'an ad of ' + a['day']); T[a['for_or_against'], a['group']] += D(a['dollars'])
F, N = (sum(v for k, v in T.items() if k[0] == s) for s in ('for', 'against')); f = n = D(0); Z = []
for d in sorted({a['day'] for a in A}): f += sum(D(a['dollars']) for a in A if a['day'] == d and a['for_or_against'] == 'for'); n += sum(D(a['dollars']) for a in A if a['day'] == d and a['for_or_against'] == 'against'); Z.append((d, f, n))
ok([(y['day'], D(y['for_bores_so_far']), D(y['against_bores_so_far'])) for y in Y] == Z, 'day by day'); at = lambda d: [z for z in Z if z[0] <= d][-1]; cross = [Z[i][0] for i in range(1, len(Z)) if (Z[i][1] > Z[i][2]) != (Z[i - 1][1] > Z[i - 1][2])]; ok(cross == ['2026-05-02'], 'the one day on which the lines cross'); J = at('2026-06-16'); B = at('2026-02-27')
ok(R.startswith("# On the day Alex Bores wrote that Silicon Valley was spending $10 million against his campaign, super PACs had spent {} for it and {} against it\n".format(ml(J[1]), ml(J[2]))), 'the title'); ok('against Alex Bores, up to {}, and for Bores, up to {}. The second line crosses the first on May 2.'.format(ml(N), ml(F)) in R, 'the picture line')
for k, v in T.items(): ok('| {} | {} Bores | {} |'.format(k[1], k[0], u(v)) in R, 'the row of ' + k[1])
ok('| **All for Bores** | | **{}** |'.format(u(F)) in R and '| **All against Bores** | | **{}** |'.format(u(N)) in R and 'That is {:.1f} dollars for Bores for each dollar against.'.format(F / N) in R, 'the two sums')
for d in ('2026-02-27', '2026-05-02', '2026-06-16', '2026-06-23'): ok('| {} | {} | {} |'.format(dd(d), u(at(d)[1]), u(at(d)[2])) in R, 'the row of ' + d)
c = [(D(x['for_bores']), D(x['against_bores'])) for x in C]; ok(c[0] == J[1:] and c[3] == (F, N) and c[0][1] == c[1][1] and abs(c[0][0] - c[1][0]) == 9000 and c[2][0] > c[2][1] and 'the sums were {} for Bores and {} against'.format(ml(c[2][0]), ml(c[2][1])) in R and 'The full reports have {} for Bores, the notices {},'.format(ml(F), ml(c[4][0])) in L and 'the two rules are $9,000 apart' in L, 'the two rules')
own = lambda g, w: sum(D(x['dollars']) for x in G if x['group'] == g and w in x['giver'].lower()); LN = sum(D(x['dollars']) for x in G if x['group'] == 'You Can Push Back'); ok(own('You Can Push Back', 'larsen') > LN - 2000 and 'Ripple, ${}, all but ${} of what it was given |'.format(u(own('You Can Push Back', 'larsen')), u(LN - own('You Can Push Back', 'larsen'))) in R, 'Larsen'); zi = own('Dream NYC', 'ziegler'); per = Counter()
for x in G:
    if x['group'] == 'Dream NYC' and x['employer']: per[x['giver'].split()[0] if 'Ziegler' not in x['giver'] else 'Z'] += D(x['dollars'])
ok(per.most_common(1)[0] == ('Z', zi) and 'a researcher at Anthropic, ${}'.format(u(zi)) in R and '$1,150,000 from a group named Elevate America' in R and own('Dream NYC', 'elevate america') == 1150000, 'who gave to Dream NYC')
aft = sum(D(x['dollars']) for x in G if 'aft' in x['giver'].lower().split()); ok('gave ${} to two of the groups, about one dollar in a hundred'.format(u(aft)) in R and D('0.9') < 100 * aft / F < D('1.1'), 'the teachers'); la = next(D(x['dollars']) for x in O if x['candidate'] == 'Micah Lasher' and x['for_or_against'] == 'for'); nu = next(D(x['dollars']) for x in O if x['group'] == 'Nuestro PAC'); ok('spent {} for Micah Lasher, who won. Added to the money against Bores that is {}, still less than the {} for Bores'.format(ml(la), ml(la + N), ml(F)) in R and la + N < F and 'spent {} against Micah Lasher'.format(ml(nu)) in L, 'the other candidates')
ok('by that day {} had been spent against Bores and ${} for.'.format(ml(B[2]), u(B[1])) in R and 'Its first ad is of {}, the first ad for Bores of {}.'.format(dd(min(a['day'] for a in A if a['for_or_against'] == 'against')), dd(min(a['day'] for a in A if a['for_or_against'] == 'for'))) in R, 'who began'); ok('[every ad, {} lines]'.format(len(A)) in R and '[the {} reports, with addresses]'.format(len(R_)) in R, 'how many lines')
ok('Bores did not run these groups, and nothing here says that Bores hid them.' in R and '## What speaks for Bores' in R and 'What Bores knew on June 16 is not known.' in L and "Nothing here says that Anthropic's money paid for these ads." in L and 'Nothing here says that money decided the race' in L and 'In the end the other side spent {}, less than it had promised.'.format(ml(N)) in L, 'the fairness'); ok("Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its gifts can't be used for elections." in R, 'the fixed sentence')
K = {x['words'].replace('"', "'").rstrip('.').lower() for x in Q}; X = R + L
for t in re.findall(r'"([^"]+)"', X): ok(t.rstrip('.').lower() in K or t.rstrip('.') in ('20 times more', 'Does not mention', 'Um', 'uh', 'you know'), 'a quotation that the table has not: ' + t[:60])
for x in Q: ok(x['words'].replace('"', "'").rstrip('.').lower() in X.lower() and x['source_id'] in W, 'a quotation that is not used: ' + x['id'])
for s in S: ok(('](' + s['address'] + ')' in X or s['source_id'] == 'S7') and re.fullmatch('[0-9a-f]{64}', s['sha256_of_the_saved_file']), 'the address of ' + s['source_id'])
for x in re.findall(r'\]\((?!http)([^)#]+)\)', X): ok(x == 'CARD.png' or x.startswith('../') or (P / x).exists(), 'link ' + x)
print('{} ads, {} for, {} against, {} and {} on June 16, crossed on {}'.format(len(A), u(F), u(N), u(J[1]), u(J[2]), cross[0])); print('count: PASS')
