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
import evidence
from unittest.mock import patch
FIXED = {
    'ALT.txt': '177d82ae03ee5355a343e3da55d409f6045b2258aa338917170cc4893eced10d',
    'CARD.png': '5c93cfe5a1d6818d14648ef2fd763dc0febb2e95fa5d8fd0554c7927bd2ca850',
    'LIMITS.md': '985f33b3344b6c642e3b74eff8613de088320e372f4770d84e4ed2eaef4f3db4',
    'README.md': 'f8154336a2b8c5304b71191842e4c52735ce45ba11f6c3b0498891b19c71743f',
    'build/compute.py': 'cf79567be83ad409ba1fadf80add7c1127f257e088266b0813b73ce182a39b11',
    'build/draw_card.py': 'eec63816141fb30e4a3d6de27991bd0c4bc5086447c6081f557fbdd749247a90',
    'build/evidence.py': 'b615bfe07276a758b4b5d7d0dd9f92d3b49285ebc1ef62a53c93cd6d560b1db4',
    'build/fonts/inter-license.txt': '5b9321a4298cfeb6b34354164a1c3afc3db114569984c502b9b35d988fd58c57',
    'build/fonts/inter.woff2': '98b7ea567461651c00ba2b7f69a4e5d81f1dc64256b26e87cd2d8900eded670e',
    'build/fonts/newsreader-license.txt': 'fdfad38143ec470553cae82a1e45320bdd1b9ec70415d37bd0171051d8a4ded8',
    'build/fonts/newsreader.woff2': '6e99f8355a8f455c267fef573ffa999f7179ec95f37a7ec0e0d640a025aa0078',
    'build/requirements.txt': 'daa2f5551b1576335b6af9b067b957bbcc40c53e08c01447b4ebc19a0141db37',
    'papers/S129.txt': 'e0f41646321169e07af6c1412f6cc1bb0fd2ca1ebc90cd1d417c0f83c1ca364e',
    'papers/S250.txt': 'a443577ccd55ce7f23cdbd7f3c25fa658857eb2856fcba62e402204d3752920c',
    'papers/S250.xml': '81a8123c373ba8681879f54855b9ee1280cfa6c1acfa16596587d133705523b5',
    'papers/S339.txt': '87d2eabf1be3c73767e26078bfcb8d04cada82820cccf6c146ce060c05567c0e',
    'papers/S340.txt': 'd76d37d65202fb0d617fd1db0ce14f79548097181ef021d46da8156db4791f35',
    'papers/S343.txt': '372f65d51bf10288c1ef2d6cf5e965f5e102cfcc5ef38e22371e77ba5241d773',
    'papers/S344.txt': 'e6d885c0d44256053053eb28f32df5934bc403751eca0f0fbf2a5c00a2c4ba14',
    'papers/S345.txt': 'a15df754009db53087e6bad564d8645f49840732f68f10fc92be22aad4708a58',
    'preview1000.png': '6c71b0b7f1ff5c61d2b1e99f859a637c762aca6ac7f092da2c9abc856dac9943',
    'preview390.png': '93eb4543e7f9075dede0441fb584068adaa5fa5bfbadd09c034b55509281f894',
    'sources.tsv': 'fd75b3b578656e5bb43b2d13f3e755772cf22d5f986b80a59259a511d5bd7a19',
    'tables/awards_on_public_lists.tsv': 'd72a1bddc82f4b8e7e3d28a50b32bf35284ca143bc8c91043776801de6ecc87f',
    'tables/beri_own_list_by_year.tsv': 'f099ab1b60af8b4b513debaa9278142e2a3ebc961cd41a17ad610b4889bbd0cf',
    'tables/evidence.tsv': '64fd485bfafff83a01f618ecce02c5bbb56cfcd348451c285722688d962315b3',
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
    manifest = {r[66:]:r[:64] for r in read('MANIFEST.sha256').splitlines()}
    ok(manifest == dict(FIXED, **{'build/count.py':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}), 'manifest')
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
    per = {}
    for r in ret:
        per.setdefault(r['group'], []).append((r['period_begin'], r['period_end']))
    sv = [r for r in pay if r['payer_ein'] == '205205488' and any(r['payer_period_begin'] <= b and r['payer_period_end'] >= a for a, b in per[r['group']])]
    ok('$%s to %d of the groups' % (format(sum(int(r['dollars']) for r in sv), ','), len({r['group'] for r in sv})) in T, 'the community foundation')
    ok(all(r['share'] in L for r in res.values() if r['returns'].startswith('returns')), 'the shares to 2024')
    # the card
    n, whole, named, none = draw_card.numbers()
    ok(named + none == whole and n == 47, 'the numbers of the card')
    ok([list(row.values()) for row in compute.table('evidence.tsv')] == evidence.evidence(), 'grant and footnotes')
    ok(sum(int(r['contributions']) for r in ret)==671096228, 'gross contributions')
    ok(sum(int(r['government_grants']) for r in ret)==530238, 'government grants')
    ok(len(draw_card.G)==len(set(draw_card.short(g) for g in G))==n,'unique groups')
    ok(draw_card.G==sorted(G.values(), key=lambda r:-int(r['took_in'])), 'order')
    for key, expected in zip(('took_in','giver_named','no_giver_named'),(whole,named,none)):
        ok(sum(int(r[key]) for r in G.values())==expected, key+' total')
        ok(draw_card.usd(expected) in A and draw_card.usd(expected) in T, 'amount in text '+key)
    for r in G.values():
        ok(int(r['took_in'])==int(r['giver_named'])+int(r['no_giver_named']), 'sum for '+r['group'])
        ok(r['group'] in A and draw_card.usd(r['no_giver_named']) in A, 'full text '+r['group'])
    ok(A==draw_card.alt().strip(), 'full chart transcript')
    ok(draw_card.leader['group']==draw_card.p['group'], 'largest unnamed amount')
    ok(sorted(int(r['dollars']) for r in pay if r['group']=='Fathom' and r['kind']=='giver')==[49300,50000]
       and int(G['Fathom']['giver_named'])==99300, 'two grants')
    title=' '.join(draw_card.TITLE).replace('’', "'")
    ok(T.splitlines()[0]=='# '+title.rstrip('.') and A.replace('’',"'").startswith(title)
       and '](CARD.png)' in T and '](ALT.txt)' in T, 'title and links')
    old, new = draw_card.E['S129'],draw_card.E['S345']
    ok(old['group']==new['group'] and old['date']<new['date'], 'amended filing')
    base=compute.table
    def amended(name):
        rows=base(name)
        if name=='returns.tsv':
            row, = [r for r in rows if r['group']==old['group']]
            ok(row['contributions']==old['contributions'], 'original return')
            row['contributions']=new['contributions']
        return rows
    with patch.object(compute,'table',amended):
        alt=compute.results()
    ok(alt[0][3:6]==[whole+draw_card.extra,named+draw_card.extra,none] and
       alt[2][5]==int(res['strict','all']['no_giver_named'])+draw_card.extra,'amended split')
    ok(all(draw_card.usd(v) in T for v in alt[0][3:6]+[alt[2][5]]),'amended amounts in readme')
    card=draw_card.draw()
    ok(card.size==(3000,3750), 'dimensions')
    for w in draw_card.PREVIEWS:
        ok(draw_card.difference(draw_card.preview(card,w),f'preview{w}.png')==0, f'preview {w}')
    d = draw_card.difference(card)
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
    except (AssertionError, KeyError, ValueError, IndexError, TypeError, OSError) as x:
        F.append('a cell: ' + repr(x)[:120])
    for x in F[:30]:
        print('FAULT', x)
    print('count: FAIL' if F else 'count: PASS')
    sys.exit(1 if F else 0)
