"""python3 -IB build/count.py --check     takes the sums out of the tax return, adds up the payments and holds README.md and LIMITS.md against the tables.
python3 -IB build/count.py --reports   loads the reports from the FEC again and takes every payment from them."""
import csv, hashlib, re, sys, time, urllib.request
from collections import Counter
from datetime import date
from pathlib import Path
P = Path(__file__).resolve().parents[1]; c = lambda x: round(float(x) * 100); usd = lambda v: '${:,}'.format((v + 50) // 100); MON = ['', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']; day = lambda d: '{} {}, {}'.format(MON[int(d[5:7])], int(d[8:]), d[:4])
def rd(n):
    with open(P / n, encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
def ok(x, w):
    if not x: raise SystemExit('count: FAIL ' + w)
T, W, Y, Z, Q = (rd('tables/' + n + '.tsv') for n in ('the_return', 'eight_weeks', 'payments', 'reports', 'quotations')); S = rd('sources.tsv'); OWN = ('Jobs and Democracy PAC', 'Defending Our Values PAC', 'Public First')
if '--reports' in sys.argv:
    g = []
    for r in Z:
        b = urllib.request.urlopen(urllib.request.Request(r['address'], headers={'User-Agent': 'research-notes/1.0'}), timeout=60).read(); time.sleep(.6); ok(hashlib.sha256(b).hexdigest() == r['sha256'], 'report ' + r['report'] + ' is another file now')
        for l in b.decode('latin-1').split('\n'):
            f = [x.strip() for x in l.rstrip('\r').split('\x1c')] + [''] * 60
            if f[0].startswith('SA') and 'X' not in (f[40], f[41], f[42]) and f[6].upper().startswith('PUBLIC FIRST ACTION'): g.append((r['committee'], r['report'], f[0], f[19], c(f[20])))
    ok(Counter(g) == Counter((y['committee'], y['report'], y['line'], y['day'].replace('-', ''), c(y['dollars'])) for y in Y), 'the payments of the reports'); print(len(g), 'payments in', len(Z), 'reports, all the same'); print('reports: PASS'); raise SystemExit
R, L = ((P / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')); X = (P / 'data/form_990ez_2025_public_copy.xml').read_text(encoding='utf-8-sig')
ok(hashlib.sha256((P / 'data/form_990ez_2025_public_copy.xml').read_bytes()).hexdigest() == S[0]['sha256_of_the_saved_file'], 'the copy of the return')
F = {}
for t in T:
    v = re.search(r'<' + t['field_in_the_file'].replace(' ', r'>\s*<') + r'>\s*(\d+)\s*<', X); ok(v and v[1] == t['dollars'], 'the return, ' + t['field_in_the_file']); F[t['field_in_the_file']] = int(v[1]); ok('| {} | {} | {} |'.format(t['place_on_the_form'], t['what'], usd(int(v[1]) * 100)) in R, 'the row of ' + t['field_in_the_file'])
cash, debt, net = (F[k] for k in ('CashSavingsAndInvestmentsGrp EOYAmt', 'SumOfTotalLiabilitiesGrp EOYAmt', 'NetAssetsOrFundBalancesEOYAmt')); ok(cash - debt == net == F['TotalRevenueAmt'] - F['TotalExpensesAmt'] and F['GrantsAndSimilarAmountsPaidAmt'] + F['FeesAndOtherPymtToIndCntrctAmt'] == F['TotalExpensesAmt'], 'the sums of the return')
for a in ('<InitialReturnInd>X', '<MethodOfAccountingAccrualInd>X', '<TaxPeriodEndDt>2025-12-31', '<SignatureDt>2026-11-17', '<PersonTitleTxt>DIRECTOR', '<BusinessNameLine1Txt>DEFENDING OUR VALUES PAC', '<EIN>412857315'): ok(a in X, 'the return says ' + a)
ok(X.count('<ContributorInformationGrp>') == 1 and X.count('RESTRICTED') > 5, 'the list of donors')
ok(len(Y) == 25 and Y == sorted(Y, key=lambda y: (y['day'], y['committee'])), 'the payments in order'); s = 0
for y in Y: s += c(y['dollars']) if y['day'] > '2025-12-31' else 0; ok(s == c(y['sum_since_new_years_eve']) and (y['its_own_super_pac'] == 'yes') == (y['committee'] in OWN) and y['report'] in {z['report'] for z in Z if z['committee'] == y['committee']}, 'the sum on ' + y['day'])
feb = [y for y in Y if '2025-12-31' < y['day'] < '2026-02-25']; f = sum(c(y['dollars']) for y in feb); n = (date(2026, 2, 24) - date(2025, 12, 31)).days; late = [y for y in Y if y['day'] > '2026-02-24']; al = sum(c(y['dollars']) for y in Y)
ok(f == 550000000 and all(y['committee'] in OWN for y in feb) and feb[0]['day'] == '2026-02-17' and feb[-1]['day'] == '2026-02-24' and n // 7 == 7 and n == 55, 'the eight weeks'); ok('From February 17 to 24 that is {}, {} days after'.format(usd(f), n) in R, 'the sum of the eight weeks')
want = [(Y[0]['day'], 'to ' + Y[0]['committee'], c(Y[0]['dollars'])), ('2025-12-31', 'cash of Public First Action', cash * 100), ('2026-02-12', 'Anthropic announces a gift to Public First Action', 2000000000)] + [(y['day'], 'to ' + y['committee'], c(y['dollars'])) for y in feb]; ok([(w['day'], w['what'], c(w['dollars'])) for w in W] == want and Y[0]['day'] == '2025-12-24' and c(Y[0]['dollars']) == F['PaidInternalFundsAmt'] * 100, 'the table of the eight weeks')
for w in W: ok('| {} | {} | {} |'.format(day(w['day']), 'Anthropic announces its first gift' if w['day'] == '2026-02-12' else w['what'], '$20 million' if w['day'] == '2026-02-12' else usd(c(w['dollars']))) in R, 'the row of ' + w['day'])
ok('{} more payments to political committees followed until {}, {} together. With the first ones it is {}.'.format(len(late), day(late[-1]['day']), usd(sum(c(y['dollars']) for y in late)), usd(al)) in R, 'the later payments'); ok("# On December 31, 2025 Public First Action had {}. Eight weeks later it had put $5.5 million into super PACs".format(usd(cash * 100)) == R.splitlines()[0], 'the title')
pic = R.splitlines()[2]; ok(pic.startswith('![') and usd(cash * 100) in pic and usd(f) in pic and '$20 million' in pic, 'the picture line'); ok('The {} to Defending Our Values PAC'.format(usd(F['PaidInternalFundsAmt'] * 100)) in R, 'the gift of December'); ok('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.' in R and 'the {} reports'.format(len(Z)) in R, 'the fixed sentence and the reports')
ok('**{} is cash.** The group had {} of bills'.format(usd(cash * 100), usd(debt * 100)) in L and 'be in the {}.'.format(usd(F['TotalRevenueAmt'] * 100)) in L and '$84,053 of the later ones' in L and '**$30 million in the first weeks' in L and R.count('$30 million') == 1, 'the sums in LIMITS')
for q in re.findall(r'"([^"]+)"', R + L): ok(q in [x['words'] for x in Q] or q == 'Public First', 'a quotation that the table has not: ' + q[:60])
for s in S: ok('](' + s['address'] + ')' in R + L or s['source_id'] in ('S1', 'S2'), 'the address of ' + s['source_id'])
for x in re.findall(r'\]\((?!http)([^)#]+)\)', R + L): ok(x == 'CARD.png' or x.startswith('../') or (P / x).exists(), 'link ' + x)
print(usd(cash * 100), 'on December 31,', usd(f), 'by February 24,', len(Y), 'payments,', len(Z), 'reports'); print('count: PASS')
