#!/usr/bin/env python3
"""check.py [DIR]: every quotation of ELEMENTS and every number again out of its paper, by other means than draw.py. Ends 'check: PASS' or 'check: FAIL reason'."""
import csv, hashlib, html, json, re, sys
from pathlib import Path
R = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
def no(w): print('check: FAIL', w); sys.exit(1)
def text(p):
    s = (R/p).read_text(encoding='utf-8', errors='replace')
    if p.endswith('.html'): s = html.unescape(re.sub(r'<script.*?</script>|<style.*?</style>|<[^>]+>', ' ', s, flags=re.S))
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('\xa0', ' ')
    return re.sub(r'\s+', ' ', s)
rd = lambda n: list(csv.DictReader(open(R/n, encoding='utf-8', newline=''), delimiter='\t', quoting=csv.QUOTE_NONE))
C = {}; get = lambda p: C.setdefault(p, text(p)); n = 0
S = {r['id']: r for r in rd('tables/strings.tsv')}; M = rd('tables/money.tsv')
plain = lambda x: re.sub(r'\s+', ' ', x.replace('’', "'").replace('“', '"').replace('”', '"'))
for r in S.values():
    if r['exact words'].startswith('OURS'): continue
    P, Q = r['saved file'].split(', '), r['exact words'].split(' || ')
    for a, q in enumerate(Q):      # several quotations: the first stands in the first paper, the last in the last, each in one of them; a single one stands in all
        for p in (P if len(Q) == 1 else P[:1] if a == 0 else P[-1:] if a == len(Q)-1 else [next((p for p in P if plain(q) in get(p)), P[0])]):
            if plain(q) not in get(p): no(f'{r["id"]}: not in {p}: {q[:60]}')
            n += 1
    for q in re.findall('“([^”]+)”', r['on the picture']):      # what stands in quotation marks on the picture stands in the paper
        if plain(q).rstrip('.') not in get(r['saved file'].split(', ')[0]): no(f'{r["id"]}: quotation changed: {q}')
for r in M:
    t = get(r['saved file'])
    if plain(r['exact words']) not in t: no(f'{r["what"]}: words not in {r["saved file"]}')
    if r['group'] == 'lender' and r['what'] == '2022':      # first return less the refund of the return for 2024
        v = int(re.findall(r'h Total\. Add lines 1a-1f \.+ ([\d,]+)', get('papers/center_return_2022.html'))[0].replace(',', '')) - int(re.findall(r'partial refund of a 2022 grant in the amount of ([\d,]+)\.', t)[0].replace(',', ''))
        if v != int(r['high']): no(f'2022: first return less the refund is {v}')
    elif r['group'] == 'lender':
        v = re.findall(r'h Total\. Add lines 1a-1f \.+ ([\d,]+)', t)      # another line of the return: Part VIII, 1h
        if v[:1] != [f'{int(r["high"]):,}']: no(f'{r["what"]}: Part VIII has {v}')
    else:
        v = [int(x.replace(',', '')) for x in re.findall(r'(?:Salary|Salary Range):[* ]*\$([\d,]+)(?: - \$([\d,]+))?', t)[0] if x]
        if (min(v), max(v)) != (int(r['low']), int(r['high'])): no(f'{r["what"]}: pay is {v}')
    n += 1
new = get('papers/center_return_2024.xml').split('<GiftsGrantsContriRcvd170Grp>')[1].split('</GiftsGrantsContriRcvd170Grp>')[0]      # the newest return on all three years
if [int(x) for x in re.findall(r'>(\d+)<', new)] != [int(r['high']) for r in M if r['group'] == 'lender'] + [sum(int(r['high']) for r in M if r['group'] == 'lender')]: no('the return for 2024 has other gifts: '+new)
if 'after a refund of $5.26 million' not in S['f2']['on the picture']: no('the refund is not named')
tot = sum(int(r['high']) for r in M if r['group'] == 'lender')
if f'${tot/1e6:.2f} million' not in S['h1']['on the picture']: no(f'the sum is {tot}')
if sum(round(int(r['high'])/1e4) for r in M if r['group'] == 'lender') != round(tot/1e4): no('the rounded sums do not add up')
six = [p for p in ('michigan_lead_organizer', 'michigan_organizer', 'new_york_organizer', 'virginia_organizer') if 'Six-month contract' in get(f'papers/ad_{p}.html')]
if len(six) != 4 or 'Four of the jobs are six-month' not in S['f2']['on the picture']: no('six-month contracts')
if open(R/'papers/ad_dates.tsv').read().count('05/01/2026') != 4: no('days of the ads')
said = ' '.join(r['on the picture'] for r in S.values()).lower()
for w in ('irreplaceable', 'astroturf', 'secret', 'coordinat', 'moskovitz', 'tallinn', 'anthropic', 'bankman', 'bought', 'founder of the tea party', '@', 'only', 'nobody', '31.85', '6.66', 'the team splits', 'plans to repay'):
    if w in said: no('a word that must not stand there: '+w)
backers = r'moskovitz|open philanthropy|coefficient|tallinn|omidyar|center for ai safety|\bcais\b'
for p in ('papers/ad_director.txt', *[f'papers/ad_{k}.html' for k in ('michigan_lead_organizer', 'michigan_organizer', 'new_york_organizer', 'virginia_organizer')]):
    if re.search(backers, get(p), re.I): no('an ad names a backer: '+p)
if not re.search(backers, get('papers/transformer_20260813.txt'), re.I): no('control: the search for backers sees nothing')
E = rd('ELEMENTS.tsv'); have = {r['what stands on the picture'] for r in E}
if any(r['on the picture'] not in have for r in S.values()) or len(E) != len(S)+len(M)+2: no('ELEMENTS and tables differ')
print(n, 'passages and numbers found;', len(E), 'elements;', 'picture', hashlib.sha256((R/'out/2_PICTURE_1.png').read_bytes()).hexdigest()); print('check: PASS')
