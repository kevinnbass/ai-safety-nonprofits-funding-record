"""python3 -IB build/count.py --check     adds up both accounts again and holds README.md and LIMITS.md against them.
python3 -IB build/count.py --reports   loads the five reports from the FEC again and takes every line from them."""
import csv, re, sys, time, urllib.request, hashlib
from collections import Counter
from pathlib import Path
P = Path(__file__).resolve().parents[1]; c = lambda x: round(float(x) * 100); usd = lambda v: '${:,}'.format((abs(v) + 50) // 100)
def rd(n):
    with open(P / n, encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
def ok(x, w):
    if not x: raise SystemExit('count: FAIL ' + w)
A, J, Z, S, Q = rd('tables/balance_public_first.tsv'), rd('tables/balance_jobs_and_democracy_pac.tsv'), rd('tables/reports.tsv'), {s['step']: c(s['dollars']) for s in rd('tables/the_least.tsv')}, {q['id']: q['words'] for q in rd('tables/quotations.tsv')}
JD = 'Jobs and Democracy PAC'
if '--reports' in sys.argv:
    got = []
    for r in Z:
        b = urllib.request.urlopen(urllib.request.Request(r['address'], headers={'User-Agent': 'research-notes/1.0'}), timeout=60).read(); time.sleep(.6)
        ok(hashlib.sha256(b).hexdigest() == r['sha256'], 'report ' + r['report'] + ' is another file now')
        for l in b.decode('latin-1').split('\n'):   # not splitlines, the fields are parted by a sign that it takes for a line end
            f = l.rstrip('\r').split('\x1c') + [''] * 60
            if not (f[0][:2] in ('SA', 'SB') or f[0] == 'SE') or f[41 if f[0][:2] == 'SB' else 42] == 'X': continue   # memo lines, they are contained in others
            d = (f[21] or f[19]) if f[0] == 'SE' else f[19]; got.append((r['report'], f[2], f[0], d[:4] + '-' + d[4:6] + '-' + d[6:], c(f[20]) if f[0][:2] == 'SA' else -c(f[20])))
    ok(Counter(got) == Counter((x['report'], x['line'], x['schedule'], x['day'], c(x['dollars'])) for x in A + J), 'the lines of the reports')
    print(len(got), 'lines in', len(Z), 'reports, all the same'); print('reports: PASS'); raise SystemExit
R, L = ((P / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md'))
for n, T in (('Public First', A), (JD, J)):
    b = 0; ok([x['day'] for x in T] == sorted(x['day'] for x in T), 'the days of ' + n)
    for x in T: b += c(x['dollars']); ok(b == c(x['balance_after']), 'the balance of {} after {}'.format(n, x['line']))
    for r in Z:
        if r['committee'] == n:
            w = [c(x['balance_after']) for x in T if x['day'] <= r['through']][-1]; d = c(r['closing_balance']) - w
            ok(c(r['opening_balance']) + c(r['money_in']) - c(r['money_out']) == c(r['closing_balance']) and w == c(r['closing_balance_of_our_ledger']) and d == c(r['difference']) and abs(d) < 100000, 'the cash on hand of report ' + r['report'])
            ok(c(r['money_in']) - sum(c(x['dollars']) for x in T if x['report'] == r['report'] and x['schedule'][:2] == 'SA' and c(x['dollars']) > 0) == c(r['small_gifts_not_listed']) >= 0, 'the small gifts of report ' + r['report'])
            ok('| {} | {} | ${:,.2f} | ${:,.2f} | ${:,.2f} |'.format(n, r['through'], c(r['closing_balance']) / 100, w / 100, d / 100) in R, 'the row of report ' + r['report'])
at = lambda T, d: [c(x['balance_after']) for x in T if x['day'] <= d][-1]; su = lambda T, a, b, f: sum(c(x['dollars']) for x in T if a <= x['day'] <= b and f(x))
am = [x for x in A if x['who'] == 'Dario Amodei']; ok(len(am) == 1 and am[0]['day'] == '2026-05-04' and c(am[0]['dollars']) == 10**8 and 'Anthropic' in am[0]['employer'], 'the gift')
W = {'A': at(A, '2026-05-03'), 'B': 10**8, 'C': -su(A, '2026-05-22', '2026-06-03', lambda x: x['who'] == JD), 'D': -su(A, '2026-05-04', '2026-06-03', lambda x: c(x['dollars']) < 0 and x['who'] != JD), 'E': at(A, '2026-06-03'), 'F': at(J, '2026-05-21'), 'G': -su(J, '2026-05-22', '2026-06-05', lambda x: x['schedule'] == 'SE')}
W['H'] = W['G'] - W['F'] - W['A']; W['I'] = sum(c(r['small_gifts_not_listed']) for r in Z); W['J'] = W['H'] - W['I']
an = lambda x: 'Anthropic' in x['employer']; W['K'] = su(A, '2026-06-08', '2026-06-11', an); W['L'] = su(A, '2026-06-08', '2026-06-11', lambda x: c(x['dollars']) > 0 and not an(x)); W['M'] = at(A, '2026-06-07'); W['N'] = -su(A, '2026-06-12', '2026-06-12', lambda x: x['who'] == JD); W['O'] = W['N'] - W['M'] - W['L']
W['P'] = S['P']; ok(W['J'] <= S['P'] <= W['H'] and 'comes to {}. It'.format(usd(S['P'])) in R, 'the second count'); ok(W == S, 'the steps of the sum'); ok(W['A'] + W['B'] - W['C'] - W['D'] == W['E'], 'Public First from May 4 to June 3')
ok(all(x['who'] == 'Public First' for x in J if '2026-05-20' <= x['day'] <= '2026-06-08' and c(x['dollars']) > 0) and not [x for x in A if '2026-05-05' <= x['day'] <= '2026-06-07' and c(x['dollars']) > 0], 'no other money in those days')
ok(all(x['what'].startswith('ad for') and 'Bores' in x['what'] for x in J if '2026-05-22' <= x['day'] <= '2026-06-30' and x['schedule'] == 'SE'), 'all ads for Bores'); ok(W['J'] > 53700000 and W['J'] * 2 > W['B'], 'the claim')
D = lambda a: -su(J, a, a, lambda x: x['schedule'] == 'SE')
for t in ('| May 3 | Public First, before the gift | | {} |'.format(usd(W['A'])), '| May 4 | Dario Amodei gives to Public First | $1,000,000 | {} |'.format(usd(at(A, '2026-05-04'))), '| May 12 to 21 | Public First pays its own bills | {} | {} |'.format(usd(W['D']), usd(at(A, '2026-05-21'))), '| May 21 | Jobs and Democracy PAC, before the money came | | {} |'.format(usd(W['F'])), '| May 22 | Public First sends to Jobs and Democracy PAC | {} | |'.format(usd(su(A, '2026-05-22', '2026-05-22', lambda x: 1))), '| May 26 | the same | {} | |'.format(usd(su(A, '2026-05-26', '2026-05-26', lambda x: 1))), '| May 29 | Jobs and Democracy PAC pays for ads for Alex Bores | {} | |'.format(usd(D('2026-05-29'))), '| June 3 | Public First sends to Jobs and Democracy PAC | {} | {} left at Public First |'.format(usd(su(A, '2026-06-03', '2026-06-03', lambda x: 1)), usd(W['E'])), '| June 5 | Jobs and Democracy PAC pays for ads for Alex Bores | {} | |'.format(usd(D('2026-06-05'))),
          '| Ads for Alex Bores, May 29 and June 5 | {} |'.format(usd(W['G'])), '| less all that Jobs and Democracy PAC had before | {} |'.format(usd(W['F'])), '| less all that Public First had before | {} |'.format(usd(W['A'])), '| **{}** |'.format(usd(W['H'])), 'one by one | {} |'.format(usd(W['I'])), '| **The least** | **{}** |'.format(usd(W['J'])), 'On June 7 it had {}.'.format(usd(W['M'])), 'gave it {}:'.format(usd(W['K'])), 'Google DeepMind gave {}.'.format(usd(W['L'])), 'Public First sent {} to'.format(usd(W['N'])), 'At least {} of that'.format(usd(W['O'])), 'Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.', 'At least $537,000 of it'): ok(t in R, 'the page says otherwise: ' + t)
pic = next(l for l in R.splitlines() if l.startswith('![')); ok(all(t in pic for t in (usd(W['A']), '$1,000,000', '$1.3 million', 'the {} that PAC paid'.format(usd(W['G'])), 'at most {} of it from everybody else'.format(usd(W['F'] + W['A'] + W['I'])), 'at least {} from Amodei'.format(usd(W['J'])))) and W['C'] == 130000000 and R.splitlines()[2] == pic, 'the picture line')
for who in ('Peter Lofgren', 'Shauna Kravec', 'Jan Leike', 'Nicholas Joseph'): ok('{} {}'.format(who, usd(su(A, '2026-06-08', '2026-06-11', lambda x: x['who'] == who and an(x)))) in R, who)
ok(all(any(x['line'] == n and abs(c(x['dollars'])) == 15346896 for x in J) and n in L for n in ('SB21B.4329', 'SE.4335', 'SB21B.4548')) and '$153,468.96' in L, 'the payment that stands twice')
for q in re.findall(r'"([^"]+)"', R + L): ok(q in Q.values(), 'a quotation that the table has not: ' + q[:60])
for s in rd('sources.tsv'): ok(s['address'] in R or s['source_id'] == 'S4', 'the address of ' + s['source_id'])
for x in re.findall(r'\]\((?!http)([^)#]+)\)', R + L): ok(x == 'CARD.png' or (P / x).exists(), 'link ' + x)
print('at least', usd(W['J']), 'of $1,000,000,', len(A) + len(J), 'lines in', len(Z), 'reports'); print('count: PASS')
