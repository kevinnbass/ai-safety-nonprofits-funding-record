"""python3 -IB build/count.py --check     adds up every gift and every ad again and holds README.md and LIMITS.md against the tables.
python3 -IB build/count.py --reports   loads the reports from the FEC again and takes every gift and every ad from them."""
import csv, hashlib, re, sys, time, urllib.request
from collections import Counter
from pathlib import Path
P = Path(__file__).resolve().parents[1]; c = lambda x: round(float(x) * 100); usd = lambda v: '${:,}'.format((v + 50) // 100); mil = lambda v: '${:.1f} million'.format(v / 1e8); pct = lambda a, b: '{:.1f} percent'.format(a / b * 100)
def rd(n):
    with open(P / n, encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
def ok(x, w):
    if not x: raise SystemExit('count: FAIL ' + w)
G, T, N, E, C, A, F, Z, B, Q = (rd('tables/' + n + '.tsv') for n in ('gifts', 'who_gave_to_whom', 'from_the_nonprofit', 'the_people_with_names', 'candidates', 'every_ad', 'refunds', 'reports', 'the_road_back', 'quotations')); S = rd('sources.tsv')
J, V, U = OWN = ['Jobs and Democracy PAC', 'Defending Our Values PAC', 'Public First']; NP = 'Public First Action'
if '--reports' in sys.argv:
    g, a = [], []
    for r in Z:
        b = urllib.request.urlopen(urllib.request.Request(r['address'], headers={'User-Agent': 'research-notes/1.0'}), timeout=60).read(); time.sleep(.6); ok(hashlib.sha256(b).hexdigest() == r['sha256'], 'report ' + r['report'] + ' is another file now')
        for l in b.decode('latin-1').split('\n'):
            f = [x.strip() for x in l.rstrip('\r').split('\x1c')] + [''] * 60; memo = 'X' in (f[40], f[41], f[42])
            if f[0].startswith('SA') and not memo:
                w = f[6] or f[7] + ', ' + f[8]
                if r['committee'] in OWN or w.upper().startswith(NP.upper()): g.append((r['report'], f[0], w, f[19], c(f[20])))
            if f[0] == 'SE' and f[42] != 'X' and f[28] != 'JACKSON' and r['committee'] in (J, V): a.append((r['report'], f[2], f[27], c(f[20])))
    ok(Counter(g) == Counter((x['report'], x['line'], x['giver_as_printed'], x['day'].replace('-', ''), c(x['dollars'])) for x in G), 'the gifts of the reports'); ok(Counter(a) == Counter((x['report'], x['line'], x['cand_id'], c(x['dollars'])) for x in A), 'the ads of the reports')
    print(len(g), 'gifts and refunds and', len(a), 'ads in', len(Z), 'reports, all the same'); print('reports: PASS'); raise SystemExit
R, L = ((P / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')); su = lambda q: sum(c(g['dollars']) for g in G if q(g)); given = lambda k: su(lambda g: g['committee'] == k and g['kind'] == 'gift'); by = lambda k, w: su(lambda g: g['committee'] == k and g['kind'] == 'gift' and g['who_that_is'] == w)
KIN = {'the nonprofit': '**Public First Action**, the nonprofit', 'super PAC of the same group': 'Public First, another super PAC of the group', 'person': 'people, by name', 'another group': 'other groups'}
for g in G:
    n = g['giver_as_printed'].upper(); w = 'vendor' if g['line'] == 'SA15' else 'the nonprofit' if n.startswith(NP.upper()) else 'super PAC of the same group' if n == U.upper() else None
    ok((w is None and g['who_that_is'] in ('person', 'another group') and (g['who_that_is'] == 'person') == (', ' in n and 'INC' not in n)) or w == g['who_that_is'], 'who that is: ' + n); ok((g['kind'] == 'gift') == (g['line'] != 'SA15'), 'the kind of ' + n); ok(g['committee'] in OWN or w == 'the nonprofit', 'a gift that does not belong here: ' + n)
    ok((g['giver'] == NP) == (w == 'the nonprofit') and (g['giver'] == U) == (w == 'super PAC of the same group'), 'the giver of ' + n); ok(c(g['dollars']) > 0 and re.fullmatch(r'202[56]-\d\d-\d\d', g['day']), 'a line of ' + n)
ok({(t['committee'], t['who_gave']) for t in T} == {(g['committee'], g['who_that_is']) for g in G if g['committee'] in OWN and g['kind'] == 'gift'}, 'who gave to whom')
parts = {J: R.split('**2. The super PAC.**')[1].split('**3.')[0], U: R.split('## The small road')[1].split('## ')[0], V: R.split('## The same nonprofit')[1].split('## ')[0]}
for t in T:
    v, w = by(t['committee'], t['who_gave']), given(t['committee']); ok(v == c(t['dollars']) and '{:.1f}'.format(v / w * 100) == t['percent_of_what_it_was_given'] and '| {} | {} | {} |'.format(KIN[t['who_gave']], usd(v), pct(v, w)) in parts[t['committee']], 'the share of {} in {}'.format(t['who_gave'], t['committee'])); ok('was given {}:'.format(usd(w)) in parts[t['committee']], 'what was given to ' + t['committee'])
ok(len(N) == 7 and N == sorted(N, key=lambda n: -float(n['dollars'])), 'the seven')
for n in N:
    g = [x for x in G if x['committee'] == n['committee'] and x['giver'] == NP]; ok(len(g) == int(n['payments']) and sum(c(x['dollars']) for x in g) == c(n['dollars']) and min(x['day'] for x in g) == n['first_day'] and max(x['day'] for x in g) == n['last_day'], 'the nonprofit to ' + n['committee']); ok('| {} | {} | {} | {} | {} |'.format(n['committee'], n['payments'], n['first_day'], n['last_day'], usd(c(n['dollars']))) in R, 'the row of ' + n['committee'])
ok('Together {}, of it {} for the four that are not its own super PACs.'.format(usd(sum(c(n['dollars']) for n in N)), usd(sum(c(n['dollars']) for n in N if n['committee'] not in OWN))) in R, 'all that the nonprofit gave')
K = ('to_jobs_and_democracy', 'to_defending_our_values', 'to_public_first')
for e in E:
    g = [x for x in G if x['giver'] == e['name']]; ok(all(sum(c(x['dollars']) for x in g if x['committee'] == o) == c(e[k]) for o, k in zip(OWN, K)) and sum(c(x['dollars']) for x in g) == c(e['dollars']) and e['employer_as_printed'] == ' / '.join(sorted({x['employer'] for x in g if x['employer']})), 'the gifts of ' + e['name'])
ok({e['name'] for e in E} == {g['giver'] for g in G if g['who_that_is'] == 'person'}, 'the people'); an = [e for e in E if e['employer_as_printed'].startswith('Anthropic')]
ok('All {} people with names in the three super PACs gave {} together, {} of them at Anthropic {}.'.format(len(E), usd(sum(c(e['dollars']) for e in E)), len(an), usd(sum(c(e['dollars']) for e in an))) in R, 'the people together')
ua = su(lambda g: g['committee'] == U and g['employer'] == 'Anthropic PBC'); am = su(lambda g: g['giver'] == 'Dario Amodei'); ok('{} of it, {}, is from people who name Anthropic as their employer.'.format(usd(ua), pct(ua, given(U))) in R and ua * 2 > given(U), 'Anthropic as employer'); ok('The largest gift by a person is {} from Dario Amodei'.format(usd(am)) in R and am == max(c(g['dollars']) for g in G if g['who_that_is'] == 'person'), 'Amodei')
ok(len(C) == 16, 'the sixteen')
for x in C:
    a = [y for y in A if y['cand_id'] == x['cand_id']]; back = sum(c(f['dollars']) for f in F if f['cand_id'] == x['cand_id']); ok(sum(c(y['dollars']) for y in a) == c(x['dollars_as_filed']) and c(x['dollars_as_filed']) - back == c(x['dollars']) and back == c(x['refund']) and {y['pac'] for y in a} == {x['pac']}, 'the ads of ' + x['name'])
jt, vt = (sum(c(x['dollars']) for x in C if x['pac'] == p) for p in (J, V)); bo = next(x for x in C if x['name'] == 'Alex Bores'); b = c(bo['dollars']); ok(R.count(usd(b)) == 2 and bo['pac'] == J and bo['first_day'] == '2026-02-19' and bo['last_day'] == '2026-06-23' and 'from February 19 to June 23, 2026' in R and 'lost' in bo['in_the_end'], 'the ads for Bores')
ok('Together the two paid {} for ads for and against {} candidates, {} the one and {} the other.'.format(usd(jt + vt), len(C), usd(jt), usd(vt)) in R, 'the ads together'); ok('{} for Alex Bores and {} on {} others'.format(mil(b), mil(jt + vt - b), len(C) - 1) in R and all(w in R.splitlines()[2] for w in ('$40 million that Anthropic announced', '$43 million that the group says', '1,000 people without names', '{} candidates'.format(len(C)))) and len(F) == 1 and F[0]['line'] == 'SA15.4296' and R.startswith('# Who paid for $15 million in ads for Alex Bores? More than three of every four dollars') and by(J, 'the nonprofit') * 4 > given(J) * 3, 'the picture line')
ref = su(lambda g: g['kind'] != 'gift'); ok('sent back {}.'.format(usd(ref)) in L and 'is {}.'.format(pct(by(J, 'the nonprofit'), given(J) + ref)) in L and {g['giver'] for g in G if g['kind'] != 'gift'} == {'Bryson Gillette, LLC'} and all(g['committee'] == J for g in G if g['kind'] != 'gift'), 'the refund of the firm'); ok('gave {} to the two super PACs'.format(usd(by(J, 'another group') + by(V, 'another group'))) in L and by(U, 'another group') == 0, 'two other groups')
want = [b, given(J), by(J, 'the nonprofit'), 8300000000, 4000000000, 4300000000, by(J, 'super PAC of the same group'), given(U), ua, am]; ok([c(x['dollars']) for x in B] == want and [x['step'] for x in B] == [str(i) for i in range(1, 11)], 'the road back'); ok([x['how_it_is_known'] for x in B] == ['filed'] * 3 + ['said by the group', 'announced by Anthropic', 'said by the group'] + ['filed'] * 4, 'how it is known'); ok(want[4] + want[5] == want[3] and '$83 million' in R and '$43 million' in R and 'gave {} to Jobs and Democracy PAC'.format(usd(want[6])) in R, 'the group and Anthropic')
for z in Z: ok(su(lambda g: g['report'] == z['report']) == c(z['dollars_in_gifts_table']) and sum(c(a['dollars']) for a in A if a['report'] == z['report']) == c(z['dollars_of_ads']) and {g['committee'] for g in G if g['report'] == z['report']} <= {z['committee']}, 'report ' + z['report'])
ok({g['report'] for g in G} | {a['report'] for a in A} <= {z['report'] for z in Z} and 'the {} reports'.format(len(Z)) in R, 'the reports'); ok('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.' in R, 'the fixed sentence')
for s, w in (('$84,053', L), ('$104,965', L), ('$665', L)): ok(s in w, s)
for n in ('ALT', 'ALT_CLAIM'): ok('Public First Action, a nonprofit ($83 million with its PACs, by its own word)' in (P / (n + '.txt')).read_text(encoding='utf-8') and '"with its PACs,"' in (P / (n.replace('ALT', 'card').lower() + '.json')).read_text(encoding='utf-8'), 'the $83 million is of the group with its PACs: ' + n)
for q in re.findall(r'"([^"]+)"', R + L): ok(q in [x['words'] for x in Q], 'a quotation that the table has not: ' + q[:60])
for s in S: ok('](' + s['address'] + ')' in R + L or s['source_id'] == 'S1', 'the address of ' + s['source_id'])
for x in re.findall(r'\]\((?!http)([^)#]+)\)', R + L): ok(x in ('CARD.png', 'CARD_CLAIM.png') or x.startswith('../') or (P / x).exists(), 'link ' + x)
print(usd(b), 'for Alex Bores,', len(G), 'gifts and refunds,', len(A), 'ads,', len(Z), 'reports'); print('count: PASS')
