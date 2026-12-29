"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER  (needs pdftotext)"""
import gzip, hashlib, html, re, subprocess, sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(O / 'build'))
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
ok(' '.join(draw_card.HEAD) == TITLE, 'the title on the card')
for x in (draw_card.SUB, draw_card.SAYS, draw_card.METR, draw_card.SOURCE):
    ok(x in AL, 'the card says it in other words: ' + x[:50])
card = ' '.join([*draw_card.HEAD, draw_card.SUB, draw_card.SAYS, draw_card.METR, draw_card.SOURCE, *(f'{r["percent"]}% {r["whose"]}' for r in SH)])
ok(len(card.split()) <= 80, 'more than 80 words on the card')

# the shares: the table, the card, and the sentence of the policy
P = {r['whose']: int(r['percent']) for r in SH}
said = next(z['words'] for z in Q if 'fiscal year ending' in z['words'])
m = re.search(r'(\d+)% of its revenue from the personal holdings of OpenAI employees and (\d+)% of its revenue from the personal holdings of Anthropic', said)
ok(m and (int(m[1]), int(m[2])) == (P['OpenAI employees'], P['Anthropic employees']), 'the shares and the sentence')
ok(P['everything else'] == 100 - P['OpenAI employees'] - P['Anthropic employees'], 'the rest')
ok([l[0] for l in draw_card.LABELS] == list(P), 'the labels on the card')

# the dollars, worked out again
D = {r['line']: int(r['dollars']) for r in RT}
total, gifts = D.pop('Total revenue'), D['Contributions and grants']
ok(sum(D.values()) == total, 'the lines of the return and their total')
staff = total * P['Anthropic employees'] / 100
ok(f'32% of the total is about ${staff / 1e6:.1f} million.' in T, 'the millions')
ok(f"it's about {100 * staff / gifts:.0f}% of the ${gifts:,}" in T, 'the share of the donations')
ok((total * .315) / gifts > .5, 'more than half, also when 32% was rounded up')
for r in RT:
    ok(f"| {r['line']} | ${int(r['dollars']):,} |" in T, 'a line of the return')

# the testers
ok(len(TE) == 16 and len({r['tester'] for r in TE}) == 16, 'sixteen testers')
ok([r['tester'] for r in TE if r['prints_their_share'].startswith('yes')] == ['Transluce'], 'who prints the share')
ok([r['tester'] for r in TE if r['gifts_from_staff_of_ai_companies'] == 'refuses them'] == ['METR'], 'who refuses')
ok(f'{len(TE) - 1} other testers' in draw_card.SAYS, 'the number of testers on the card')
for r in TE:
    ok(f"| [{r['tester']}]({AD[r['source_id']]}) | {r['gifts_from_staff_of_ai_companies']} | {r['prints_their_share']} |" in T, 'a tester: ' + r['tester'])
for r in RE:
    ok(f"| {r['day']} | [{r['report']}]({AD[r['source_id']]}) | {r['what_it_found']} |" in T, 'a report: ' + r['report'])

# quotations, sources, links, words
for z in Q:
    ok('"' + z['words'] + '"' in T, z['id'] + ' does not stand on the page')
for z in S:
    ok('(' + z['address'] + ')' in T, 'a source without a link: ' + z['source_id'])
    ok(re.fullmatch('[0-9a-f]{64}', z['sha256_of_the_saved_file']), 'hash of ' + z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)', T + LI):
    ok(a in AD.values() if a.startswith('http') else (O / a).exists(), 'address ' + a)
for x in ('Nothing here says so.', "The gifts are the employees' own money.", "The policy says \"personal holdings\" and doesn't explain the word.", 'Transluce prints no names'):
    ok(x in LI, 'a limit: ' + x)
ok('**It prints the number itself.**' in T and "That is our own math." in T, 'a sentence of fairness')
w = re.search(r'\bpayroll\b|\bbought\b|\bcoordinat|\bbribe|\bhid\b|\bpaid in\b|\bshell\b|\bfront for\b|/home/|/mnt/|\b(?:he|him|his|she|her|hers)\b', T + LI + AL, re.I)
ok(not w, 'a word that must not stand: ' + (w[0] if w else ''))

try:
    n = draw_card.difference(draw_card.draw())
    ok(n == 0, f'the card: {n} pixels differ')
    print(n, 'pixels of the card differ')
except (ValueError, OSError, KeyError) as x:
    ok(False, f'the card: {x}')

if '--papers' in sys.argv:
    fix = str.maketrans({'\u2019': "'", '\u2018': "'", '\u201c': '"', '\u201d': '"'})
    norm = lambda t: re.sub(r'[\W_]+', '', t.translate(fix)).lower()
    have = {hashlib.sha256(p.read_bytes()).hexdigest(): p for p in Path(sys.argv[sys.argv.index('--papers') + 1]).rglob('*') if p.is_file()}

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
        p = have.get(z['sha256_of_the_saved_file'])
        ok(p, 'no copy of ' + z['source_id'])
        X[z['source_id']] = read(p) if p else ''
    for z in Q:
        ok(norm(z['words']) in norm(X[z['source_id']]), z['id'] + ' is not in the copy of ' + z['source_id'])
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
    print(len(Q), 'quotations and', len(TE), 'testers looked up in', len(S), 'papers')

print(len(Q), 'quotations,', len(TE), 'testers,', len(RE), 'reports,', len(S), 'sources')
for x in F[:30]:
    print('FAULT', x)
print('count: FAIL' if F else 'count: PASS')
sys.exit(1 if F else 0)
