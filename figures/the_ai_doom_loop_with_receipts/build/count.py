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

# Recompute the longer ranking separately from the rendering code.
import evidence
E=draw_card.E
ok(evidence.ring()==(O/'tables'/evidence.RING).read_text(),'ring dates, dollars, sources or quotations')
CX=rows('context.tsv')
ok(len(CX)==4 and all(x['address'] in T and re.fullmatch('[a-f0-9]{64}',x['sha256']) for x in CX),'supplementary links')
ok(CX[0]['excerpt'] in T and CX[3]['excerpt'].split()[-2] in T,'March statement and Epoch disclosure')
ok(f'All {len(years[2025])+len(years[2026])} awards predate the IPO.' in T,'IPO timing in README')
ok(f'Only ${draw_card.overlap:,} of Tarbell’s ${tb:,}' in T,'overlap in README')
ok(tuple(int(draw_card.F[k]['dollars']) for k in ('earlier','recent','reporters','overlap'))==(early,late,tb,draw_card.overlap),'four independent totals')
ok(tb>2*draw_card.overlap,'most Tarbell money outside list')
ok([int(draw_card.F[k]['dollars']) for k in ('rank1','rank2')]==[v for _,v in best[:2]], 'ring versus top two')

ranked=rows(evidence.RANK)
ok(evidence.ranking()==(O/'tables'/evidence.RANK).read_text(), 'recipient rank, count, sum or record IDs')
ok([(r['who'],int(r['dollars'])) for r in ranked]==sorted(top.items(),key=lambda x:(-x[1],x[0])), 'all recipients')
ok(sum(int(r['dollars']) for r in ranked)==late, 'recipients must add to the two-year sum')
ok(sum(int(r['awards']) for r in ranked)==len(years[2025])+len(years[2026]), 'recipient count')
ok(max(r['day'] for r in AI)<ipo['day'], 'at least one award postdates the IPO')
ok(QU[16]['words'].endswith(f"${int(ST[1]['dollars'])/1e9:.1f} billion post-money valuation"), 'Series E value')
ok(QU[15]['words'].endswith(f"${int(ipo['dollars_a_share'])}.00"), 'IPO price')
ok(all(E['scope'] in r['label'].split('; ') for r in AI), 'award category')
ok(all(r['when'][:4] in draw_card.YR for r in [draw_card.TEST,draw_card.AV]), 'testing and advocacy years')
ok(all(r['who'] in T and f"${int(r['dollars']):,}" in T for r in ranked[:10]), 'ten largest in README')
tb_overlap=sum(int(r['dollars']) for r in TB if 'Navigating' in r['label'] and r['day'][:4] in ('2025','2026'))
ok(tb_overlap==draw_card.overlap and f'${tb_overlap:,}' in T, 'Tarbell overlap by year/category and by ID')
print('top ten',sum(int(r['dollars']) for r in ranked[:10]),'others',sum(int(r['dollars']) for r in ranked[10:]),'Tarbell in sum',tb_overlap)

ALT=norm((O/'ALT.txt').read_text(encoding='utf-8'))
ok(ALT in Y and norm(draw_card.FOOT) in ALT and draw_card.NONE in ALT, 'ALT and README limits')
ok(T.startswith('# '+E['title']+'\n'), 'title')
ok(draw_card.W==3000 and 3000<=draw_card.H<=3750, 'dimensions')
im=draw_card.draw()
draw_card.check_layout()
words=' '.join(draw_card.labels)
ok(len(draw_card.arcs)==4 and words.count(draw_card.NONE)==1, 'four arcs and one return label')
ok(draw_card.FUNDERS in words and draw_card.WHOIS in words and norm(draw_card.WHOIS) in ALT,'the funders and GV')
ok(draw_card.ASK in words and norm(draw_card.ASK) in ALT,'central question')
ok(draw_card.MARKED=='GV is itself a beneficiary of that wave (via Anthropic and a number of other investments)','marked words')
ok('“'+draw_card.Q['Q6']['words']+'”' in words and draw_card.ANSWER in ALT,'complete answer')
ok('“'+draw_card.FIRST+'”' in words and E['audit'] not in words,'one short Illinois quotation')
ok(all(t in words for t in draw_card.HEADINGS+[draw_card.FOOT,draw_card.OUTSIDE,draw_card.SUPPORT,draw_card.SUB]),'headings, scope and foot')
ok(all(t in words for t in [draw_card.BILLION,draw_card.TRILLION,draw_card.mil(early),draw_card.mil(late),draw_card.short(tb),draw_card.short(int(av[0]['dollars'])),draw_card.START]),'ring labels')
ok(all(draw_card.short(v) in words for _,v in best[:2]),'top two on ring')
ok(draw_card.money(tb_overlap) not in words and 'predate the IPO' not in words,'README-only detail')
print(len(words.split()),'words and numbers,',len(draw_card.arcs),'arrows, clearance checked')
ok(draw_card.money(sum(int(r['dollars']) for r in ranked[10:])) in words,'other recipients')
for r in ranked[:10]:
    ok(r['who'] in ALT and r['who'] in words and draw_card.money(int(r['dollars'])) in words, 'on-card rank '+r['rank'])
for r in draw_card.YEARS:
    ok(r['period'] in words and draw_card.money(int(r["dollars"])) in draw_card.labels and draw_card.money(int(r["dollars"])) in ALT, 'annual mark '+r['period'])
n=draw_card.difference(im)
ok(n==0, f'the card: {n} pixels differ')
for width in (390,1000):
    ok(draw_card.difference(draw_card.preview(im,width),f'preview{width}.png')==0, f'preview {width}')
print(n,'pixels of the card differ, previews checked, smallest type',min(x[2] for x in draw_card.bounds))
manifest=(O/'MANIFEST.sha256').read_text().splitlines()
expected={name:h for h,name in (row.split('  ',1) for row in manifest)}
paths={f.relative_to(O).as_posix() for f in O.rglob('*') if f.is_file() and f.name!='MANIFEST.sha256' and '__pycache__' not in f.parts}
ok(paths==set(expected),'manifest file list')
for name in sorted(paths):
    ok(hashlib.sha256((O/name).read_bytes()).hexdigest()==expected.get(name),'manifest mismatch '+name)

# quotations, sources, links
for z in QU:
    ok(norm(z['words']) in Y, z['id'] + ' does not stand on the page')
    ok(z['source_id'] in {s['source_id'] for s in SO}, z['id'] + ' has no source')
have_q = [norm(E['audit']), norm(E['credits']), norm(draw_card.ASK)] + [norm(r['excerpt']) for r in CX] + [norm(z['words']) for z in QU] + [norm(r['title']) for r in AI]  # an award's title stands in the list of awards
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
    have = {hashlib.sha256(p.read_bytes()).hexdigest(): p for p in (P/z['file'] for z in SO) if p.is_file()}
    G = {s['source_id']: have.get(s['sha256_of_the_saved_file']) for s in SO}
    for i, p in G.items():
        ok(p is not None, 'no copy of ' + i)
    if all(G.values()):
        R = {i: text_of(p.read_bytes()) for i, p in G.items()}
        for z in QU:
            ok(re.sub(r' ([.,])', r'\1', norm(z['words'])) in R[z['source_id']], z['id'] + ' is not in the copy of ' + z['source_id'])
        with G['S4'].open(encoding='utf-8', newline='') as f:
            raw = list(csv.DictReader(f, delimiter='\t'))
        original={x['record_id']:x for x in raw}
        ok(len(original)==len(raw), 'duplicate in the source')
        for entry in AI+TB:
            src=original[entry['record_id']]
            for k,v in [('day','award_date_utc'),('title','title'),('dollars','amount_usd'),('label','focus_area'),('address','grant_page_address'),('grantee','grantee')]:
                if k in entry:
                    ok(entry[k]==src[v], entry['record_id']+' '+k)
            ok(src['award_year']==src['award_date_utc'][:4],'award year in index')
        evidence_from_sources=evidence.excerpt({i:p.read_text(encoding='utf-8') for i,p in G.items()})
        ok((O/'tables'/evidence.PROOF).read_text()==evidence_from_sources,'card evidence vs. saved sources')
        ok(E['audit'] in R['S10'] and E['credits'] in R['S15'], 'full law and credits')
        ok('Prospectus dated '+draw_card.Q['Q16']['day'] in R['S1'], 'date of prospectus')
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
        ok('gross revenues in excess of $500,000,000 in the preceding calendar year' in R['S10'], 'Illinois revenue threshold')
        ok('shall not condition any payment' in R['S10'], 'independent audit fees')
        ok('supports journalism that helps society' in R['S6'], 'Tarbell mission')
        ok(all(original[x['record_id']]['grantee']==draw_card.F['reporters']['name'] for x in TB), 'Tarbell name')
        ok('Dustin Moskovitz' in R['S3'] and 'Series A' in R['S3'],'investor')
        print(len(QU), 'quotations looked up in', len(SO), 'papers, the sums made again')

for x in FAULTS[:30]:
    print('FAULT', x)
print('count: FAIL' if FAULTS else 'count: PASS')
sys.exit(1 if FAULTS else 0)
