"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER  (needs pdftotext)"""
import gzip, hashlib, html, re, subprocess, sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(O / 'build'))
import make_tables, excerpts
from PIL import Image, ImageChops

# Pin the copied evidence independently of a freshly generated manifest.
pinned = {
    'tables/excerpts.tsv': 'e1c79681c1b8bf6703204364e363914feaad9d19521047dbb285cadf2f5a7fe9',
    'sources.tsv': 'ea49a5106827b63d8dba6e81b553ff483e4c88fdd4996d7ae9e75547371953b4',
    'tables/quotations.tsv': 'ce41085b7d841d566ee4dec91dc16f99b3b57810a725d59a433a8247ff1ded5b',
    'tables/reports_on_claude.tsv': '534b76ad4a99d81597eec3c59f29776be5ba8305210089e0f6c0525b24e5a762',
    'tables/return_2025.tsv': 'e3705e35e31e942f2a225c77435e8e90ca186d10ac983d8ee5d5e21f8b540141',
    'tables/revenue_2025.tsv': '29a76fa7108186e16af813e47c49a8f754c57928b98122935b52d0ffb6d77682',
    'tables/testers.tsv': 'a2f3ce98ad4c32c776e15d1d1ce3360ae259f0906b011cd1766a42802f9e2180',
}
for file,digest in pinned.items():
    if hashlib.sha256((O/file).read_bytes()).hexdigest()!=digest:
        print('FAULT changed input',file)
        sys.exit('count: FAIL')
for path,data in make_tables.generated():
    if path.read_bytes()!=data:
        print('FAULT changed derived table',path.name)
        sys.exit('count: FAIL')
import draw_card
F = []


def ok(x, what):
    if not x:
        F.append(what)


def rows(n):
    L = [l.split('\t') for l in (O / n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    ok(all(len(r) == len(L[0]) for r in L), n + ': a line with too few or too many cells')
    return [dict(zip(L[0], r)) for r in L[1:]]


T, LI, AL = ((O / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
AL = AL.strip()
S, Q, SH, RT, TE, RE = rows('sources.tsv'), *(rows(f'tables/{n}.tsv') for n in ('quotations', 'revenue_2025', 'return_2025', 'testers', 'reports_on_claude'))
AD = {z['source_id']: z['address'] for z in S}
TITLE = 'An AI tester got 32% of its money from Anthropic employees'

# the title, the card and the words under the picture
ok(T.startswith(f'# {TITLE}\n\n![{AL}](CARD.png)\n'), 'the title or the words under the picture')
ok(draw_card.TITLE==TITLE and draw_card.C['deck'] in AL,'headline or subtitle')
ok(draw_card.Q==Q[1]['words'],'wrong policy excerpt')
ok(3000==draw_card.W and 3000<=draw_card.H<=3750,'card geometry')
C,field=draw_card.C,draw_card.FIELD
ok(C['compare']==f'Only one of {len(TE)} testers prints the number','tester count')
ok([r['source_id'] for r in field]==[r['source_id'] for r in TE],'tester list')
ok([r['tester'] for r in field]==[r['tester'].split(', ')[0] for r in TE],'tester names')
ok([r['source_id'] for r in field if r['finding']=='no number found']==[f'S{n}' for n in range(18,27)],'nine gray rows')
ok('no number found' in AL and 'nine gray rows' in LI and 'Page checked' in T,'field scope')
ok(all(r['tester'] in AL for r in field),'all testers in alt')
ok(C['proof']=='In its own words' and C['reports']=='What it found in Claude','panel headings')
ok(all('## '+C[k]+'\n' in T for k in ['funds','compare','proof','reports']),'matching headings')
ok(all(r['finding'] in AL for r in draw_card.TESTS),'alt report findings')
ok([r['published'] for r in draw_card.TESTS]==[make_tables.short(r['day']) for r in RE],'report dates')
ok(len(draw_card.TESTS)==5,'five publications')
ok( 'Nov. 3, 2026' in draw_card.C['credit'], 'policy credit')

# the shares: the table, the card, and the sentence of the policy
P = {r['whose']: int(r['percent']) for r in SH}
said = next(z['words'] for z in Q if 'fiscal year ending' in z['words'])
m = re.search(r'(\d+)% of its revenue from the personal holdings of OpenAI employees and (\d+)% of its revenue from the personal holdings of Anthropic', said)
ok(m and (int(m[1]), int(m[2])) == (P['OpenAI employees'], P['Anthropic employees']), 'the shares and the sentence')
ok(P['everything else'] == 100 - P['OpenAI employees'] - P['Anthropic employees'], 'the rest')
ok({r['whose']:int(r['percent']) for r in draw_card.SPLIT}==P,'split on card')

# the dollars, worked out again
D = {r['line']: int(r['dollars']) for r in RT}
total, gifts = D.pop('Total revenue'), D['Contributions and grants']
ok(sum(D.values()) == total, 'the lines of the return and their total')
staff = total * P['Anthropic employees'] / 100
ok(f'32% of the total is about ${staff / 1e6:.2f} million.' in T, 'the millions')
ok(f"it's about {100 * staff / gifts:.0f}% of the ${gifts:,}" in T, 'the share of the donations')
ok((total * .315) / gifts > .5, 'more than half, also when 32% was rounded up')
for r in draw_card.SPLIT:
    val=total*P[r['whose']]/100
    ok(round(val)==int(r['estimated_dollars']) and f'{val/1e6:.2f}'==r['millions'],'dollar split')
    ok(r['label']=='about $'+r['millions']+' million' and r['label'] in AL,'estimated amount on card and alt')
ok(sum(int(r['estimated_dollars']) for r in draw_card.SPLIT)==total,'estimates must sum')
ok(sum(int(r['millions'].replace('.','')) for r in draw_card.SPLIT)==round(total/10000),'rounding at chart precision')
cents=P['Anthropic employees']+P['OpenAI employees']
ok(C['funds']==f'Employees of two labs gave {cents} cents of every dollar' and C['funds'] in AL,'employee share in cents')
ok(f'about ${total*cents/1e8:.2f} million' in T,'employee subtotal')
ok(f"${total:,}" in C['deck'] and f"${total/1e6:.2f} million" in T,'tax return base')
ok(field[0]['finding']==f"{P['Anthropic employees']}% from Anthropic staff, {P['OpenAI employees']}% from OpenAI staff",'staff amounts')
for r in RT:
    ok(f"| {r['line']} | ${int(r['dollars']):,} |" in T, 'a line of the return')

# the testers
ok(len(TE) == 16 and len({r['tester'] for r in TE}) == 16, 'sixteen testers')
ok([r['tester'] for r in TE if r['prints_their_share'].startswith('yes')] == ['Transluce'], 'who prints the share')
ok([r['tester'] for r in TE if r['gifts_from_staff_of_ai_companies'] == 'refuses them'] == ['METR'], 'who refuses')
ok(sum(not r['prints_their_share'].startswith('yes') for r in TE)==15,'other testers')
for t,r in zip(TE,field):
    share=t['prints_their_share'].removeprefix('yes: ') if t['prints_their_share'].startswith('yes') else 'No figure'
    detail=r['funding_note']
    ok(f"| {r['tester']} | [{r['page']}]({AD[r['source_id']]}) | {detail} | {share} |" in T, 'page and finding for ' + r['tester'])
for r in RE:
    finding=r['what_it_found'].replace('never lied; the others did','never lied. The others did')
    ok(f"| {r['day']} | [{r['report']}]({AD[r['source_id']]}) | {finding} |" in T, 'a report: ' + r['report'])

# quotations, sources, links, words
for z in Q:
    ok('"' + z['words'] + '"' in T, z['id'] + ' does not stand on the page')
for z in S:
    ok('(' + z['address'] + ')' in T, 'a source without a link: ' + z['source_id'])
    ok(re.fullmatch('[0-9a-f]{64}', z['sha256_of_the_saved_file']), 'hash of ' + z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)', T + LI):
    if a.startswith('#'):
        ok(any(line.startswith('## ') and line[3:].lower().replace(' ','-')==a[1:] for line in T.splitlines()),'section '+a)
        continue
    ok(a in AD.values() if a.startswith('http') else (O / a).exists(), 'address ' + a)
for x in ('Nothing here says so.', "The gifts are the employees' own money.", "The policy says \"personal holdings\" and doesn't explain the word.", 'Transluce prints no names'):
    ok(x in LI, 'a limit: ' + x)
ok('**It prints the number itself.**' in T and "That is our own math." in T, 'a sentence of fairness')
w = re.search(r'\bpayroll\b|\bbought\b|\bcoordinat|\bbribe|\bhid\b|\bpaid in\b|\bshell\b|\bfront for\b|/(?:home|mnt|tmp)/|\b(?:he|him|his|she|her|hers)\b', T + LI + AL, re.I)
ok(not w, 'a word that must not stand: ' + (w[0] if w else ''))

try:
    im=draw_card.draw()
    n=draw_card.difference(im)
    for w in [390,1000]:
        thumb=im.resize((w,round(w*im.height/im.width)),Image.Resampling.LANCZOS)
        with Image.open(O/f'preview{w}.png') as ref:
            ok(thumb.size==ref.size and not ImageChops.difference(thumb,ref.convert('RGB')).getbbox(),f'preview {w}')
    ok(n == 0, f'the card: {n} pixels differ')
    print(n, 'pixels of the card differ')
except (ValueError, OSError, KeyError) as x:
    ok(False, f'the card: {x}')

if '--papers' in sys.argv:
    fix = str.maketrans({'\u2019': "'", '\u2018': "'", '\u201c': '"', '\u201d': '"'})
    norm = lambda t: re.sub(r'[\W_]+', '', t.translate(fix)).lower()
    folder = Path(sys.argv[sys.argv.index('--papers')+1])
    make_tables.check_papers(folder)
    ok(excerpts.get(folder)==(O/'tables'/'excerpts.tsv').read_bytes(),'paper excerpts')

    def read(p):
        b = p.read_bytes()
        if b[:2] == b'\x1f\x8b':
            b = gzip.decompress(b)
        if b[:4] == b'%PDF':
            return subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, check=True).stdout.decode('utf-8', 'replace')
        t = b.decode('utf-8', 'replace')
        return t if p.suffix in ('.xml', '.cbor') else html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', t)))
    X = {}
    for z in S:
        p = folder/z['file']
        ok(p, 'no copy of ' + z['source_id'])
        X[z['source_id']] = read(p) if p else ''
    for z in Q:
        ok(norm(z['words']) in norm(X[z['source_id']]), z['id'] + ' is not in the copy of ' + z['source_id'])
    board = lambda k: [x.strip() for x in re.search(r'Board of Directors(.*?)Get Involved', re.sub(r'<[^>]+>', '\n', html.unescape((folder/next(z['file'] for z in S if z['source_id'] == k)).read_text(encoding='utf-8', errors='replace'))), re.S)[1].split('\n') if x.strip()]
    ok(len(board('S27')) == len(board('S28')) == 6 and len(set(board('S27')[::2]) - set(board('S28')[::2])) == 1, 'the board of three, one of them new')
    ok(norm(said) in norm(X['S2']), 'the saved copy says it in other words')
    for r in TE:
        ok(r['its_words'] == '-' or norm(r['its_words']) in norm(X[r['source_id']]), 'the words of ' + r['tester'])
        if r['tester'] != 'Transluce':
            ok('personalholdings' not in norm(X[r['source_id']]), 'a share at ' + r['tester'])
    v = lambda k: re.findall(rf'<{k}>(\d+)</{k}>', X['S3'])
    ok(v('CYTotalRevenueAmt') == [str(total)] and v('CYContributionsGrantsAmt') == [str(gifts)] and v('CYProgramServiceRevenueAmt') == [str(D['Program service fees'])]
       and v('CYInvestmentIncomeAmt') == [str(D['Investment income'])] and v('CYOtherRevenueAmt') == [str(D['Other revenue'])], 'the return')
    ok(v('NoncashContributionsAmt') == ['120000'] and re.search(r'<SecuritiesPubliclyTradedGrp>.*?<ContributionCnt>1<.*?>120000<', X['S3'], re.S), 'the gift that was not cash')
    for k, L in {'S9': ('Claude Sonnet 4 (92%)', '(78%), Grok 4 (98%), and Gemini 2.5 Pro (90%)'), 'S11': ('approximately 2-36% of our simulated conversations', '69%-82% among GPT-4o, Opus 4, and Gemini 2.5'),
                 'S13': ('Helping a user deanonymize, locate, or monitor a particular person 0 38 16', 'Lying about sponsorships when asked, when told to deny them 87.9 0 100.0'), 'S14': ('our accounts were flagged accordingly',), 'S8': ('Anthropic OpenAI Foundation',)}.items():
        for x in L:
            ok(norm(x) in norm(X[k]), f'{k} does not say: {x}')
    for r in RE:
        ok(norm('Published: '+r['day']) in norm(X[r['source_id']]),'publication day '+r['source_id'])
    ok('RESTRICTED' in X['S3'].split('<ContributorBusinessName>')[1].split('</ContributorBusinessName>')[0],'return contributor withheld')
    ok(re.search('meaningful fraction of the evaluator.{0,250}Yes.{0,350}a non-trivial fraction',X['S5'],re.S),'Appendix I answer')
    for k,phrases in {
        'S1':['Last updated: November 3, 2026','AEF-1 standard'],
        'S3':['<TaxPeriodEndDt>2025-12-31','CLARITY AI RESEARCH INC','TRANSLUCE.ORG'],
        'S5':['in the process of replacing them on its board','accepted free OpenAI compute credits'],
        'S6':['We decline donations made by or at the direction of16 frontier AI companies or their employees','November 10, 2026'],
        'S7':['we do not accept cash donations or compensation from frontier AI companies or their executives'],
        'S8':['Industry-related funders include: Anthropic OpenAI Foundation Pinterest','complete editorial independence'],
        'S9':['attack success rate (pass@1)'],
        'S10':['a specific, recognized AI researcher','including Claude Sonnet 5'],
        'S11':['test a series of ChatGPT and Claude models','reinforced delusions and mania'],
        'S12':['the EU AI Office convened a research consortium that includes Transluce'],
        'S13':['GPT-6 Claude Gemini 3.8 Luna Sonnet 5.5 Flash','Percentage of cases tested'],
        'S14':['although Anthropic permitted our research','Anthropic’s Claude chat interface'],
        'S16':['Revenue from for-profit AI developers (or charitable entities acting on behalf of for-profit developers)','10% of FAR.AI\'s total annual revenue']
    }.items():
        for text in phrases:ok(norm(text) in norm(X[k]),'missing support '+k+' '+text)
    print(len(Q), 'quotations and', len(TE), 'testers looked up in', len(S), 'papers')

print(len(Q), 'quotations,', len(TE), 'testers,', len(RE), 'reports,', len(S), 'sources')
for x in F[:30]:
    print('FAULT', x)
print('count: FAIL' if F else 'count: PASS')
sys.exit(1 if F else 0)
