"""Holds this page against its tables.  python3 -IB build/count.py --check
Counts again out of the tables, draws the card again, compares, and ends with "count: PASS"."""
import hashlib
import re
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(O / 'build'))
import compute
import draw_card
FIXED = {
    'CARD.png': '8c1bb61c92d4120f5c714257851fc166b299f7aa302b19951eb3c68de3a521d7',
    'ALT.txt': 'dfde0aeaef813b4ff3c9905dfbc1bbd3110c4892d6d538e3116d52eae1b0cb67',
    'LIMITS.md': 'c2b9c229d4f7cb5110be7862bf9d567d2eef20a05780d5dd6eba9f8e1976f8e4',
    'README.md': 'e40ed23759f140a967a82144607f0385f7432bbf767089c0f062b04af476f711',
    'sources.tsv': '86ca011293b66cc577bc48d21bf5d7549ae5f9f2f7824487a064356049c652b7',
    'build/draw_card.py': 'ba83dae514053eb97d927eeed52932814dcc516cdb54d32fa64f8d3991d2af70',
    'build/compute.py': 'cf79567be83ad409ba1fadf80add7c1127f257e088266b0813b73ce182a39b11',
    'build/requirements.txt': 'daa2f5551b1576335b6af9b067b957bbcc40c53e08c01447b4ebc19a0141db37',
    'tables/awards_on_public_lists.tsv': 'd72a1bddc82f4b8e7e3d28a50b32bf35284ca143bc8c91043776801de6ecc87f',
    'tables/beri_own_list_by_year.tsv': 'f099ab1b60af8b4b513debaa9278142e2a3ebc961cd41a17ad610b4889bbd0cf',
    'tables/groups.tsv': '8a24e727175dc4ba4180c0151f3a3b8c70fb8605739389b942eb172b41a996ab',
    'tables/named_by_the_groups.tsv': '6022c356f302272c62f57045d443758bae2af9db75d05279edcea5b5403771fd',
    'tables/payments.tsv': '970bb39e36e3ad23c593d3978debe4945cc06730d58ceba77850e2179d0688f6',
    'tables/results.tsv': '1d62b803a53ac9691af419209b0383eac1b32e569d2b753e74034e039bd5739f',
    'tables/returns.tsv': '44a6149fef16a4656628689af17cc56238660655a7c8471edbb4739fd2df6862',
}
F = []


def ok(x, what):
    if not x:
        F.append(what)


def read(n):
    return (O / n).read_text(encoding='utf-8')


def main():
    for n, x in FIXED.items():
        ok(hashlib.sha256((O / n).read_bytes()).hexdigest() == x, 'changed: ' + n)
    ok(sorted(p.name for p in (O / 'tables').iterdir()) == sorted(n[7:] for n in FIXED if n.startswith('tables/')), 'the list of tables')
    T, L, A = read('README.md'), read('LIMITS.md'), read('ALT.txt').strip()
    # the count again
    for n, f in compute.MADE.items():
        ok([list(r.values()) for r in compute.table(n)] == [[str(x) for x in r] for r in f()], 'made again: ' + n)
    ret, pay, aw = (compute.table(n + '.tsv') for n in ('returns', 'payments', 'awards_on_public_lists'))
    ok(len(ret) == 136 and len({r['ein'] for r in ret}) == len({r['group'] for r in ret}) == 47, '136 returns of 47 groups')
    ok(len({(r['ein'], r['period_end']) for r in ret}) == 136, 'a period twice')
    ok(sum(int(r['contributions']) - int(r['government_grants']) for r in ret) == 670565990, 'the whole')
    res = {(r['rule'], r['returns'][:3]): r for r in compute.table('results.tsv')}
    G = {r['group']: r for r in compute.table('groups.tsv')}
    for r in res.values():
        ok(int(r['giver_named']) + int(r['no_giver_named']) == int(r['took_in']), 'the two parts')
        ok(int(r['no_giver_named']) > 100 * 10**6, 'a rule')
        row = '| ' + ' | '.join([r['rule'], r['returns']] + ['$%s' % format(int(r[k]), ',') for k in ('took_in', 'giver_named', 'no_giver_named')] + [r['share']]) + ' |'
        ok(row in T, 'the page lacks a row: ' + row)
    # the title: just under 200 million by the rule that is easiest on the groups, more by the strict one
    ok(195 * 10**6 < int(res['careful', 'all']['no_giver_named']) < 200 * 10**6 < int(res['strict', 'all']['no_giver_named']), 'the title')
    ok(int(G['Machine Intelligence Research Institute']['no_giver_named']) == 15592829, 'the gift that the institute calls anonymous')
    for g in list(G)[:12]:
        r = G[g]
        ok('| ' + ' | '.join([g] + ['$%s' % format(int(r[k]), ',') for k in ('took_in', 'giver_named', 'no_giver_named')] + [r['share']]) + ' |' in T, 'the page lacks ' + g)
    ok('$%s' % format(int(G['METR']['no_giver_named_strict_rule']), ',') in T, 'METR by the strict rule')
    per = {}
    for r in ret:
        per.setdefault(r['group'], []).append((r['period_begin'], r['period_end']))
    sv = [r for r in pay if r['payer_ein'] == '205205488' and any(r['payer_period_begin'] <= b and r['payer_period_end'] >= a for a, b in per[r['group']])]
    ok('$%s to %d of the groups' % (format(sum(int(r['dollars']) for r in sv), ','), len({r['group'] for r in sv})) in T, 'the community foundation')
    ok(all(r['share'] in L for r in res.values() if r['returns'].startswith('returns')), 'the shares to 2024')
    # the card
    n, whole, named, none = draw_card.numbers()
    ok(named + none == whole and n == 47, 'the numbers of the card')
    for x in (whole, named, none):
        ok('$%d million' % round(x / 10**6) in A, 'the card and the words under it')
    title = ' '.join(draw_card.TITLE).replace('\u2019', "'")
    ok(T.split('\n')[0] == '# ' + title.rstrip('.') and title in A and T.split('\n')[2] == '![' + A + '](CARD.png)', 'the title or the words of the picture')
    d = draw_card.difference(draw_card.draw())
    ok(d == 0, f'the card: {d} pixels differ')
    print(d, 'pixels of the card differ')
    # sources and links
    rows = [x.split('\t') for x in read('sources.tsv').rstrip('\n').split('\n')]
    S = [dict(zip(rows[0], x)) for x in rows[1:]]
    ad = {s['address'] for s in S}
    ok(all(re.fullmatch('[0-9a-f]{64}', s['sha256_of_the_saved_file']) or s['file'] == '-' or s['sha256_of_the_saved_file'] == 'not opened there' for s in S), 'a hash')
    for r in ret + pay:
        ok(r['paper'] in ad, 'no source: ' + r['paper'])
    ok(all(r['paper'].startswith('https://') for r in aw), 'an award without an address')
    for a in re.findall(r'\]\(([^)\s]+)\)', T + L):
        ok(a in ad if a.startswith('http') else (O / a).exists(), 'address ' + a)
    # words that must not stand
    w = re.search(r'\bbought\b|\bcoordinat|\bhid\b|\bhide|\billegal|\bsecret|\badmit|\b(he|him|his|she|her|hers)\b', T + L + A, re.I)
    ok(not w, 'a word that must not stand: ' + (w[0] if w else ''))
    for p in O.rglob('*'):
        if p.suffix in ('.md', '.txt', '.tsv', '.py'):
            ok(not re.search('/' + r'(home|mnt|tmp)/', p.read_text(encoding='utf-8')), 'a path of a computer: ' + p.name)
    print(len(ret), 'returns,', len(pay), 'payments,', len(aw), 'awards,', len(S), 'sources')


if __name__ == '__main__':
    try:
        main()
    except (KeyError, ValueError, IndexError, TypeError, OSError) as x:
        F.append('a cell: ' + repr(x)[:120])
    for x in F[:30]:
        print('FAULT', x)
    print('count: FAIL' if F else 'count: PASS')
    sys.exit(1 if F else 0)
