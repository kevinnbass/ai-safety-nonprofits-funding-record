"""Holds this page against its tables and the tax return.  python3 -IB build/count.py --check   (--web also asks the IRS page)"""
import html,re,sys,urllib.request
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q=rows('tables/quotations.tsv'); S=rows('sources.tsv'); RT=rows('tables/the_return_for_2025.tsv'); SV=rows('tables/seven_committees.tsv'); EP=rows('tables/every_payment.tsv')
RAW=(O/'README.md').read_text(); PIC='\n'.join(re.findall(r'^!\[.*$',RAW,re.M)); R=re.sub(r'^!\[.*$','',RAW,flags=re.M); X=(O/'LIMITS.md').read_text(); XML=(O/'data/public_first_action_990_ez_2025.xml').read_text()
def need(w,t=R,n=1):
    if t.count(w)!=n: bad(f'{t.count(w)} times and not {n}: {w[:90]}')
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,11)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,12)]: bad('ids of the sources or passages')
if [q['source_id'] for q in Q]!=['S1','S1','S2','S3','S4','S5','S7','S8','S8','S9','S10']: bad('a passage with another source')
if [q['who'] for q in Q]!=['IRS']*3+['Brad Carson','Reuters, on a spokesman of the group','Bloomberg','IRS']+['the court']*3+['Anthropic']: bad('who says a passage')
A={s['source_id']:s['address'] for s in S}; T={q['id']:q['words'] for q in Q}; P={q['id']:q['place'] for q in Q}
DAY={'S1':'December 5, 2026','S3':'December 7, 2026','S4':'August 20, 2026','S5':'September 24, 2026','S6':'November 17, 2026','S8':'September 30, 2025','S9':'October 28, 2024','S10':'July 21, 2026'}
HOST={'S1':'www.irs.gov','S2':'www.irs.gov','S3':'omny.fm','S4':'kfgo.com','S5':'www.bloomberglinea.com','S6':'apps.irs.gov','S7':'www.irs.gov','S8':'www.govinfo.gov','S9':'www.ca5.uscourts.gov','S10':'www.anthropic.com'}
for s in S:
    k=s['source_id']
    if DAY.get(k,'') not in s['what']: bad('the day of '+k)
    if '('+s['address']+')' not in R+X or not s['address'].startswith('https://'+HOST.get(k,'?')+'/'): bad('source without a link: '+k)
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+k)
if [P.get(k) for k in ('Q4','Q8','Q9','Q10')]!=['minute 4:48','page 6','page 53','page 7']: bad('a place')
for i,w in T.items():
    if w not in (X if i in ('Q9','Q10') else R): bad('a passage that the page does not have: '+i)
need(f"| [2026-08-20]({A.get('S4')}) | Reuters, on a spokesman of the group | \"{T.get('Q5')}\" |"); need(f"| [2026-12-07]({A.get('S3')}) | Brad Carson, who runs the group | \"{T.get('Q4')}\" |"); need(f"| [as of 2026-12-05]({A.get('S1')}) | the IRS | \"{T.get('Q2')}\" |")
need(f"[The IRS]({A.get('S1')}): \"{T.get('Q1')} {T.get('Q2')}\"")
# the tax return
if [(r['what'],r['dollars'],r['place'],r['field_in_the_file']) for r in RT]!=[('all income of 2025','150000','Part I, line 9','TotalRevenueAmt'),('all expenses of 2025','131053','Part I, line 17','TotalExpensesAmt'),('of that political expenditures','50000','Schedule C, Part I-A','PoliticalExpendituresAmt'),('its grant to Defending Our Values PAC, a super PAC','50000','Part I, line 10, and Schedule O','GrantsAndSimilarAmountsPaidAmt')]: bad('the table of the return')
for r in RT:
    if re.findall(f"<{r['field_in_the_file']}[^>]*>([^<]*)",XML)[:1]!=[r['dollars']]: bad('the return has another number: '+r['what'])
    need(f"| {r['what']} | ${int(r['dollars']):,} | {r['place']} |")
for w in ('<ReturnTs>2026-11-17','>2025-12-31</TaxPeriodEndDt>','PUBLIC FIRST ACTION','BRAD CARSON','Grantee DEFENDING OUR VALUES PAC','Cash Grant 50,000'):
    if w not in XML: bad('not in the return: '+w)
# the committees
c=lambda v:round(float(v)*100); G={}
for r in EP:
    G.setdefault(r['committee'],[]).append(r)
    if r['report'] not in r['address'] or not r['address'].startswith('https://docquery.fec.gov/'): bad('the address of a payment')
if len(EP)!=25 or len(SV)!=7 or {z['committee'] for z in SV}!=set(G): bad('the number of payments or committees')
for z in SV:
    g=G.get(z['committee'],[])
    if sum(c(r['dollars']) for r in g)!=c(z['dollars']) or min([r['day'] for r in g] or ['-'])!=z['first_payment'] or str(len(g))!=z['payments'] or {r['committee_id'] for r in g}!={z['committee_id']}: bad('the sum for '+z['committee'])
    need(f"| [{z['committee']}](https://www.fec.gov/data/committee/{z['committee_id']}/?cycle=2026) | {z['first_payment']} | ${round(float(z['dollars'])):,} |")
tot=sum(c(z['dollars']) for z in SV); own=sum(c(z['dollars']) for z in SV if z['its_own_super_pac']=='yes')
if [z['committee'] for z in SV if z['its_own_super_pac']=='yes']!=['Jobs and Democracy PAC','Defending Our Values PAC','Public First'] or (tot,own)!=(3038405267,2433405267): bad('the sum of all')
need(f'| **All seven** | | **${round(tot/100):,}** |'); need(f'${round(own/100):,} of it went to its own three super PACs.')
W=[w for w in T.values()]+[T.get('Q1','')+' '+T.get('Q2',''),'primary','We']
for x in re.findall(r'"([^"\n]+)"',R+'\n'+X):
    if not any(x.rstrip('.') in w for w in W): bad('a passage that is in no table: '+x[:80])
for w in ('# The IRS says that politics may not be the primary activity of a nonprofit like Public First Action. Its head says "We spent $83 million to help elect people", its spokesman said about half','is a 501(c)(4) nonprofit that wants rules for AI companies. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.','**It does not show that a rule was broken.**','**No number stands in it.**','page 6)','at 4:48 by the show\'s own transcript','It is the money of the nonprofit and its super PACs together.','have raised $83 million, according to the group.','A super PAC may spend all of its money on elections. The IRS rule is for the nonprofit alone.','It is the only one so far','filed on November 17, 2026 and signed by Brad Carson','The $50,000 of politics is that grant. So on its own return the group counts a gift to a super PAC as political.','through November 2026, with the $50,000 of 2025','made by Anthropic'): need(w)
for w in ('**It does not show that a rule was broken.** Nobody outside the group can say today','**The return for 2026 comes in 2027.**','likeliest harmless reading','The super PACs may spend everything on elections.','**Half and all are two statements of two people**','Nothing here says that either of them lied.','**Money raised is not money spent.**','is not the share that the rule asks about','**No percentage stands in the law.**','That is no rule.','**Two courts have shaken the rule, from two sides.**','page 53)','page 7)','That case was on health care.','**Lobbying is not politics here.**','**Nothing here says whose money paid for an ad.**','says nothing on whether it was late'): need(w,X)
WANT="![Half or all? Reuters on Public First Action's spokesman, August 20, 2026: About half of its funds go toward elections through two aligned PACs, he said. Under it Brad Carson, who runs the group, December 7, 2026: We spent $83 million to help elect people, the nonprofit and its super PACs together. Last the IRS on nonprofits like this one: Political activities may not be the organization's primary activities, however.](CARD.png)"
if PIC!=WANT or (PIC and (RAW.split('\n')[2]!=PIC or not PIC.endswith('](CARD.png)'))): bad('the picture line')
if '--web' in sys.argv:
    t=urllib.request.urlopen(urllib.request.Request(A['S1'],headers={'User-Agent':'Mozilla/5.0'}),timeout=50).read().decode('utf8','replace')
    t=re.sub(r' ([,.;:?!])',r'\1',re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t)).replace('\xad','').replace('’',"'").replace('\xa0',' ')))
    for k in ('Q1','Q2'):
        if T[k] not in t: bad('not on the IRS page today: '+k)
    print('asked the IRS')
print('\n'.join('WRONG '+f for f in F) if F else f'{len(Q)} passages, {len(S)} sources, {len(EP)} payments with ${tot/100:,.2f}'); print('count: FAIL' if F else 'count: PASS'); sys.exit(bool(F))
