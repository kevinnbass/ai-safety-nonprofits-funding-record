"""Holds this page against its tables.  python3 -IB build/count.py --check"""
import hashlib, re, sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
O = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(O / 'build'))
import draw_card as c
F = []
TITLE = "AI safety's biggest donors gave politics $157 million. Republicans got $0."
fix = str.maketrans({'\u2019': "'", '\u2018': "'", '\u201c': '"', '\u201d': '"'})


def ok(x, what):
    if not x:
        F.append(what)


def main():
    page, limits, alt = ((O / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
    alt = alt.strip()
    lines, C = c.table('gifts.tsv'), c.table('committees.tsv')
    G = [r for r in lines if r['counted'] == 'yes']
    usd = lambda R: sum((Decimal(r['dollars']) for r in R), Decimal(0))
    d0 = lambda x: f'${x:,.0f}'
    ok(len(G) == 102 and len(C) == 36 and 'in 102 gifts and refunds to 36 committees' in page, 'the lines and the committees')
    twice = [r for r in lines if r['counted'].startswith('no: earmarked for FFPA')]
    ok(len(twice) == 1 and twice[0]['dollars'] == '1900000.00' and sum(r['committee_id'] == 'C00825703' and r['dollars'] == '1900000.00' for r in G) == 1 and 'We count it once' not in page and 'we count it once' in page, 'the gift that was handed on')
    ok(d0(usd(G)) == '$157,410,830' and usd(G) == usd(C) and 'they gave $157,410,830' in page, 'the sum')
    ok(all(re.search(r'MOSKOVITZ.*DUSTIN|TUNA, CARI', r['giver_as_filed']) for r in lines), 'a giver')
    ok(all('2013-01-01' <= r['day'] <= '2026-11-23' for r in lines), 'a day')
    by, y = defaultdict(Decimal), defaultdict(Decimal)
    for r in G:
        by[r['committee_id']] += Decimal(r['dollars'])
        y[r['election']] += Decimal(r['dollars'])
    ok(all(by[r['committee_id']] == Decimal(r['dollars']) for r in C), 'the sums of the committees')
    for e, v in y.items():
        ok(re.search(rf'\| {e}[^|]*\| {re.escape(d0(v))} \|', page), 'the table of elections ' + e)
    sides = {r['side'] for r in C}
    ok(sides == {'Democratic', 'not shown by ads'} and all(r['why'] for r in C), 'the sides')
    dem, rest = (usd([r for r in C if r['side'] == s]) for s in ('Democratic', 'not shown by ads'))
    ok(f'**{d0(dem)} of it went to the Democratic side**' in page and f'For the other {d0(rest)}, five PACs' in page and len([r for r in C if r['side'] == 'not shown by ads']) == 5, 'the two sides on the page')
    for i in ('C00669259', 'C00484642', 'C00625509'):
        ok(d0(by[i]) in page and f'https://www.fec.gov/data/committee/{i}/' in page, 'a sum on the page ' + i)
    for r in C:
        a, b, z = (int(r[k]) for k in ('ads_for_democrats', 'ads_against_republicans', 'ads_for_republicans'))
        ok(r['why'] != 'its own ad reports' or z * 100 < a + b, 'the ads of ' + r['committee'])
        ok(not z or d0(z) in page, 'ads for a Republican, not on the page: ' + r['committee'])
    ok(all(r['paper'].startswith(('https://docquery.fec.gov/', 'https://www.fec.gov/')) for r in lines + C), 'a row without the address of its paper')

    up, zero, one = c.numbers()
    ok((up, zero, one) == ('$157 million', '$0', '$106 million'), 'the numbers of the card')
    ok(' '.join(c.HEAD).format(up).translate(fix) == TITLE and page.startswith('# ' + TITLE + '\n') and f'![{alt}](CARD.png)' in page, 'the title or the picture line')
    for x in (TITLE, c.SUB.translate(fix), c.FOOT.translate(fix), c.SOURCES, 'Future Forward, ' + one, *(c.NAMES[r['committee_id']].translate(fix) + ' ' + d0(Decimal(r['dollars'])) for r in C), *(q.translate(fix) for _, q, _ in c.WORDS)):
        ok(x in alt, 'not in the words under the picture: ' + x[:50])
    ok(set(c.NAMES) == {r['committee_id'] for r in C} and [r['committee_id'] for r in C] == [r['committee_id'] for r in sorted(C, key=lambda r: -Decimal(r['dollars']))], 'a committee without its name on the card, or not in order')
    ok([(e, v) for e, v in c.years()] == sorted(y.items()) and sum(v for e, v in c.years() if e in ('2016', '2020', '2024')) * 5 > usd(G) * 4 * Decimal('0.99'), 'the elections on the card')
    gray = [r for r in C if r['side'] != 'Democratic']
    ok('5.3 million' in c.FOOT and round(usd(gray) / 10**6, 1) == Decimal('5.3'), 'the gray PACs')
    ok('$1.3 million' in c.FOOT and '102 gifts and refunds' in c.SUB, 'a number in the small print')
    for x in ('## Counted three ways', 'all 13,219 reports', 'largest donor by far', '[I\'m also one of the top dem donors.]'):
        ok(x in page, 'a sentence of fairness: ' + x)
    run = [r for r in C if r['committee'].endswith('FOR CONGRESS')]
    ok(len(run) == 7 and all(r['why'] == 'party at the FEC: DEM' for r in run) and '**Seven people who ran for Congress** are on the list, all seven of them Democrats' in page, 'the candidates')
    right = c.table('ai_grants_to_the_right.tsv')
    ok(len(right) == 3 and f"three grants, {d0(sum(int(r['dollars']) for r in right))}]" in page, 'the grants to the right')
    h, *L = [l.split('\t') for l in (O / 'sources.tsv').read_text(encoding='utf-8').rstrip('\n').split('\n')]
    ok(len(L) == 14 and all(re.fullmatch('[0-9a-f]{64}', x[5]) and x[2].startswith('https://') for x in L), 'the sources')
    for a in re.findall(r'\]\(([^)\s]+)\)', page + limits):
        ok(a.startswith('https://') or (O / a).exists(), 'no file ' + a)
    ok(not re.search(r'/(home|mnt|tmp)/', ''.join(p.read_text(encoding='utf-8') for p in O.rglob('*') if p.suffix in ('.md', '.txt', '.tsv'))), 'a path of a computer')
    ok(not re.search(r"\bbought\b|\bcoordinat|\billegal|\bhid\b|\bbribe", page + limits, re.I), 'a word that must not stand')
    man = [l.split('  ') for l in (O / 'MANIFEST.sha256').read_text().splitlines()]
    ok({n for _, n in man} == {str(p.relative_to(O)) for p in O.rglob('*') if p.is_file() and p.name != 'MANIFEST.sha256'}, 'the list of files')
    ok(all(hashlib.sha256((O / n).read_bytes()).hexdigest() == h for h, n in man), 'a changed file')
    n = c.difference(c.draw())
    ok(n == 0, f'the card: {n} pixels differ')
    print(len(G), 'gifts,', len(C), 'committees')


try:
    main()
except (KeyError, ValueError, IndexError, OSError) as x:
    F.append('a cell: ' + repr(x)[:120])
for x in F[:30]:
    print('FAULT', x)
print('count: FAIL' if F else 'count: PASS')
sys.exit(1 if F else 0)
