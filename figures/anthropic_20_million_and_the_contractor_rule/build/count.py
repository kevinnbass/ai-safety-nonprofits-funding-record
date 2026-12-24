"""python3 -IB build/count.py --check   counts the days and the pages again and holds README.md and LIMITS.md against the tables."""
import csv, re
from datetime import date
from pathlib import Path
P = Path(__file__).resolve().parents[1]; MON = ['', 'Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']; day = lambda d: '{} {}, {}'.format(MON[int(d[5:7])], int(d[8:]), d[:4])
def rd(n):
    with open(P / n, encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
def ok(x, w):
    if not x: raise SystemExit('count: FAIL ' + w)
D, T, Q, S = rd('tables/the_days.tsv'), rd('tables/stories.tsv'), rd('tables/quotations.tsv'), rd('sources.tsv'); R, L = ((P / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')); W = {s['source_id']: s for s in S}; K = {x['id']: x for x in Q}
gift, answer = (next(d['day'] for d in D if d['what'].startswith(w)) for w in ('Anthropic announces $20 million for', 'Transformer prints')); n = (date.fromisoformat(answer) - date.fromisoformat(gift)).days
ok(gift == '2026-02-12' and answer == '2026-04-13' and n == 60, 'the days between'); ok(R.startswith("# Anthropic's $20 million and the law on government contractors: it took {} days until".format(n)) and 'Two headlines, {} days apart.'.format(n) in R, 'the title and the picture line')
ok(D == sorted(D, key=lambda d: d['day']), 'the days in order')
for d in D: ok('| {} | {} | [{}]({}) |'.format(day(d['day']), d['what'], d['source_id'], W[d['source_id']]['address']) in R, 'the row of ' + d['day'] + ', ' + d['what'][:30]); ok(all(K[i]['source_id'] in (d['source_id'], 'S10') for i in d['quotations'].split()), 'the quotations of ' + d['day'])
b = [t for t in T if gift <= t['day'] < answer]; a = [t for t in T if t['day'] >= answer]; ok(len(a) + len(b) == len(T) and all(t['before_or_after_april_13'] == ('before' if t in b else 'after') for t in T), 'before and after'); ok(all((t['names_a_limit'] == 'yes') == bool(t['words']) for t in T) and not any(t['names_a_limit'] == 'yes' for t in b), 'a limit in the pages before')
own = [t for t in b if 'www.anthropic.com' in t['address']]; two = [t for t in b if 'syndication.washingtonpost' in t['address']]; yes = sum(t['names_a_limit'] == 'yes' for t in a); ok(len(own) == len(two) == 1, 'the announcement and the second copy')
ok('{} saved pages of these {} days tell of the gift: {} stories, one more copy'.format(len(b), n, len(b) - 2) in R and 'finds one in {} of {} pages from April 13 on'.format(yes, len(a)) in R and '[{} pages that tell of the gift'.format(len(T)) in R and 'The {} pages are those'.format(len(b)) in L, 'the count of the pages')
ok('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.' in R, 'the fixed sentence'); ok('$18,960 of Claude' in D[1]['what'] and R.count('$18,960') == 2, 'the order'); ok('$34,000' in K['Q07']['words'] and R.count('$34,000') == 2, 'the fine'); ok('no finding that a law was broken' in R and 'Nothing here says that Anthropic broke the law' in L and 'nothing says that it was cleared' in L and 'What speaks for Anthropic' in R and 'by its own word Anthropic had restricted the money' in R and 'Nothing here says that Anthropic\'s money paid for any.' in L and 'With that restriction the gift is probably legal. Nobody has ruled on a gift like it.' in R and '$30 million had come from others' in R, 'the fairness')
AN = rd('tables/announcement_then_and_now.tsv'); ok(all(x['same'] == 'yes' and x['sha256_february_12'] == x['sha256_today'] for x in AN) and 'all {} parts of the text are the same today'.format(len(AN)) in R, 'the announcement then and now')
low = {x['words'].lower() for x in Q}
for t in re.findall(r'"([^"]+)"', R + L): ok(t.lower().rstrip('.') in {w.rstrip('.') for w in low} or t in ('No public word', 'PAC'), 'a quotation that the table has not: ' + t[:60])
used = R + L
for x in Q: ok(x['words'] in used or x['words'].lower() in used.lower() or x['id'] in ('Q02', 'Q07', 'Q09', 'Q12', 'Q13', 'Q14'), 'a quotation that is not used: ' + x['id']); ok(x['source_id'] in W, 'the source of ' + x['id'])
for s in S: ok('](' + s['address'] + ')' in used and re.fullmatch('[0-9a-f]{64}', s['sha256_of_the_saved_file']), 'the address of ' + s['source_id'])
for x in re.findall(r'\]\((?!http)([^)#]+)\)', used): ok(x == 'CARD.png' or x.startswith('../') or (P / x).exists(), 'link ' + x)
print(n, 'days,', len(b), 'pages before,', len(a), 'after,', yes, 'of them with the limit,', len(Q), 'quotations'); print('count: PASS')
