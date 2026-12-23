"""python3 -IB build/count.py --check     counts the films again and holds README.md and LIMITS.md against the tables."""
import csv, difflib, re
from pathlib import Path
P = Path(__file__).resolve().parents[1]
def rd(n):
    with open(P / n, encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
def ok(x, w):
    if not x: raise SystemExit('count: FAIL ' + w)
F, S, G, Q, Z = (rd('tables/' + n + '.tsv') for n in ('films', 'side_by_side', 'who_funds_the_two', 'quotations', '../sources'))
R, L = ((P / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')); JD, DV, NP = 'Jobs and Democracy PAC', 'Defending Our Values PAC', 'Public First Action, the nonprofit'; W = 'zero one two three four five six seven eight nine ten'.split()
ok(len({f['film'] for f in F}) == len(F) and all(re.fullmatch(r'CR\d{20}', x) for f in F for x in f['google_ads'].split()) and len({x for f in F for x in f['google_ads'].split()}) == sum(len(f['google_ads'].split()) for f in F), 'a film stands twice')
for f in F:
    ok(f['side'] == ('Republicans' if f['paid_for_by'] == DV else 'Democrats') and f['paid_for_by'] in (JD, DV, NP), 'who paid ' + f['film']); ok(f['first_day'] <= f['last_day'] and f['first_day'] > '2026-01', 'the days of ' + f['film'])
    ok((f['says_ai'] == 'yes') == bool(re.search(r'\bAI\b|artificial intelligence', f['words_spoken'] + ' ' + f['words_on_screen'], re.I)), 'AI in ' + f['film']); ok(f['film'] in f['google_page'], 'the page of ' + f['film']); ok(bool(f['words_spoken']) == bool(f['sha256_of_the_film']), 'the sound of ' + f['film'])
rep, dem = ([f for f in F if f['side'] == s] for s in ('Republicans', 'Democrats')); snd = lambda x: [f for f in x if f['words_spoken']]; ai = lambda x: [f for f in x if f['says_ai'] == 'yes']
for n, x in (('Republicans', rep), ('Democrats', dem)): ok('| {} | {} | {} | {} |'.format(n, len(x), len(snd(x)), len(ai(x))) in R, 'the row of the ' + n)
bo = [f for f in ai(dem) if f['candidate'] == 'Alex Bores']; ok('{} of the {} are for Alex Bores.'.format(W[len(bo)].capitalize(), W[len(ai(dem))]) in R and [f['paid_for_by'] for f in ai(dem) if f not in bo] == [NP] == [f['paid_for_by'] for f in F if f['candidate'] == 'Josh Gottheimer'], 'who says AI')
ok('all {} films'.format(len(F)) in R and 'carry {} different films'.format(len(F)) in L and len(F) - len(snd(F)) == 1, 'the number of films')
by = {f['film']: f for f in F}
for s in S:
    f = by[s['film']]; ok(s['words_on_screen'] in f['words_on_screen'] and s['words_spoken'].lower() in f['words_spoken'].lower(), 'the words of ' + s['picture']); ok(all(s[k] == f[k] for k in ('paid_for_by', 'candidate', 'first_day', 'last_day', 'youtube')), 'the film of ' + s['picture']); ok(all((P / 'stills' / s[k]).is_file() for k in ('picture', 'picture_who_paid')), 'a picture is missing')
    row = [l for l in R.splitlines() if 'stills/' + s['picture'] + ')' in l]; ok(len(row) == 1 and all(x in row[0] for x in (s['month'], s['paid_for_by'], s['candidate'] + ', ' + s['place'], '"' + s['words_spoken'] + '"', s['first_day'] + ' to ' + s['last_day'], s['youtube'], 'stills/' + s['picture_who_paid'], 'second ' + s['second'].split(' ')[0] + ']')) and row[0].split('|')[4].strip() in s['words_on_screen'], 'the row of ' + s['picture'])
    ok({'June': '06', 'May': '05', 'February': '02'}[s['month']] == s['first_day'][5:7], 'the month of ' + s['picture'])
t = [s for s in S if s['group'] == '1']; ok(len(t) == 2 and {s['paid_for_by'] for s in t} == {JD, DV} and max(s['first_day'] for s in t) <= min(s['last_day'] for s in t) and 'June 5 to 16 and June 3 to 17' in L and [(s['first_day'], s['last_day']) for s in t] == [('2026-06-05', '2026-06-16'), ('2026-06-03', '2026-06-17')], 'the same two weeks')
w = [re.sub(r"[^a-z' ]", '', by[s['film']]['words_spoken'].lower()).split() for s in S if s['group'] == '2']; d = [o for o in difflib.SequenceMatcher(None, *w, autojunk=False).get_opcodes() if o[0] != 'equal']; ok(len(d) == 1 and len(w[0]) == len(w[1]) and w[0][d[0][1]:d[0][2]] == ['overhaul'] and w[1][d[0][3]:d[0][4]] == ['abolish'] and 'The words differ in one: overhaul, abolish.' in R, 'the two Allred films')
a, b = [[x.strip() for x in by[s['film']]['words_on_screen'].split('/')] for s in S if s['group'] == '2']; ok([(x, y) for x, y in zip(a, b) if x != y] == [('OVERHAUL ICE', 'ABOLISH ICE')] and len(a) == len(b), 'the screen of the two Allred films')
m = [by[s['film']] for s in S if s['group'] == '3']; al = [by[s['film']] for s in S if s['group'] == '2']; ok(all(x['first_day'] <= y['last_day'] and y['first_day'] <= x['last_day'] for x, y in zip(m, al)), 'the weeks of the Allred films'); ok(al[0]['first_day'] < '2026-03-03' < al[0]['last_day'] and al[1]['last_day'] == '2026-05-26' and al[1]['first_day'] == '2026-05-16', 'the primary and the runoff')
sh = []
for p in (JD, DV):
    g = [x for x in G if x['pac'] == p and x['counted_as_given'] == 'yes']; sh.append('{:.1f} percent'.format(float(next(x['dollars'] for x in g if x['from'] == NP)) / sum(float(x['dollars']) for x in g) * 100))
ok('{} and {} of what they were given'.format(*sh) in R, 'the two shares'); ok('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.' in R, 'the fixed sentence')
pic = R.splitlines()[2]; ok(pic.startswith('![') and all(s['words_on_screen'] in pic for s in S[:2]) and all(x in pic for x in ('ABOLISH ICE, May', 'REMOVE ILLEGALS, February')), 'the picture line'); ok('ABOLISH ICE is May and REMOVE ILLEGALS is February' in L, 'the months in LIMITS')
words = [x['words'] for x in Q] + [s['words_spoken'] for s in S] + ['remove the illegals', 'remove illegals']; words.append(Q[0]['words'] + ' ' + Q[1]['words'])
for q in re.findall(r'"([^"]+)"', R + L): ok(q in words, 'a quotation that the table has not: ' + q[:60])
for z in Z: ok('](' + z['address'] + ')' in R + L or z['source_id'] == 'S1', 'the address of ' + z['source_id']); ok(re.fullmatch('[0-9a-f]{64}', z['sha256_of_the_saved_file']), 'a hash')
for x in re.findall(r'\]\((?!http)([^)#]+)\)', R + L): ok(x == 'CARD.png' or x.startswith('../') or (P / x).exists(), 'link ' + x)
ok('Google lists 198 ads' in L and 'for 54 of them' in L and sum(len(f['google_ads'].split()) for f in F) == 198 - 54, 'the ads at Google')
print(len(F), 'films,', len(snd(F)), 'with sound,', len(ai(rep)), 'of', len(rep), 'for Republicans and', len(ai(dem)), 'of', len(dem), 'for Democrats say AI'); print('count: PASS')
