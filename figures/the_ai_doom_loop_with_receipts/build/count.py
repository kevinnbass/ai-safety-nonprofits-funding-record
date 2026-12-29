"""Holds the page, the card and the tables against each other.
python3 -IB build/count.py --check                  counts again, draws the card again; the last line is "count: PASS"
python3 -IB build/count.py --check --papers FOLDER  also looks up every quotation and makes the sums again out of copies of the sources (known by SHA-256)"""
import csv
import hashlib
import html
import json
import re
import sys
from pathlib import Path
sys.dont_write_bytecode = True
O = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(O / 'build'))
import draw_card  # noqa: E402

FAULTS = []


def ok(test, what):
    if not test:
        FAULTS.append(what)


def norm(t):
    t = t.translate({0x2019: "'", 0x2018: "'", 0x201c: '"', 0x201d: '"', 0xa0: ' '})
    return re.sub(r'\s+', ' ', t).strip()


def text_of(b):
    t = b.decode('utf-8', 'replace')
    if t[:1] == '[':
        return norm(' '.join(p['text'] for p in json.loads(t)))
    if '<html' in t[:3000].lower() or '<!doctype' in t[:3000].lower() or '<div' in t[:20000].lower():
        t = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', t)
        t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    return re.sub(r' ([.,])', r'\1', norm(t))


rows = draw_card.table
T = (O / 'README.md').read_text(encoding='utf-8')
Y = norm(T)
AI, TB, BI, DA = rows('coefficient_ai_grants.tsv'), rows('coefficient_to_tarbell.tsv'), rows('secure_ai_project_bills.tsv'), rows('daffy_2025.tsv')
QU, CI, SO, ST, YE = rows('quotations.tsv'), rows('the_circle.tsv'), rows('../sources.tsv'), rows('anthropic_stock.tsv'), rows('awards_by_year.tsv')

# the sums, by a way of their own: by year first, then the years together
years = {}
for r in AI:
    years.setdefault(int(r['day'][:4]), []).append(int(r['dollars']))
span = {'2015 to 2020': (2015, 2020), '2021 to 2024': (2021, 2024), '2025 and 2026': (2025, 2026), 'all': (2015, 2026)}
span.update({str(y): (y, y) for y in range(2015, 2027)})
ok(len(YE) == 16 and {r['period'] for r in YE} == set(span) and sorted(years) == list(range(2015, 2027)), 'the years')
for r in YE:
    a, b = span[r['period']]
    v = [x for y in range(a, b + 1) for x in years[y]]
    ok((str(len(v)), str(sum(v))) == (r['awards'], r['dollars']), 'the awards of ' + r['period'])
    name = 'All' if r['period'] == 'all' else r['period']
    ok(f"| {name} | {len(v)} | ${sum(v):,} |" in Y.replace('**', ''), 'the row on the page: ' + name)
late = sum(years[2025]) + sum(years[2026])
early = sum(sum(v) for y, v in years.items() if y < 2025)
tb = sum(int(r['dollars']) for r in TB)
av = [r for r in AI if '(AVERI)' in r['grantee']]
states = {r['state'] for r in BI}
top = {}
for r in AI:
    if r['day'] >= '2025':
        k = 'Epoch AI' if r['grantee'].startswith('Epoch') else r['grantee']
        top[k] = top.get(k, 0) + int(r['dollars'])
best = sorted(top.items(), key=lambda x: -x[1])[:5]
ok([(r['who'], int(r['dollars'])) for r in rows('biggest_ai_awards_2025_2026.tsv')] == best and all(f'| {a} | ${b:,} |' in T for a, b in best), 'the five biggest')
extra = sum(int(r['dollars']) for r in TB if 'Navigating' not in r['label'])
ok(f'${extra:,}' in T, 'what comes on top')
law = [r for r in BI if r['became_law'] == 'yes']
print(len(AI), 'AI awards |', f'{late:,} in 2025 and 2026, {early:,} before |', len(TB), 'to Tarbell', tb, '|', len(BI), 'bills in', len(states), 'states,', len(law), 'law')
ok(late > early, 'more in two years than in all before')
ok(len({r['record_id'] for r in AI}) == len(AI) and len({r['record_id'] for r in TB}) == len(TB), 'an award stands twice')
ok(f'**${late / 1e6:.0f} million**' in T and f'${late:,} for AI in 2025 and 2026' in Y, 'the sum of 2025 and 2026')
ok(f'${tb:,}' in T and f'**${tb / 1e6:.0f} million**' in T and len(TB) == 4, 'the sum for Tarbell')
ok(len(av) == 1 and av[0]['dollars'] == '5000000' and av[0]['day'] == '2025-08-12' and f'"{av[0]["title"]}"' in Y, "AVERI's award")
WORD = {4: 'four', 10: 'ten'}
ok(f'{len(BI)} bills in {WORD.get(len(states))} states, {WORD.get(len(law))} of them law' in Y and any(r['state'] == 'Illinois' for r in law), 'the bills')
ok(DA[0]['dollars'] == DA[1]['dollars'] and f"${int(DA[0]['dollars']):,}" in T and f"by {DA[1]['givers']} givers" in T, "Daffy's two lines")
ipo = ST[2]
value = int(ipo['shares']) * int(ipo['dollars_a_share'])
ok(str(value) == ipo['dollars'] and f'${value:,}' in T and f"{int(ipo['shares']):,} shares" in T and f'**${value / 1e12:.1f} trillion**' in T, 'the value of the stock')
ok([r['arrow'] for r in CI] == ['1', '2', '3', '4', '5', '6'] and CI[5]['paper'] == 'none', 'the arrows')

# the card
S = draw_card.stops()
ALT = norm((O / 'ALT.txt').read_text(encoding='utf-8'))
CARD = [' '.join(draw_card.HEAD), ' '.join(draw_card.MIDDLE), draw_card.NONE, draw_card.FOOT] + [', '.join(x for x in v if x) for v in S.values()]
for c in CARD:
    ok(norm(c) in ALT, 'not in ALT.txt: ' + c)
ok(ALT in Y, 'ALT.txt is not the text of the picture')
ok(T.startswith('# ' + ' '.join(draw_card.HEAD) + '\n'), 'the title of the page')
ok(draw_card.words() <= 72, 'too many words on the card')
ok(draw_card.H <= 1.2 * draw_card.W, 'the card is too tall')
n = draw_card.difference(draw_card.draw())
ok(n == 0, f'the card: {n} pixels differ')
print(n, 'pixels of the card differ,', draw_card.words(), 'words on it')

# quotations, sources, links
for z in QU:
    ok(norm(z['words']) in Y, z['id'] + ' does not stand on the page')
    ok(z['source_id'] in {s['source_id'] for s in SO}, z['id'] + ' has no source')
have_q = [norm(z['words']) for z in QU] + [norm(r['title']) for r in AI]  # an award's title stands in the list of awards
for line in T.split('\n'):
    for w in re.findall(r'"([^"]*)"', norm(line)):  # pairs, one after the other
        ok(len(w) < 25 or any(w in h for h in have_q), 'a quotation without a row: ' + w[:60])
for s in SO:
    ok('(' + s['address'] + ')' in T, 'no link to ' + s['source_id'])
    ok(bool(re.fullmatch('[0-9a-f]{64}', s['sha256_of_the_saved_file'])), 'hash of ' + s['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)', T):
    if not a.startswith('http'):
        ok((O / a).exists(), 'no file ' + a)
for f in O.rglob('*'):
    if f.is_file() and f.suffix in ('.md', '.tsv', '.txt', '.py'):
        ok(not re.search('/' + 'home/|/' + 'mnt/', f.read_text(encoding='utf-8')), 'a path of a computer in ' + f.name)

if '--papers' in sys.argv:
    P = Path(sys.argv[sys.argv.index('--papers') + 1])
    have = {hashlib.sha256(p.read_bytes()).hexdigest(): p for p in P.iterdir() if p.is_file()}
    G = {s['source_id']: have.get(s['sha256_of_the_saved_file']) for s in SO}
    for i, p in G.items():
        ok(p is not None, 'no copy of ' + i)
    if all(G.values()):
        R = {i: text_of(p.read_bytes()) for i, p in G.items()}
        for z in QU:
            ok(re.sub(r' ([.,])', r'\1', norm(z['words'])) in R[z['source_id']], z['id'] + ' is not in the copy of ' + z['source_id'])
        with G['S4'].open(encoding='utf-8', newline='') as f:
            raw = list(csv.DictReader(f, delimiter='\t'))
        a = {x['record_id']: int(float(x['amount_usd'])) for x in raw if 'Navigating Transformative AI' in x['focus_area']}
        ok(a == {r['record_id']: int(r['dollars']) for r in AI}, 'the AI grants out of the list')
        b = {x['record_id']: int(float(x['amount_usd'])) for x in raw if x['grantee'].startswith('Tarbell')}
        ok(b == {r['record_id']: int(r['dollars']) for r in TB}, "Tarbell's grants out of the list")
        with G['S4'].open(encoding='utf-8', newline='') as f:
            two = [int(float(x['amount_usd'])) for x in csv.DictReader(f, delimiter='\t') if x['award_year'] in ('2025', '2026') and 'Navigating Transformative AI' in x['focus_area']]
        ok(sum(two) == late, 'the sum of 2025 and 2026 out of the list')
        ok(re.search(r'concurrent private placement 13,219,642,276 shares', R['S1']) is not None and ipo['shares'] == '13219642276', 'the shares out of the prospectus')
        ok('Coefficient Giving' in R['S15'] and 'takes effect in 2028' in R['S15'], "AVERI's funders and the law")
        x = G['S2'].read_text(encoding='utf-8')
        d = re.search(r'<Desc>Anthropic</Desc>\s*<BookValueAmt>(\d+)<', x)
        m = re.search(r'<SecuritiesCloselyHeldStockGrp>.*?<ContributionCnt>(\d+)<.*?<NoncashContributionsRptF990Amt>(\d+)<', x, re.S)
        ok(d and m and (d[1], m[2], m[1]) == (DA[0]['dollars'], DA[1]['dollars'], DA[1]['givers']), "Daffy's lines out of the return")
        ok('The number of contributors is shown' in x, 'what the 72 are')
        ok(re.search(r'Secure AI Project.{0,200}\$383,000.{0,60}\(\$520,000\)', R['S7']) is not None, "Tallinn's grant out of the list")
        for r in BI:
            ok(r['bill'] in R['S8'] and r['status_on_its_page_dec_28_2026'] in R['S8'], 'not on the page: ' + r['bill'])
        print(len(QU), 'quotations looked up in', len(SO), 'papers, the sums made again')

for x in FAULTS[:30]:
    print('FAULT', x)
print('count: FAIL' if FAULTS else 'count: PASS')
sys.exit(1 if FAULTS else 0)
