"""Holds this page against its tables.  python3 -IB build/count.py --check   (--web also asks lda.gov for the reports)"""
import json,re,sys,urllib.request
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q=rows('tables/quotations.tsv'); S=rows('sources.tsv'); LB=rows('tables/lobbying_reports.tsv'); AD=rows('tables/ads_for_two_members.tsv'); ST=rows('tables/one_member.tsv'); GR=rows('tables/the_two_groups.tsv')
RAW=(O/'README.md').read_text(); PIC='\n'.join(re.findall(r'^!\[.*$',RAW,re.M)); R=re.sub(r'^!\[.*$','',RAW,flags=re.M); X=(O/'LIMITS.md').read_text()
def need(w,t=R,n=1):
    if t.count(w)!=n: bad(f'{t.count(w)} times and not {n}: {w[:90]}')
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,20)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,36)]: bad('ids of the sources or passages')
A={s['source_id']:s['address'] for s in S}; T={q['id']:q['words'] for q in Q}; P={q['id']:q['place'] for q in Q}
for s in S:
    if '('+s['address']+')' not in R or s['address'].count('/')<3: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
SRC=['S1']*2+['S2']+['S1']*2+['S2']*2+['S1']+['S3']*2+['S4','S3']+['S5']*2+['S6']+['S7']*4+['S8']*2+['S9']+['S10']*2+['S11']*2+['S12','S13','S14']+['S15']*2+['S16','S17','S18','S19']
if [q['source_id'] for q in Q]!=SRC: bad('a passage with another source')
DAY={'S1':'2026-03-19','S2':'2026-03-19','S3':'2026-12-07','S4':'2026-12-07','S5':'2026-09-03','S6':'2025-11-20','S7':'2026-03-21','S8':'2026-12-23','S9':'2026-12-23','S10':'2026-10-09','S11':'2026-06-13','S12':'2026-02-12','S13':'2026-07-21','S14':'2024-04-17','S15':'2026-11-19','S16':'2026-12-16','S17':'2026-12-16','S18':'2026-12-16','S19':'2026-11-03'}
MON='January February March April May June July August September October November December'.split()
for q in Q:
    if DAY.get(q['source_id'])!=q['day']: bad('the day of '+q['id'])
for s in S:
    y,m,d=DAY.get(s['source_id'],'1-1-1').split('-')
    if f'{MON[int(m)-1]} {int(d)}, {y}' not in s['what']: bad('the day of '+s['source_id'])
CAR={1,2,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,30,31,34,35}
for i,q in enumerate(Q,1):
    if (q['who']=='Brad Carson')!=(i in CAR): bad('who says '+q['id'])
if [Q[i-1]['who'] for i in (3,20,22,23,25,27,32,33)]!=['Chuck Todd','Americans for Responsible Innovation','Public First Action','Inside Political Money','KSL and Deseret News','Anthropic','the office of Valerie Foushee','Americans for Responsible Innovation']: bad('who says a passage')
for i,w in T.items():
    if i!='Q21' and i!='Q35' and w.replace('"',"'") not in R.replace('"',"'"): bad('a passage that the page does not have: '+i)
for i,m,w in (('Q1','5:26','- **5:26, Brad Carson, on Americans for Responsible Innovation:** '),('Q3','6:30','- **6:30, Chuck Todd:** '),('Q4','6:54','- **6:54, Brad Carson:** '),('Q5','7:00','- **7:00, Brad Carson:** '),('Q7','7:15','- **7:15, Brad Carson:** '),('Q10','5:53','- **5:53, Brad Carson:** '),('Q11','5:58','- **5:58, Brad Carson:** '),('Q12','28:42','- **28:42, Brad Carson:** '),('Q14','2:59','- **2:59:** ')):
    need(w+'"'+T.get(i,'?')+'"')
    if P.get(i)!='minute '+m: bad('the minute of '+i)
for i,s,m in (('Q9','S3','5:07:** '),('Q13','S5','1:59:** '),('Q16','S7','5:47:** '),('Q18','S7','6:11:** '),('Q6','S1','7:02, Brad Carson:** ')):
    need('('+A.get(s,'?')+'), '+m+'"'+T.get(i,'?')+'"')
    if P.get(i)!='minute '+m.split(',')[0].split(':**')[0]: bad('the minute of '+i)
for i,s,m in (('Q17','S7','6:04'),('Q8','S1','10:11'),('Q19','S7','7:35'),('Q2','S1','5:41')):
    if P.get(i)!='minute '+m or not re.search(re.escape('"'+T.get(i,'?')+'"')+r' \(\['+r'[^\]]+\]\('+re.escape(A.get(s,'?'))+r'\), '+m+r'\)',R): bad('the minute of '+i)
# the reports
D=[int(z['dollars']) for z in LB]; YQ=[(z['year'],z['quarter']) for z in LB]
if YQ!=[(str(y),str(k)) for y in (2024,2025,2026) for k in (1,2,3,4)][:11] or len({z['address'] for z in LB})!=11 or [z['filed'] for z in LB]!=sorted(z['filed'] for z in LB) or any('Senate' not in z['lobbied'] or 'House of Representatives' not in z['lobbied'] for z in LB): bad('the lobbying reports')
Y={y:sum(int(z['dollars']) for z in LB if z['year']==y) for y in ('2024','2025','2026')}
for y,s in Y.items():
    c=[f"[${int(z['dollars']):,}]({z['address']})" for z in LB if z['year']==y]; c+=['']*(4-len(c)); need(f'| {y} | '+' | '.join(c)+f' | **${s:,}** |')
if sum(D)!=3920000: bad('the sum of the reports')
need(f'Together ${sum(D):,}. Every report has this sentence:'); need(f'${sum(D):,} for lobbying, 2024 to September 2026')
# the ads
for n,pac,c,s,k,a,b in (('Valerie Foushee','Jobs and Democracy PAC',6,1621658.36,1,'2026-02-20','2026-02-24'),('Celeste Maloy','Defending Our Values PAC',9,998739.00,3,'2026-05-28','2026-06-16')):
    z=[r for r in AD if r['candidate']==n]; d=sorted(r['day_shown'] for r in z)
    if len(z)!=c or {r['pac'] for r in z}!={pac} or round(sum(float(r['dollars']) for r in z),2)!=s or len({r['report'] for r in z})!=k or (d[0],d[-1])!=(a,b) or len({r['line'] for r in z})!=c or any(r['report'] not in r['address'] for r in z): bad('the ads for '+n)
if len(AD)!=15: bad('the number of ads')
WHO=['Valerie Foushee','Jobs and Democracy PAC','voters in North Carolina','Brad Carson','Valerie Foushee','Americans for Responsible Innovation','Brad Carson']
if [(z['day'],z['who']) for z in ST]!=list(zip(['2024-08-23','2026-02-20','2026-03-03','2026-11-03','2026-12-16','2026-12-16','2026-12-16'],WHO)) or [z['address'] for z in ST][3:]!=[A.get(k) for k in ('S19','S16','S17','S18')]: bad('one member, day by day')
for z in ST: need(f"| [{z['day']}]({z['address']}) | {z['who']} | {z['what']} |")
if len(GR)!=5: bad('the two groups')
for z in GR:
    need(f"| **{z['what']}** | {z['americans_for_responsible_innovation']} ["); need(f" | {z['public_first_action_and_its_super_pacs']} [")
W=[w.replace('"',"'").lower() for w in T.values()]+['no money from the tech sector at all','the ai incidents']
for x in re.findall(r'"([^"\n]+)"',R+'\n'+X):
    if x in ('found','founded','AARI','ARI','uh','um','Runs','mandate','pause this situation. crazy endeavor','pause this crazy endeavor'): continue
    if not any(x.rstrip('.').lower() in w for w in W): bad('a passage that is in no table: '+x[:80])
for w in ('# Brad Carson runs a group that lobbies Congress on AI. He also runs a super PAC network that backs "candidates who want to regulate this sector"','a former Democratic congressman from Oklahoma, is president of Americans for Responsible Innovation','Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.','one member of Congress who met both of them','| co-founder and president [','and leads one of its super PACs, Jobs and Democracy PAC. Chris Stewart leads another, Defending Our Values PAC','Anthropic, $40 million announced, and others','$26,297,917 for ads for and against 16 candidates, through November 23, 2026','[the page on the ads](../public_first_ads_16_candidates/)',"The minutes are those of the show's own transcript",'registered as a lobbying organization on April 17, 2024','All eleven name the Senate and the House.','those are not added here','**Brad Carson is not listed as a lobbyist** in any of the 42 filings','less than a minute later','the captions of the group\'s own video have "pause this crazy endeavor"',"is one of the three who lead the House Democrats' commission on AI",'six lines in one report](tables/ads_for_two_members.tsv), $1,621,658, all by Jobs and Democracy PAC, the one that Brad Carson leads himself. No filing says whose money paid for them.','has ten points and is no law yet','5,823 views by December 23','**She was on the subject before the ads.**','of August 23, 2024, and she brought it in again on January 20, 2026','paid $998,739 for ads and mailers for Celeste Maloy, a Republican from Utah, from May 28 to June 16, 2026','On November 19 she put out the plan for the SAFE AI Act with Sara Jacobs and Don Beyer','That super PAC is led by Chris Stewart.',"There are two versions, and this page doesn't decide between them.",'**He says it openly.**','made by Anthropic','listen from 6:28'): need(w)
for w in ('**Nothing here is against the law.**','One person may run a group that lobbies and a network of super PACs.','**No filing says whose money paid for an ad.**','says that its money cannot be used for elections. Nothing here says that it was.',"**Anthropic doesn't run either group.**",'Nothing here says that it gives to Americans for Responsible Innovation.','**An ad is not a vote.**','did anything because of the ads, that they had asked for them, or that the ads decided their primaries','**Nothing here says that Brad Carson or his groups wrote the AI Bill of Rights**','For the other two, Ted Lieu and Josh Gottheimer, the super PACs had no ads.','was said about the SAFE AI Act and not about the AI Bill of Rights','For the whole network that is his own word. One of the three super PACs is led by Chris Stewart, a Republican.','is his own count. It isn\'t checked here.','rounded to $10,000','has to be a global one, by Brad Carson','each heard by two machines','**Others may have put these two jobs side by side,** too.'): need(w,X)
WANT="![Brad Carson on the Chuck ToddCast of March 19, 2026: That super PAC network, of which Anthropic is a contributor, I actually run that as well. Under it two columns. The election: $1.6 million of ads for Rep. Valerie Foushee in February 2026 and Carson's post to her campaign on election night, Congratulations! The law: $3.9 million in lobbying since 2024 by Americans for Responsible Innovation and Carson's post of December 16, 2026 on the AI Bill of Rights, Excited to see this turned into law.](CARD.png)"
if PIC!=WANT or (PIC and (RAW.split('\n')[2]!=PIC or not PIC.endswith('](CARD.png)'))): bad('the picture line')
if '--web' in sys.argv:
    u=A['S14']+'&page_size=25'; j=json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0','Accept':'application/json'}),timeout=50).read())
    N=[r for r in j['results'] if r['registrant']['name']==r['client']['name'] and r['expenses']]; M={r['filing_document_url']:r for r in N}
    for z in LB:
        r=M.get(z['address'])
        if not r or int(float(r['expenses']))!=int(z['dollars']) or r['dt_posted'][:10]!=z['filed']: bad('lda.gov has another number for '+z['year']+' quarter '+z['quarter'])
    print('asked lda.gov,',len(N),'reports there')
print('\n'.join('WRONG '+f for f in F) if F else f'{len(Q)} passages, {len(S)} sources, {len(LB)} reports with ${sum(D):,}, {len(AD)} ads'); print('count: FAIL' if F else 'count: PASS'); sys.exit(bool(F))
