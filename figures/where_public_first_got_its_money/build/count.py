"""python3 -IB build/count.py --check     adds up every gift again and holds README.md and LIMITS.md against the tables.
python3 -IB build/count.py --reports   loads the reports from the FEC again and takes the gifts from them."""
import csv, hashlib, re, sys, time, urllib.request
from collections import Counter, defaultdict
from pathlib import Path
P = Path(__file__).resolve().parents[1]; c = lambda x: round(float(x) * 100); usd = lambda v: '${:,}'.format((v + 50) // 100); mil = lambda v: '${:.1f} million'.format(v / 1e8); pct = lambda a, b: '{:.1f} percent'.format(a / b * 100)
def rd(n):
    f = P / 'tables' / (n + '.tsv')
    if not f.exists(): return []
    with open(f, encoding='utf-8') as h: return list(csv.DictReader(h, delimiter='\t', quoting=csv.QUOTE_NONE))
def ok(x, w):
    if not x: raise SystemExit('count: FAIL ' + w)
G, Y, E, Z, Q, A, B, F, O, J = (rd(n) for n in ('gifts', 'where_from', 'people', 'reports', 'quotations', 'its_ads', 'both_sides_on_one_day', 'its_films', 'where_it_went', 'four_days_in_june')); S = rd('../sources')
JD, DV, PF, NP = 'Jobs and Democracy PAC', 'Defending Our Values PAC', 'Public First', 'Public First Action'; ok(len({g['committee'] for g in G}) == 1, 'one super PAC'); ME = G[0]['committee']; ok(ME in (JD, DV, PF), 'which super PAC')
if '--reports' in sys.argv:
    mine, other = [], []
    for r in Z:
        b = urllib.request.urlopen(urllib.request.Request(r['address'], headers={'User-Agent': 'research-notes/1.0'}), timeout=60).read(); time.sleep(.6); ok(hashlib.sha256(b).hexdigest() == r['sha256'], 'report ' + r['report'] + ' is another file now')
        for l in b.decode('latin-1').split('\n'):
            f = [x.strip() for x in l.rstrip('\r').split('\x1c')] + [''] * 60
            if f[0].startswith('SA') and 'X' not in (f[40], f[41], f[42]):
                w = f[6] or f[7] + ', ' + f[8]
                if r['committee'] == ME: mine.append((r['report'], f[0], w, f[19], c(f[20])))
                else: other.append((r['report'], w.upper(), f[19], c(f[20])))
            if ME == PF and r['committee'] == PF: ok(f[0] != 'SE', 'an ad in ' + r['report'])
    ok(Counter(mine) == Counter((x['report'], x['line'], x['giver_as_printed'], x['day'].replace('-', ''), c(x['dollars'])) for x in G), 'the gifts of the reports')
    for b in B: n = b['giver'].split(' '); ok((b['other_report'], (n[-1] + ', ' + n[0]).upper(), b['day'].replace('-', ''), c(b['other_dollars'])) in other, 'the gift to the other side of ' + b['giver'])
    if O: ok(Counter((x[0], x[2], x[3]) for x in other if x[1] == PF.upper()) == Counter((o['report'], o['day'].replace('-', ''), c(o['dollars'])) for o in O), 'where it went')
    print(len(mine), 'gifts and refunds in', len(Z), 'reports, all the same'); print('reports: PASS'); raise SystemExit
R, L = ((P / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')); W = 'zero one two three four five six seven eight nine ten'.split(); T = R.split('\n')[0]
N1, N2, AN, OP, OG = 'Public First Action, the nonprofit', 'Public First, another super PAC of the group', 'people at Anthropic, by name', 'other people, by name', 'other groups'; s = defaultdict(int); p = defaultdict(lambda: [set(), set(), 0, []])
for g in G:
    n = g['giver_as_printed'].upper(); k = 'refund' if g['line'] == 'SA15' else N1 if n.startswith(NP.upper()) else N2 if n == PF.upper() else (AN if g['employer'].startswith('Anthropic') else OP) if ', ' in n and 'INC' not in n else OG
    ok((g['kind'] == 'gift') == (k != 'refund') and c(g['dollars']) > 0 and re.fullmatch(r'202[56]-\d\d-\d\d', g['day']) and g['day'] <= '2026-11-23', 'a line of ' + n); s[k] += c(g['dollars'])
    if k in (AN, OP): q = p[g['giver']]; q[0].add(g['employer']); q[1].add(g['occupation']); q[2] += c(g['dollars']); q[3].append(g['day'])
t = sum(v for k, v in s.items() if k != 'refund'); ok('{} was given {}, by its reports'.format(ME, usd(t)) in R, 'what it was given'); ok({y['who_gave']: c(y['dollars']) for y in Y} == {k: v for k, v in s.items() if k != 'refund'}, 'where the money came from')
for y in Y: ok('{:.1f}'.format(c(y['dollars']) / t * 100) == y['percent'] and '| {} | {} | {} |'.format(y['who_gave'], usd(c(y['dollars'])), pct(c(y['dollars']), t)) in R, 'the share of ' + y['who_gave'])
ok({e['name'] for e in E} == set(p) and [c(e['dollars']) for e in E] == sorted((q[2] for q in p.values()), reverse=True), 'the people')
for e in E: q = p[e['name']]; ok(c(e['dollars']) == q[2] and e['employer_as_printed'] == ' / '.join(sorted(q[0])) and e['occupation_as_printed'] == ' / '.join(sorted(q[1])) and e['days'].split(' ') == q[3] and '| {} | {} | {} | {} | {} |'.format(e['name'], e['employer_as_printed'], e['occupation_as_printed'], ', '.join(q[3]), usd(q[2])) in R, 'the row of ' + e['name'])
an = [e for e in E if e['employer_as_printed'].startswith('Anthropic')]; own = s[N1] + s[N2]; pic = R.splitlines()[2]; ok(pic.startswith('![') and '](CARD.png)' in pic and mil(t) in pic, 'the picture line')
if A:
    ad = sum(c(a['dollars']) for a in A); ok('It paid {} for ads for and against {} '.format(usd(ad), W[len(A)]) in R and A == sorted(A, key=lambda a: -c(a['dollars'])), 'its ads'); ok('{:.0f} percent of '.format(own / t * 100) in T, 'the share in the title')
    for a in A: ok('| {} | {} | {} | {} | {} |'.format(a['candidate'], a['race'], usd(c(a['dollars'])), a['for_or_against'], a['in_the_end']) in R, 'the row of ' + a['candidate'])
if ME == JD: ok('paid {} for ads, and {} people are named'.format(mil(ad), W[len(E)]) in T and 'The {} gave {} together, {}.'.format(W[len(E)], usd(s[AN] + s[OP]), pct(s[AN] + s[OP], t)) in R and 'It gave {}.'.format(usd(s[N2])) in R and usd(t - own) in pic and pct(s[N1], t) in pic and pct(s[N2], t) in pic and 'from {} people'.format(W[len(E)]) in pic and 'sent back {}'.format(usd(s['refund'])) in L and '$13,500' in L and s[OG] == 1350000, 'the text on the six')
if ME == DV:
    ok(len(B) == 2 and '{} people gave the same sum'.format(W[len(B)].capitalize()) in R and 'the {} people named as donors'.format(W[len(E)]) in pic, 'both sides')
    for b in B: ok(b['dollars'] == b['other_dollars'] and (b['one_pac'], b['other_pac']) == (DV, JD) and any((g['giver'], g['day'], g['dollars'], g['report']) == (b['giver'], b['day'], b['dollars'], b['report']) for g in G) and '| {} | {} | {} | {} | {} |'.format(b['day'], b['giver'], b['employer_as_printed'], usd(c(b['dollars'])), usd(c(b['other_dollars']))) in R and {b['report'], b['other_report']} <= {z['report'] for z in Z}, 'the two gifts of ' + b['giver'])
    ok('two gifts of $100,000 by Jan Leike of Anthropic on February 23, 2026' in pic and (B[0]['giver'], B[0]['day'], c(B[0]['dollars'])) == ('Jan Leike', '2026-02-23', 10000000), 'the picture line on the two gifts')
    y = sum(f['names_trump'] == 'yes' for f in F); ok(all(f['says_ai'] == 'no' for f in F) and '{} different films of it were found at Google. President Trump is named or shown by name in {} of them, and AI in none. One of the {}, for Alex Mealer in October, has no sound here.'.format(len(F), y, len(F)) in R, 'its films')
if ME == PF:
    w = {k: sum(c(o['dollars']) for o in O if o['to'] == k) for k in (JD, DV)}; z = sum(w.values()); ok(sum(w.values()) == sum(c(o['dollars']) for o in O) and 'Together {}.'.format(usd(z)) in R and all('| {} | {} | {} |'.format(k, usd(v), pct(v, z)) in R and usd(v) in pic for k, v in w.items()), 'where it went'); ok('{:.0f} percent of '.format(s[AN] / t * 100) in T and 'from {} people at Anthropic'.format(W[len(an)]) in T and 'from {} people at Anthropic'.format(W[len(an)]) in pic and pct(s[AN], t) in pic, 'the title')
    g = [x for x in G if '2026-06-08' <= x['day'] <= '2026-06-11' and x['employer'].startswith('Anthropic')]; ok([(j['day'], j['name'], j['dollars']) for j in J] == [(x['day'], x['giver'], x['dollars']) for x in g] and all('| {} | {} | {} |'.format(j['day'], j['name'], usd(c(j['dollars']))) in R for j in J) and '{} from {} people at Anthropic.'.format(usd(sum(c(j['dollars']) for j in J)), W[len(J)]) in R, 'the four days'); ok('On June 12 Public First gave $2,000,000 to Jobs and Democracy PAC' in R and any((o['day'], o['to'], c(o['dollars'])) == ('2026-06-12', JD, 200000000) for o in O), 'June 12'); ok('$9,000' in L and any((o['day'], c(o['dollars'])) == ('2026-02-19', 900000) for o in O), 'the video')
ok('the {} reports'.format(len(Z)) in R and max(z['through'] for z in Z if z['committee'] == ME) == '2026-11-23' and {g['report'] for g in G} <= {z['report'] for z in Z}, 'the reports'); ok('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.' in R, 'the fixed sentence'); ok('$665' in L, 'the small gifts')
for q in re.findall(r'"([^"]+)"', R + L): ok(q in [x['words'] for x in Q], 'a quotation that the table has not: ' + q[:60])
for x in S: ok('](' + x['address'] + ')' in R, 'the address of ' + x['source_id'])
for x in re.findall(r'\]\((?!http)([^)#]+)\)', R + L): ok(x == 'CARD.png' or x.startswith('../') or (P / x).exists(), 'link ' + x)
print(ME, 'was given', usd(t) + ',', len(G), 'lines,', len(E), 'people by name,', len(an), 'of them at Anthropic'); print('count: PASS')
