"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources (needs pdftotext): python3 -IB build/count.py --papers FOLDER"""
import csv, hashlib, html, re, subprocess, sys, zipfile
from pathlib import Path
O = Path(__file__).resolve().parent.parent
F = []


def need(ok, what):
    if not ok:
        F.append(what)


def rows(n):
    return list(csv.DictReader((O/n).read_text(encoding='utf-8').splitlines(), delimiter='\t', quoting=csv.QUOTE_NONE))


five, twelve, lob, who, S = (rows(n) for n in ('tables/the_five_steps.tsv', 'tables/all_twelve_steps.tsv', 'tables/lobbying.tsv', 'tables/bodies_that_report_lobbying_on_the_law.tsv', 'sources.tsv'))
T, LIM, ALT = ((O/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
n = {k: sum(r['omidyar_network'] == k for r in twelve) for k in ('yes', 'no', 'open')}
print('steps', len(twelve), n)
need((len(twelve), n['yes'], n['no'], n['open'], len(five)) == (12, 5, 1, 6, 5), 'the count of the steps')
need(f"stands at **{n['yes']},** at **{n['no']}** it doesn't, and **{n['open']}** aren't settled" in T, 'the count on the page')
need([r['before_or_after_the_signing'] for r in five].count('after') == 3, 'three steps after the signing')
a, b = (sum(int(r['paid']) for r in lob if f in r['firm']) for f in ('Capitol', 'Rapier'))
print('lobbying', a, b, a+b)
need({r['source_id'] for r in lob} == {'S11'}, 'the source of the lobbying')
need((a, b) == (245000, 169971) and f'**${a+b:,}**' in T and f'Capitol Connection ${a:,}, Rapier Rocha ${b:,}' in T, 'the lobbying')
k = sum(r['sb_53_in_it'] == 'yes' for r in lob)
need((k, len(lob)) == (5, 12) and f'SB 53 stands in {k} of the {len(lob)} reports' in T, 'the reports with SB 53')
need(len({r['filer'] for r in who}) == len(who) == 52 and 'OMIDYAR NETWORK' in {r['filer'] for r in who} and '[52 bodies]' in T and [r['where_the_law_is_named'] for r in who].count('attachment') == 18 and '34 in the subject line and 18 only' in T, 'the 52 bodies')
for r in twelve:
    need(f"| {r['number']} | {r['step']} | {r['when']} | {r['who_stood_there']} | " in T and r['what_the_papers_say'] in T, 'step '+r['number'])
for r in five:
    need(r['words_whole'] in T and r['what'] in T, 'the words of '+r['step'])
    need(r['name'] in r['words_whole'] and r['words_before'] in r['words_whole'] and r['words_after'].replace('[...] ', '') in r['words_whole'], 'the card, '+r['step'])
    need((r['words_before']+' '+r['name']+' '+r['words_after']).strip() in ALT and r['date_on_the_card'] in ALT, 'ALT, '+r['step'])
for s in S:
    need(s['address'] in T, 'no link to '+s['source_id'])
A = {s['source_id']: s for s in S}
for r in twelve:
    need(all(x in A for x in r['source_ids'].split(',')), 'a source of step '+r['number'])
need('$110,000' in T and '49,992 shares for $1,499,985' in T, 'the grant or the stock')
if '--check' in sys.argv and (O/'MANIFEST.sha256').exists():
    M = [l.split('  ', 1) for l in (O/'MANIFEST.sha256').read_text().splitlines()]
    for h, p in M:
        need((O/p).exists() and hashlib.sha256((O/p).read_bytes()).hexdigest() == h, 'changed or missing: '+p)
    here = {str(p.relative_to(O)) for p in O.rglob('*') if p.is_file() and p.name != 'MANIFEST.sha256' and '__pycache__' not in p.parts}
    need(here == {p for h, p in M}, 'files and manifest differ')
if '--papers' in sys.argv:
    D = Path(sys.argv[sys.argv.index('--papers')+1])
    fix = str.maketrans({'\u2019': "'", '\u2018': "'", '\u201c': '"', '\u201d': '"', '\ufb01': 'fi', '\ufb02': 'fl'})
    norm = lambda t: re.sub(r'\s+', '', t.translate(fix)).lower()
    C = {}

    def text(i):
        if i not in C:
            p = D/A[i]['file']
            need(hashlib.sha256(p.read_bytes()).hexdigest() == A[i]['sha256_of_the_saved_file'], 'the copy of '+i)
            if p.suffix == '.pdf':
                t = subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, text=True).stdout
            elif p.suffix == '.docx':
                t = re.sub(r'<[^>]+>', ' ', zipfile.ZipFile(p).read('word/document.xml').decode())
            else:
                t = p.read_text(encoding='utf-8', errors='replace')
                if p.suffix == '.html':
                    t = re.sub(r'<[^>]+>', '', re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', t))
            C[i] = html.unescape(t)
        return C[i]
    has = lambda i, w: need(norm(w) in norm(text(i)), f'{i} has no: {w[:80]}')
    for r in five:
        has(r['source_id'], r['words_whole'])
    for i, w in (('S4', 'This work is supported by a grant from Omidyar Network.'), ('S1', 'recently purchased just under 50,000 shares of Anthropic stock that were made available for sale as part of FTX\'s bankruptcy proceedings.'), ('S1', 'Apr 1, 2024'), ('S3', 'Oct 9, 2025'), ('S4', 'Sep 17, 2026'), ('S5', '8/18/2025'), ('S5', 'PayPal and eBay'), ('S5', 'Mike Kubzansky'), ('S6', 'CCST launched the CCST Legislative Academy on AI in October 2025.'), ('S7', 'are formally employed by CCST and placed in their respective agencies'), ('S7', 'August 19, 2026'), ('S7', 'launched in June 2026'), ('S8', 'June 22, 2026'), ('S9', 'Omidyar Network supports SB 813'), ('S9', 'June 22, 2026'), ('S9', 'voluntary framework'),
                 ('S10', "we've invested in Anthropic to open a channel to have a conversation with them on their policies and their and their own growth issues. and then on the third side, we are also using our LLC status to actively lobby for bills that would put that into place."), ('S10', "None of our peer foundations could do that because they're 501c3s, and you're not allowed to lobby on specific legislation."), ('S10', 'help them push back against the growth at all costs pressure'), ('S10', 'we never made political contributions'), ('S10', 'groups like Tech Equity'), ('S2', 'Omidyar Network Services LLC, a subsidiary of Omidyar Network LLC, provided general and administrative support staff'), ('S11', 'Legislature re SB 1047'), ('S11', "Legislature, Governor's Office re SB 53"), ('S12', 'Approved by Governor September 29, 2025'), ('S12', 'report any critical safety incident'), ('S13', 'On June 17, the Working Group released their Final Report'), ('S16', 'Sep 8, 2025'), ('S17', 'Omidyar Network Fund LLC'), ('S17', '49,992'), ('S17', '$1,499,985'), ('S18', 'In September 2026, Governor Gavin Newsom signed SB 813 and AB 1405'), ('S19', 'Omidyar Network')):
        has(i, w)
    need('midyar' not in text('S20'), 'S20 names the donor')
    grants = lambda i, w: [int(x) for x in re.findall(r'<GrantOrContributionPurposeTxt>[^<]*'+w+r'[^<]*</GrantOrContributionPurposeTxt>\s*<Amt>(\d+)</Amt>', (D/A[i]['file']).read_text())]
    need(grants('S2', 'California Artificial Intelligence Survey') == [110000], 'the grant for the poll')
    need(grants('S15', 'Our Freedom Project') == [125000], 'the grant of 2023')
    need(re.search(r'Center for AI and Digital Policy</BusinessNameLine1Txt>.*?<Amt>150000</Amt>', (D/A['S15']['file']).read_text(), re.S) is not None, 'the grant to a supporter')
    t = text('S14')
    L = [l.strip() for l in t[t.index('SUPPORT: (Verified'):t.index('OPPOSITION: (Verified')].splitlines()[1:] if l.strip() and not re.match(r'\s*(SB 53|Page\s+\d+)\s*$', l)]
    need((len(L), sum('co-source' in x for x in L), 'Omidyar Network' in L) == (48, 3, True) and 'TechEquity Action' in L and 'Center for AI and Digital Policy' in L, 'the 48 supporters')
    B = {r['report']: (r['paid_in_the_quarter'], r['subject']+' '+r['attachment']) for r in csv.DictReader(text('S11').splitlines(), delimiter='\t', quoting=csv.QUOTE_NONE) if r['client'].upper() == 'OMIDYAR NETWORK' and r['from'] >= '2025-04-01'}
    need({r['report']: int(r['paid']) for r in lob} == {k: int(float(v[0])) for k, v in B.items()}, 'the lobbying in the register')
    for f in ('Capitol', 'Rapier'):
        need(any(f in r['firm'] and 'AB 1405' in B[r['report']][1].upper() and 'SB 813' in B[r['report']][1].upper() for r in lob), 'AB 1405 and SB 813, '+f)
    print(len(C), 'papers opened')
for x in F:
    print('FAULT', x)
print('count: FAIL' if F else 'count: PASS')
sys.exit(1 if F else 0)
