"""Holds the tables against each other and against this page.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(f):
    L=[l.split('\t') for l in (O/f).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(f+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
B,Y,W,Q,S=(rows(f) for f in ('tables/the_boards.tsv','tables/the_days.tsv','tables/the_two_laws.tsv','tables/quotations.tsv','sources.tsv')); R,L=((O/f).read_text(encoding='utf-8') for f in ('README.md','LIMITS.md')); K={s['source_id']:s for s in S}
flat=lambda x:x.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
G=['Seismic Foundation','Fathom','Halcyon Futures','AVERI']; P=['Max Henderson','Kellie Liket','Mike McCormick']
if [(b['person'],b['group']) for b in B]!=[(p,g) for p in P for g in G]: bad('three people and four groups')
yes={(b['person'],b['group']) for b in B if b['seat']=='yes'}
if any(b['seat'] not in ('yes','no') or (b['seat']=='no')!=(b['title']=='-') for b in B): bad('a seat is yes or no, and a no has no title')
if {(p,g) for p in P for g in G}-yes!={('Mike McCormick','Fathom'),('Kellie Liket','AVERI')}: bad('the two empty fields')
if [p for p in P if all((p,g) in yes for g in G[:3])]!=P[:2]: bad('who sat on all three boards')
if [b['years'] for b in B]!=['2025','2024 and 2025','2024','December 2026']*3 or [b['source_id'] for b in B]!=['S6','S4 S5','S3','S7']*3: bad('years and sources of the boards')
for p in P: need(f'| {p} | '+' | '.join(b['title'] if b['seat']=='yes' else 'no' for b in B if b['person']==p)+' |')
need('| Person | ['); need('The same two people sat on all three boards\n'); need("For 2024 the three were all of Halcyon Futures' directors, and for 2025 all of the Seismic Foundation's"); need('Both of them have other directors, too.')
M='January February March April May June July August September October November December'.split()
day=lambda d:f"{M[int(d[5:7])-1]} {int(d[8:])}, {d[:4]}" if len(d)>7 else f"{M[int(d[5:7])-1]} {d[:4]}"
if [y['day'] for y in Y]!=['2025-07','2026-07-06','2026-08-31','2026-09-09','2026-09-15','2026-09-25','2026-12-10']: bad('the seven days')
for y in Y: need(f"| [{day(y['day'])}]({K[y['source_id']]['address']}) | {y['what']} |" if y['source_id'] in K else 'XX')
c=lambda v:'' if v=='-' else f'"{v}"'
if len(W)!=5 or [w['california_source'] for w in W]!=['S10']*5 or [w['illinois_source'] for w in W]!=['S12']*5 or [w['california_words']=='-' for w in W]!=[False]*4+[True] or [w['illinois_words']=='-' for w in W]!=[False]*4+[True]: bad('five questions, two laws')
for w in W: need(f"| {w['question']} | {w['california']} | {c(w['california_words'])} | {w['illinois']} | {c(w['illinois_words'])} |")
if W and (W[-1]['california'],W[-1]['illinois'])!=('Not a word','Not a word'): bad('the last question')
if [q['source_id'] for q in Q]!='S1 S1 S1 S1 S1 S1 S1 S1 S1 S2 S9 S14 S14 S17 S16 S15 S18 S19 S8 S20 S21 S22 S10 S23 S22'.split() or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,26)]: bad('ids of the quotations')
for q in Q:
    if '"'+q['words'] not in R+L : bad(q['id']+' is not on the page')
for w in ('On September 25, 2026 Mike McCormick, who runs Halcyon,',"**It's all public, and McCormick says it openly.** The law in California is voluntary. No paper on this page says that the company asked for the law or that it wants to be such a checker for the state.",'made by Anthropic','it backed both laws, its models would be checked, and one of its founders was among the first investors of the company below','Eight days after the $40 million','from Ribbit Capital, First Harmonic and Terrain','By the law California has until January 1, 2028 to write its criteria for checkers, and by an order of the governor less time: ','pays up to $1,000,000, then up to $3,000,000','OpenAI and Anthropic backed the law in Illinois','since December 10, 2026 and warn parents about chatbots','It names no law and no company.',"It doesn't have a word on founders, either.",'not about checkers'): need(w)
for w in ('**Nobody broke a rule here, as far as is known.**',"**The law isn't written for one company.**",'A round like that takes months.','**AIUC is older than the law.**',"**Halcyon's stake isn't known.**","**Ben Mann's stake isn't known, either.**","Anthropic itself isn't named as an investor.",'**The boards are of different years.**',"**McCormick isn't on Fathom's board, and Liket isn't on AVERI's.**",'**The ads ask for rules for children.**','**Many want AI checked from outside.**','Among them Sam Altman, Dario Amodei and Elon Musk',"This page isn't against that.","**Claude read the talk and didn't hear it.**",'**Nobody was asked.**'): need(w,L)
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,24)]: bad('ids of the sources')
for x in S:
    if '('+x['address']+')' not in R+L: bad('source without a link: '+x['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',x['sha256_of_the_saved_file']): bad('hash of '+x['source_id'])
for u in re.findall(r'\]\(([^)]+)\)',R+L):
    if u.startswith('http'):
        if u not in {x['address'] for x in S}: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
if '--papers' in sys.argv:
    D=Path(sys.argv[sys.argv.index('--papers')+1]); by={hashlib.sha256(p.read_bytes()).hexdigest():p for p in D.rglob('*') if p.is_file()}; norm=lambda t:re.sub(r'\s+','',flat(t)); m=0
    def raw(i):
        p=by.get(K[i]['sha256_of_the_saved_file'])
        if not p: bad('no copy of '+i); return ''
        return p.read_bytes().decode('utf-8','replace')
    page=lambda i:norm(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style)\b.*?</\1>','',raw(i)))))
    il=re.sub(r'\n\s*\d{1,2}\s',' ',re.sub(r'SB0315 Enrolled\s*-\s*\d+\s*-\s*LRB104 06438 SPS 16474 b',' ',raw('S12'))); T={i:page(i) for i in K if i!='S12'}; T['S12']=norm(il)
    for q in Q:
        if norm(q['words']) in T[q['source_id']]: m+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    for w in W:
        for k in ('california','illinois'):
            v=w[k+'_words']
            if v!='-' and norm(v) not in T[w[k+'_source']]: bad(k+' does not have: '+v)
    for i in ('S10','S12','S23'):
        if not re.search('conflictsofinterest|otherinterestorrelationship',T[i]) or re.search('(?i)founder|investor' if i=='S23' else '(?i)founder|shareholder|investor',T[i]): bad('founders in the law '+i)
    N={'Max Henderson':r'MAX(?:IMILLIAN)? HENDERSON','Kellie Liket':'KELLIE LIKET','Mike McCormick':'MICHAEL MCCORMICK'}
    def seats(i): return {re.search('<PersonNm>([^<]*)',g)[1]:re.search('<TitleTxt>([^<]*)',g)[1] for g in re.findall(r'(?s)<Form990PartVIISectionAGrp>.*?</Form990PartVIISectionAGrp>',raw(i)) if 'IndividualTrusteeOrDirectorInd>X<' in g}
    for b in B:
        for i in b['source_id'].split():
            if i=='S7': there=norm({'Max Henderson':'Max is a board member at AVERI','Mike McCormick':'Mike is a board member at AVERI'}.get(b['person'],'Kellie Liket')) in T['S7']
            else: there=any(re.fullmatch(N[b['person']],n) for n in seats(i))
            if there!=(b['seat']=='yes'): bad(f"{b['person']} at {b['group']} in {i}")
    if len(seats('S3'))!=3 or len(seats('S6'))!=3 or len(seats('S4'))!=3 or len(seats('S5'))!=3: bad('the number of directors')
    for i,k in (('S3','2024-12-31'),('S4','2024-12-31'),('S5','2025-12-31'),('S6','2025-12-31')):
        if f'<TaxPeriodEndDt>{k}<' not in raw(i): bad('the year of '+i)
    for i,w in (('S2','href="https://aiuc.com/"'),('S9','sponsored by Fathom'),('S11','signed Senate Bill 813'),('S10','On or before January 1, 2028, the agency shall'),('S12','$1,000,000'),('S12','$3,000,000'),('S13','On July 6, 2026'),('S14','September 15, 2026'),('S14','led by Ribbit Capital, with participation from First Harmonic and Terrain'),('S15','raised $40 million'),('S16','$15 million seed round'),('S17','September 23, 2026'),('S18','Dec. 10, 2026'),('S20','backed by OpenAI and Anthropic'),('S1','Mike McCormick')):
        if (w not in raw(i)) if w.startswith('href') else (norm(w) not in T[i]): bad(i+' does not have: '+w)
    print(m,'of',len(Q),'quotations found in the papers')
print(f'{len(B)} seats, {len(Y)} days, {len(W)} questions to two laws, {len(Q)} quotations, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
