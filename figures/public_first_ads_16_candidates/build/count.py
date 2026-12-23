"""python3 -IB build/count.py --check     adds up every ad again and holds README.md and LIMITS.md against the tables.
python3 -IB build/count.py --reports   loads the reports from the FEC again and takes every ad from them."""
import csv, hashlib, re, sys, time, urllib.request
from collections import Counter
from pathlib import Path
P = Path(__file__).resolve().parents[1]; c = lambda x: round(float(x) * 100); usd = lambda v: '${:,}'.format((v + 50) // 100); mil = lambda v: '${:.1f} million'.format(v / 1e8)
def rd(n):
    with open(P / n, encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
def ok(x, w):
    if not x: raise SystemExit('count: FAIL ' + w)
C, A, E, G, F, Z, Q = (rd('tables/' + n + '.tsv') for n in ('candidates', 'every_ad', 'elections', 'who_funds_the_two', 'refunds', 'reports', 'quotations')); S = rd('sources.tsv')
if '--reports' in sys.argv:
    got = []
    for r in Z:
        b = urllib.request.urlopen(urllib.request.Request(r['address'], headers={'User-Agent': 'research-notes/1.0'}), timeout=60).read(); time.sleep(.6); ok(hashlib.sha256(b).hexdigest() == r['sha256'], 'report ' + r['report'] + ' is another file now')
        for l in b.decode('latin-1').split('\n'):
            f = l.rstrip('\r').split('\x1c') + [''] * 60
            if f[0] == 'SE' and f[42] != 'X' and f[28] != 'JACKSON': got.append((r['report'], f[2], f[27], 'for' if f[26] == 'S' else 'against', c(f[20])))
    ok(Counter(got) == Counter((a['report'], a['line'], a['cand_id'], a['for_or_against'], c(a['dollars'])) for a in A), 'the ads of the reports')
    print(len(got), 'ads in', len(Z), 'reports, all the same'); print('reports: PASS'); raise SystemExit
R, L = ((P / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')); W = ['', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']
JD, DV = 'Jobs and Democracy PAC', 'Defending Our Values PAC'
ok(len(C) == 16 == len({x['cand_id'] for x in C}) and {a['cand_id'] for a in A} == {x['cand_id'] for x in C}, 'the sixteen')
for x in C:
    a = [y for y in A if y['cand_id'] == x['cand_id']]; back = sum(c(f['dollars']) for f in F if f['cand_id'] == x['cand_id'])
    ok(sum(c(y['dollars']) for y in a) == c(x['dollars_as_filed']) and back == c(x['refund']) and c(x['dollars_as_filed']) - back == c(x['dollars']), 'the sum of ' + x['name'])
    ok({y['pac'] for y in a} == {x['pac']} and {y['for_or_against'] for y in a} == {x['for_or_against']} and all(y['candidate'] == x['name'] for y in a), 'the PAC of ' + x['name'])
    e = [y for y in E if y['cand_id'] == x['cand_id']]; ok(e and e[-1]['outcome'].split(' ')[0] == x['in_the_end'] and e == sorted(e, key=lambda y: y['day']), 'the elections of ' + x['name'])
    ok((x['in_congress_from_january'] == 'yes') == (e[-1]['day'] == '2026-11-03' and e[-1]['outcome'].startswith('won')), 'the seat of ' + x['name'])
    ok('| {} | {} | {} | {} | {} | {} | {} |'.format(x['name'], x['party'], x['race'], usd(c(x['dollars'])), x['for_or_against'], x['the_election_of_the_ads'], x['in_the_end']) in R, 'the row of ' + x['name'])
su = lambda p: sum(c(x['dollars']) for x in C if p in ('', x['pac'])); t = su(''); bo = next(x for x in C if x['name'] == 'Alex Bores'); b = c(bo['dollars'])
ok('## {}, {}'.format(JD, usd(su(JD))) in R and '## {}, {}'.format(DV, usd(su(DV))) in R and 'Together {}.'.format(usd(t)) in R and R.startswith('# {} in ads for and against 16 candidates'.format(mil(t))), 'the sums'); ok(b * 2 > t and 'Ads for Alex Bores are {:.0f} percent of it.'.format(b / t * 100) in R, 'the share of Bores')
ok('Bores got {:,} votes'.format(int(next(e for e in E if e['cand_id'] == bo['cand_id'])['votes'])) in R, 'the votes of Bores')
for z in Z: ok(sum(c(a['dollars']) for a in A if a['report'] == z['report']) == c(z['dollars_of_ads']), 'the ads of report ' + z['report'])
for p in (JD, DV):
    g = [x for x in G if x['pac'] == p and x['counted_as_given'] == 'yes']; ok('({} of {})'.format(usd(c(g[0]['dollars'])), usd(sum(c(x['dollars']) for x in g))) in R, 'what was given to ' + p); ok('{:.1f} percent'.format(c(g[0]['dollars']) / sum(c(x['dollars']) for x in g) * 100) in R and g[0]['from'].startswith('Public First Action'), 'the share of the nonprofit in ' + p)
sup = [x for x in C if x['for_or_against'] == 'for']; opp = [x for x in C if x not in sup]; win = [x for x in sup if x['in_congress_from_january'] == 'yes']; w = lambda q: W[sum(1 for x in win if x['party'] == q)]
ok('The two backed {} candidates. {} of them will be in Congress in January, {} Democrats and {} Republicans. All {} that they were against lost.'.format(len(sup), W[len(win)].capitalize(), w('Democratic'), w('Republican'), W[len(opp)]) in R and all(x['in_the_end'] == 'lost' for x in opp), 'how it ended')
lost = [x for x in sup if x not in win]; ok('the {} it had backed who lost'.format(W[len(lost)]) in R and all(x['name'] in R.split('It does not name')[1].split('\n')[0] for x in lost), 'the names that are missing')
f = F[0]; ok('the page of the $43 million' in R and f['line'] == 'SA15.4296' and sum(c(x['dollars']) for x in G if x['counted_as_given'] == 'no') == 103712833, 'the refunds of the vendor'); ok(len(F) == 1 and '{} for Brian Poindexter on April 22'.format(usd(c(f['dollars']))) in R and any(a['line'] == 'SE.4216' and c(a['dollars']) == c(f['dollars']) and a['day_paid'] == '2026-04-22' for a in A), 'the refund')
pic = R.splitlines()[2]; ok(pic.startswith('![') and all(x in pic for x in (mil(su(JD)), usd(b), mil(su(DV)))), 'the picture line'); ok('the {} reports'.format(len(Z)) in R and max(z['through'] for z in Z) == '2026-11-23', 'the reports')
ok('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.' in R and '$6,050,000 to four' in R, 'the fixed sentences')
for s, k in (('$7,110', 'Texting'), ('$3,330', 'Mobile Billboard Truck')): ok(usd(sum(c(a['dollars']) for a in A if a['what'] == k)) == s and s in L, k)
for q in re.findall(r'"([^"]+)"', R + L): ok(q in [x['words'] for x in Q], 'a quotation that the table has not: ' + q[:60])
for s in S: ok('](' + s['address'] + ')' in R or s['source_id'] in ('S4', 'S5'), 'the address of ' + s['source_id'])
for x in re.findall(r'\]\((?!http)([^)#]+)\)', R + L): ok(x == 'CARD.png' or x.startswith('../') or (P / x).exists(), 'link ' + x)
print(usd(t), 'for and against', len(C), 'candidates,', len(A), 'ads in', len(Z), 'reports'); print('count: PASS')
