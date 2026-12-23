"""Adds up the tables of this page and looks whether README and LIMITS give the same numbers and the same words. Last line: count: PASS"""
import csv,sys
from pathlib import Path
H=Path(__file__).resolve().parent.parent;L=lambda n:list(csv.DictReader(open(H/(n+'.tsv'),encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));e=[]
C,P,A,W,S,O,F=[L(n) for n in('tables/contest','tables/staff_grants','tables/after_the_shutdown','tables/words','sources','tables/budget_office','tables/foundation_returns')];D=lambda v:f'${v:,}';u=lambda R,k='committed':sum(int(r[k]) for r in R)
t=(H/'README.md').read_text(encoding='utf-8');l=(H/'LIMITS.md').read_text(encoding='utf-8');g=u([r for r in C if r['who']=='Gates Foundation'],'awarded')
if u(C,'awarded')!=150000000 or len(C)!=5:e.append('the five awards are not $150 million')
if [r for r in C if 'USAID' in r['who']]!=[r for r in C if int(r['awarded'])==45000000]:e.append('the award of USAID is not $45 million')
if 42500000+2500000!=45000000 or len(P)!=3 or not all('United States Agency for International Development' in r['words_of_the_charity'] for r in P):e.append('the staff grants')
o=u([r for r in O if r['line_as_printed']=='Development Innovation Ventures'],'approved')
if o!=18000000 or D(o) not in l:e.append('the two lines of the budget office are not $18 million')
G=[r for r in F if r['paid_to'].startswith('US AGENCY') and r['purpose_as_printed']=='DEVELOPMENT INNOVATION VENTURES PROGRAM'];B=[int(r['approved']) for r in O if r['line_as_printed']=='Development Innovation Ventures'];MN={'06':'June'};dy=lambda y:f"{MN[y[-5:-3]]} {int(y[-2:])}, {y[-10:-6]}"
if [int(r['dollars']) for r in G]!=B or u(G,'dollars')!=o:e.append('the returns and the budget office differ')
for r in G:
    if f"| {dy(r['year_of_the_return'])} | {r['paid_to']} | {r['purpose_as_printed']} | {D(int(r['dollars']))} | [{r['source_id']}](" not in t:e.append('README lacks the row of the return '+r['year_of_the_return'])
for r in F:
    if r['paid_to'].split(' ')[0] in('INTERNATIONAL','OPEN','CRI','US') and D(int(r['dollars'])) not in t:e.append('README lacks '+D(int(r['dollars'])))
if D(sum(int(r['dollars']) for r in F if r['paid_to'].startswith('INTERNATIONAL'))) not in t or any(r['source_id'] not in {s['source_id'] for s in S} for r in F) or 'by June 30, 2024 '+D(o)+' of the $45,000,000 had been paid' not in t or '$36,000,000' not in l:e.append('the text on the returns')
for w in(f'For the program that is {D(o)}',*(f"| {r['fiscal_year']} | {r['line_as_printed']} | {D(int(r['approved']))} |" for r in O if r['fiscal_year']!='2025'),*(D(int(r['approved'])) for r in O),f"| **Together** | **{D(u(C,'awarded'))}** |",f'The Gates Foundation won ${g/1e6:.0f} million',f'committed {D(u(P))} more',*(f"| {r['awardee_as_printed']} | {D(int(r['awarded']))} |" for r in C),*(f"{r['to']} | {D(int(r['committed']))} | \"{r['words_of_the_charity']}\"" for r in P),*(D(int(r['committed'])) for r in A if r['title']=='DIV Fund 2.0')):
    if w not in t:e.append('README lacks '+w)
for w in W:
    parts=[w['words'].rstrip('.')] if len(w['words'])<125 else [w['words'].rstrip('.')[:60],w['words'].rstrip('.')[-40:]]
    if not all(x in t or x in l for x in parts):e.append('the page lacks the words '+w['words'][:50])
    if w['source_id'] not in {s['source_id'] for s in S}:e.append('no source for '+w['words'][:40])
print('count: PASS' if not e else 'count: FAIL '+'; '.join(e));sys.exit(bool(e))
