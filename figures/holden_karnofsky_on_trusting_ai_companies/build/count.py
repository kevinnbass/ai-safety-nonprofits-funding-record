"""python3 -IB build/count.py --check   multiplies the shares again and holds README.md and LIMITS.md against the tables."""
import csv, re
from decimal import Decimal as D
from pathlib import Path
P = Path(__file__).resolve().parents[1]; MON = ' Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.'.split(' '); day = lambda d: '{} {}, {}'.format(MON[int(d[5:7])], int(d[8:]), d[:4])
def rd(n):
    with open(P / n, encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
def ok(x, w):
    if not x: raise SystemExit('count: FAIL ' + w)
S, V, F, Q, Z = (rd(n) for n in ('tables/the_shares.tsv', 'tables/the_policy.tsv', 'tables/the_search.tsv', 'tables/quotations.tsv', 'sources.tsv')); R, L = ((P / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')); A = R + L; W = {z['source_id']: z['address'] for z in Z}; K = {x['id']: x for x in Q}; usd = lambda v: '${:,}'.format(v)
ok('PICTURE LINE' not in R and R.splitlines()[2].startswith('![') and R.splitlines()[2].endswith('](CARD__v2.png)'), 'the picture line')
pic = R.splitlines()[2]; ok('${:.1f} billion at the IPO price'.format(int(S[-1]['dollars']) / 1e9) in pic and 'the ${:.1f} billion that the same shares make at the price of June 2025'.format(int(S[0]['dollars']) / 1e9) in pic and 'in 2023 "We commit' in pic and 'in 2026 "we would' in pic and 'in July 2025, on people' in pic and 'of February 2026, "I take' in pic, 'the numbers of the picture line')
n = {x['shares'] for x in S}; ok(len(n) == 1, 'one number of shares'); n = int(n.pop()); ok('{:,} shares of Class A common stock held of record by Ms. Amodei'.format(n) in K['Q15']['words'], 'the shares against the prospectus')
for x in S:
    ok(int((D(x['dollars_a_share']) * n).quantize(D(1))) == int(x['dollars']), 'the sum of ' + x['when']); ok('| {}, {} | ${} | {} |'.format(x['when'], x['what'], x['dollars_a_share'], usd(int(x['dollars']))) in R, 'the row of ' + x['when'])
    ok(not x['quotation'] or '${} per share'.format(x['dollars_a_share']) in K[x['quotation']]['words'], 'the price of ' + x['when'])
ok([x['when'] for x in S] == ['June 2025', 'April 2026', 'November 2026'] and R.splitlines()[0].endswith('were worth ${:.1f} billion at the offering price'.format(int(S[-1]['dollars']) / 1e9)), 'the title'); ok(A.count('{:,}'.format(n)) == 4, 'the number of the shares on the page')
ok([v['version'] for v in V] == ['1.0', '2.2', '3.0', '3.4'] and V == sorted(V, key=lambda v: v['in_force_from']), 'the versions')
for v in V: ok('| {} | [{}]({}) |'.format(day(v['in_force_from']), v['version'], W[v['source_id']]) in R and (not v['quotation'] or K[v['quotation']]['source_id'] == v['source_id']), 'version ' + v['version'])
ok('We commit to pause' in K['Q19']['words'] and 'No promise to pause.' in R and 'in two cases' in V[2]['in_our_words'] and V[2]['in_our_words'] in R, 'the promise and what stands there now')
zero = [f['word'] for f in F if f['in_the_post'] == '0']; ok("These words are not in it: {}.".format(', '.join(zero)) in R and {'wife', 'shares', 'stock', 'Daniela', 'money'} <= set(zero), 'the words that are not there'); ok(next(f for f in F if f['word'] == 'equity')['in_the_post'] == '1' and 'does find "equity" once' in R, 'the control of the search'); ok(all(f['in_karnofskys_comments_below_it'] == '0' for f in F if f['word'] in zero + ['equity']), 'the comments')
w = [re.sub('[\u201c\u201d"]', "'", x['words']) for x in Q]
for t in re.findall(r'"([^"]+)"', A) + re.findall('\u201c(.+?)\u201d', A):
    u = re.sub('[\u201c\u201d"]', "'", t); ok(t in ('Pause', 'delay', 'equity', "You shouldn't trust them.", 'in line with employees of comparable experience who held similar roles', 'the problematic incentives we have') or any(u in y for y in w), 'a quotation that the table has not: ' + t[:60])
ok("You shouldn't trust them." in K['Q03']['words'], 'the title quotation'); b = re.sub('[\u201c\u201d"]', "'", A)
for x, y in zip(Q, w): ok(y in b, 'a quotation that is not used: ' + x['id']); ok(x['source_id'] in W, 'the source of ' + x['id'])
for z in Z: ok('](' + z['address'] + ')' in A and re.fullmatch('[0-9a-f]{64}', z['sha256_of_the_saved_file']), 'the address of ' + z['source_id'])
ok(R.startswith('# Holden Karnofsky of Anthropic on people who talk for AI companies: "You shouldn\'t trust them." His wife\'s shares of Anthropic were worth $'), 'the title in words'); ok([v['quotation'] for v in V] == ['Q19', 'Q21', '', 'Q23'], 'the quotations of the versions')
for t in ("[80,000 Hours, no. 226]", "**June 2025:**", "**April 2026:**", "names his wife and the equity", "recorded July 25 and 28, 2025, published October 30, 2025", "In July 2025 a podcast asked him", "In February 2026 Anthropic dropped the promise to pause", "He has worked at Anthropic since January 2025.", "$1,170.6 million in grants for AI ([counted on December 21, 2026]", "$653.4 million of it from 2025 and 2026", "as of September 30, 2026 ([page 299, note 3]", "after the split of September 2026, ten shares for one", "Both passages stand on page 292.", "pledged 80 percent of their shares", "(page 123)", "(page 293)", "(prospectus, page 256)", "By version 2.2 changes", "His post has 11,084 words.", "He wrote 6 of the 83 comments", "there on December 23, 2026", "beside his sale of April 2026", "**On the podcast, July 2025:**", "**In his own post, February 24, 2026:**"): ok(t in R, 'the words: ' + t)
for t in ("**No finding against him.**", "**The shares are his wife's.**", "**July 2025.**", "TIME writes that the board approved the new policy unanimously. How each director voted, or whether one stood aside, is not public.", "options on 179,500 shares and 761,700 stock units", "Daniela Amodei sold 3,378,378.", "are those of September 30, 2026.", "She sold some in June 2025 or soon after, in April 2026 and in the offering.", "when the offer of June 2025 began", "What versions 3.0 and 3.4 still commit to", "Version 1.0 has a promise", "on December 23, 2026"): ok(t in L, 'the words in LIMITS: ' + t)
for x in re.findall(r'\]\((?!http)([^)#]+)\)', A): ok(x == 'CARD.png' or x.startswith('../') or (P / x).exists(), 'link ' + x)
print('{:,} shares, {} at the offering price, {} quotations, {} words searched'.format(n, usd(int(S[-1]['dollars'])), len(Q), len(F))); print('count: PASS')
