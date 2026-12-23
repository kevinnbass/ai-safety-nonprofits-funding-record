"""python3 -IB build/count.py --check     holds README.md and LIMITS.md against the tables and adds up the money.
python3 -IB build/count.py --reports   loads the reports from the FEC again and takes every line from them."""
import csv, hashlib, re, sys, time, urllib.request
from collections import Counter
from pathlib import Path
P = Path(__file__).resolve().parents[1]
def rd(n):
    with open(P / n, encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
R, L = ((P / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')); c = lambda x: round(float(x) * 100); usd = lambda v: '${:,}'.format((v + 50) // 100)
A, M, N, Z, S = rd('tables/both_answers.tsv'), rd('tables/money_of_the_super_pacs.tsv'), rd('tables/lines_of_the_reports.tsv'), rd('tables/reports.tsv'), rd('sources.tsv')
Q = {q['id']: q for q in rd('tables/quotations.tsv')}
if '--reports' in sys.argv:
    got = []
    for r in Z:
        t = urllib.request.urlopen(urllib.request.Request(r['address'], headers={'User-Agent': 'research-notes/1.0'}), timeout=60).read().decode('latin-1'); time.sleep(.6)
        for l in t.split('\n'):   # not splitlines, the fields are parted by a sign that it takes for a line end
            f = l.rstrip('\r').split('\x1c')
            if f[0].startswith('SA') and len(f) > 20: got.append((r['committee'], r['report'], f[0], f[6] or f[8] + ' ' + f[7], f[5], '{:.2f}'.format(c(f[20]) / 100)))
    want = [(n['committee'], n['report'], n['schedule'], n['from'], n['kind_of_giver'], n['dollars']) for n in N]; ok(Counter(got) == Counter(want), 'the lines of the reports')
    print(len(got), 'lines in', len(Z), 'reports, all the same'); print('reports: PASS'); raise SystemExit
# the two answers
W = {a['id']: a for a in A}; ok([a['id'] for a in A] == ['M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'D1', 'D2', 'D3'], 'the passages')
nw = lambda s: re.sub(r'[^a-z0-9]+', ' ', s.lower().replace("'", '')).split()
for a in A:
    ok('**{}, {}**\n\n> {}\n'.format(a['minute'], a['speaker'], a['words']) in R, 'the passage ' + a['id']); ok(len(nw(a['words'])) == int(a['words_counted']) and .8 * int(a['words_counted']) <= int(a['of_them_in_both']) <= int(a['words_counted']), 'the two transcriptions of ' + a['id'])
k = re.search(r'\| \*\*On who gave\*\* \| "([^"]+)" \| "([^"]+)" \|', R); ok(k and k.group(1) in W['M6']['words'] and k.group(2) in W['D3']['words'] and [k.group(1), k.group(2)] == [Q['Q1']['words'], Q['Q2']['words']] and '| **Minute** | {} | {} |'.format(Q['Q1']['minute'], Q['Q2']['minute']) in R and list(Q) == ['Q1', 'Q2', 'Q3'], 'the two sentences on top')
sh = ' '.join(nw(W['M6']['words_in_the_shows_own_transcript'])), ' '.join(nw(W['D3']['words_in_the_shows_own_transcript'])); ok(all(' '.join(nw(k.group(i + 1))) in sh[i] for i in (0, 1)), 'the two sentences in the transcript of the show')
ok('anthropic' in W['M5']['words'].lower() and 'anthropic' in W['M6']['words'].lower() and not any('anthropic' in W[i]['words'].lower() for i in ('D1', 'D2', 'D3')), 'who says the name')
# the money
kinds = [m['from'] for m in M]; cols = {'Jobs and Democracy PAC': 'jobs_and_democracy_pac', 'Defending Our Values PAC': 'defending_our_values_pac', 'Public First': 'public_first'}
ok({n['counted_as'] for n in N} <= set(kinds) and {n['committee'] for n in N} <= set(cols) and {n['report'] for n in N} <= {z['report'] for z in Z}, 'the lines')
for m in M:
    s = {q: sum(c(n['dollars']) for n in N if n['counted_as'] == m['from'] and n['committee'] == q) for q in cols}
    if m['from'].startswith('small gifts'): s = {q: c(m[cols[q]]) for q in cols}
    ok(all(c(m[cols[q]]) == s[q] for q in cols) and c(m['together']) == sum(s.values()), 'the sum of ' + m['from'])
    if m['counted'] == 'yes': ok('| {} | {} | **{}** |'.format(m['from'], ' | '.join(usd(s[q]) for q in cols), usd(sum(s.values()))) in R, 'the row of ' + m['from'])
y = [m for m in M if m['counted'] == 'yes']; al = sum(c(m['together']) for m in y); pf = c(y[0]['together'])
ok('| **Together** | {} | **{}** |'.format(' | '.join(usd(sum(c(m[cols[q]]) for m in y)) for q in cols), usd(al)) in R and 'The nonprofit gave {:.0f} percent.'.format(pf / al * 100) in R, 'the sum of all')
ok('Left out are {} that the three gave each other and a refund of {} from a vendor.'.format(*(usd(c(m['together'])) for m in M if m['counted'] == 'no')) in R and len(M) == 6, 'what is left out')
ok(len({n['from'].upper() for n in N if n['counted_as'].startswith('people')}) == 16 and 'Sixteen people are named, six of them work at Anthropic' in R and not any('ANTHROPIC' in n['from'].upper() for n in N), 'the sixteen')
ok('their {} reports'.format(len(Z)) in R and 'loads the {} reports'.format(len(Z)) in R and max(z['through'] for z in Z) == '2026-11-23' and 'through November 23, 2026' in R, 'the reports')
ok('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.' in R, 'the sentence on the forty million')
a = next(l for l in R.splitlines() if l.startswith('![')); ok(all(x in a for x in ('that super PAC network, of which Anthropic is a contributor', 'some people from industry')) and 'that super PAC network, of which Anthropic is a contributor' in Q['Q1']['words'] and 'some people from industry' in Q['Q2']['words'] and '${:.1f} million from Public First Action'.format(pf / 1e8) in a and '${:.1f} million from 16 people'.format(c(y[1]['together']) / 1e8) in a, 'the picture line')
# quotations and links
T = R + L; words = ' '.join(a['words'] for a in A)
for q in re.findall(r'"([^"]+)"', T): ok(q in words or q == Q['Q3']['words'], 'a quotation that the table has not: ' + q[:60])
for s in S: ok(s['source_id'] in ('S2', 'S4') or '](' + s['address'] + ')' in R, 'the address of ' + s['source_id'])
for x in re.findall(r'\]\((?!http)([^)#]+)\)', T): ok(x == 'CARD.png' or x.startswith('../') or (P / x).exists(), 'link ' + x)
print(usd(pf), 'from the nonprofit and', usd(c(y[1]['together'])), 'from people,', len(N), 'lines,', len(A), 'passages'); print('count: PASS')
