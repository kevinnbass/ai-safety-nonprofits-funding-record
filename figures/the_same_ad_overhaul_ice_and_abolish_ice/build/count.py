"""python3 -IB build/count.py --check   holds README.md and LIMITS.md against the tables."""
import csv, re
from pathlib import Path
P = Path(__file__).resolve().parents[1]; MON = ['', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']; day = lambda d: '{} {}, {}'.format(MON[int(d[5:7])], int(d[8:]), d[:4])
def rd(n):
    with open(P / n, encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
def ok(x, w):
    if not x: raise SystemExit('count: FAIL ' + w)
F, W, X, S, E, M = (rd('tables/' + n + '.tsv') for n in ('the_two_films', 'the_words_spoken', 'picture', 'sound', 'elections', 'the_other_side')); R, L = ((P / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md'))
ok([f['word_on_the_screen'] for f in F] == ['OVERHAUL ICE', 'ABOLISH ICE'] and {f['paid_for_by'] for f in F} == {'Jobs and Democracy PAC'} and {f['for'] for f in F} == {'Colin Allred'}, 'the two films')
for f in F: ok('| {} | **{}** | {} | {} | {} | {} times | [Google]({}) |'.format(f['film'], f['word_on_the_screen'], day(f['first_day']), day(f['last_day']), f['paid_to_google'], ' to '.join('{:,}'.format(int(x)) for x in f['shown'].split('-')), f['address']) in R, 'the row of ' + f['film'])
a, b = (w['words'].split() for w in W); d = [(p, q) for p, q in zip(a, b) if p != q]; ok(len(a) == len(b) and d == [('overhaul', 'abolish')], 'one word in {}'.format(len(a)))
for w in W: s = next(s for s in re.split(r'(?<=\.) ', w['words']) if ' ICE ' in s); ok('"{}"'.format(s) in R and 'The sentence in ' + w['film'] in R, 'the sentence of ' + w['film'])
x = [float(r['second']) for r in X if float(r['difference']) > 3]; v = [float(r['difference']) for r in X if float(r['difference']) > 3]; s = [float(r['second']) for r in S if float(r['match']) < .9]
ok('{} pairs of frames. They differ from second {:.1f} to {:.1f},'.format(len(X), x[0], x[-1]) in R and len(x) == round((x[-1] - x[0]) * 6) + 1 and 'it is {:.1f} to {:.1f}.'.format(min(v), max(v)) in L, 'the picture'); ok('{} quarter seconds. It is the same recording but for seconds {:.2f} to {:.2f}.'.format(len(S), s[0], s[-1] + .25) in R and len(s) == round((s[-1] - s[0]) * 4) + 1 and len(X) == 180 and len(S) == 120, 'the sound'); ok(s[0] <= x[0] and x[-1] <= s[-1] + .25, 'the word in the sentence')
ok('the Democratic primary of {}, in which Colin Allred came first with {:.1f} percent'.format(day(E[0]['day']), float(E[0]['percent'])) in R and 'the runoff of {}, which Allred won with {:.1f} percent'.format(day(E[1]['day']), float(E[1]['percent'])) in R and E[1]['outcome'] == 'won', 'the elections'); ok(F[0]['first_day'] < E[0]['day'] < F[0]['last_day'] < F[1]['first_day'] < F[1]['last_day'] <= E[1]['day'], 'the days of the films and the elections')
m = M[0]; ok('From {} to {} that one ran an ad for {} near Houston with the words "{}" ([Google]({}))'.format(day(m['first_day']), day(m['last_day']), m['for'], m['word_on_the_screen'], m['address']) in R and m['paid_for_by'] == 'Defending Our Values PAC', 'the ad near Houston'); ok('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.' in R and 'cannot be used for elections' in R and 'is not known, and this page does not guess' in L and 'is not said to have asked for either ad' in L, 'the fixed sentence and the limits')
for y in re.findall(r'\]\((?!http)([^)#]+)\)', R + L): ok(y == 'CARD.png' or y.startswith('../') or (P / y).exists(), 'link ' + y)
print(len(a), 'words, one changed,', len(X), 'pairs of frames,', len(x), 'different'); print('count: PASS')
