"""Holds this page against its tables.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,json,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
B,V,Q,LI,WO=(rows('tables/'+n+'.tsv') for n in ('the_two_bills','the_votes','quotations','the_lines','the_shared_words')); S=rows('sources.tsv'); K={s['source_id']:s for s in S}; R,L=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); X=R+L
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
def table(start,want):
    n=len(want); Z=R.split('\n'); i=next((k for k,l in enumerate(Z) if l.startswith(start)),None)
    if i is None or Z[i+2:i+2+n]!=want or (i+2+n<len(Z) and Z[i+2+n].startswith('|')): bad('the table '+start)
table('| | [H.B. 438]',[f"| **{b['what']}** | {b['hb_438']} | {b['lines_438']} | {b['hb_286']} | {b['lines_286']} |" for b in B]); table('| Bill | Day |',[f"| {v['bill']} | {v['day']} | {v['where']} | {v['result']} |" for v in V])
table('| Bill | Laid over |',['| '+' | '.join([w['bill'],w['laid_over']]+[f'{int(w[k]):,}' if w[k].isdigit() else '?' for k in ('runs_of_five_words','the_same','longest_run')])+' |' for w in WO])
if [(w['bill'],w['laid_over'],w['source_ids']) for w in WO]!=[('H.B. 286','SB 53, the largest AI models','S1 S19'),('H.B. 438','SB 53, the largest AI models','S2 S19'),('H.B. 286','SB 243, companion chatbots','S1 S20'),('H.B. 438','SB 243, companion chatbots','S2 S20')]: bad('the rows of the shared words')
if [b['what'] for b in B]!=['Which chatbots','What the chatbot may not do with a child','What it has to tell a child',"The child's data",'What the company has to write down','What a catastrophe is','The highest fine for one violation']: bad('the rows of the two bills')
if [b['hb_286'] for b in B[1:4]]!=['nothing']*3 or [b['lines_286'] for b in B[1:4]]!=['-']*3 or B[5]['hb_438']!='-' if len(B)==7 else True: bad('nothing against something')
if [b['lines_438'] for b in B]!=['446 to 455','510 to 519','496 to 501','520 to 526','554 to 560','-','571 to 572'] or [b['lines_286'] for b in B]!=['94 to 98, 121 to 135, 180','-','-','-','145 to 148, 180 to 183','60 to 62','293 to 294']: bad('the line numbers')
if len(B)==7 and (B[6]['hb_438'],B[6]['hb_286'])!=('$2,500','$1,000,000 the first time, then $3,000,000'): bad('the fines')
if [(v['bill'],v['day'],v['result'],v['source_id']) for v in V]!=[('H.B. 286','2026-01-27','8 to 0, two absent','S4'),('H.B. 438','2026-02-12','8 to 1, one absent','S5'),('H.B. 438','2026-02-20','68 to 1, six absent','S5'),('H.B. 438','2026-03-02','5 to 1, two absent','S5'),('H.B. 438','2026-03-05','12 to 15, two absent','S5'),('H.B. 286','2026-03-06','no vote on the floor, struck','S4'),('H.B. 438','2026-03-06','struck','S5')]: bad('the votes')
if [(q['id'],q['source_id']) for q in Q]!=[(f'Q{i+1}',x) for i,x in enumerate('S1 S1 S1 S1 S2 S2 S6 S7 S7 S8 S9 S10 S11 S12 S13 S14 S15 S16 S17 S18 S1 S19 S21 S12 S13 S13'.split())] or [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,22)]: bad('ids of the quotations or sources')
for q in Q:
    if q['id'] not in ('Q2','Q4','Q5','Q6') and q['words'] not in X: bad(q['id']+' does not stand on the page')
num=[tuple(int(l[k]) if l[k].isdigit() else -1 for k in ('from_line','to_line','lines')) for l in LI]; tot={k:sum(n[2] for l,n in zip(LI,num) if l['only_on']==k) for k in ('catastrophes','children')}
if tot!={'catastrophes':95,'children':58} or len(LI)!=17 or any(b-a+1!=c or a<49 or b>435 for a,b,c in num) or any(x[1]>=y[0] for x,y in zip(num,num[1:])) or 435-49+1-95-58!=234: bad('the lines on catastrophes and on children')
for l in LI:
    if not re.search({'catastrophes':'catastroph|public safety plan|critical safety|danger to life','children':'child|minor|chatbots'}.get(l['only_on'],'(?!)'),l['what']): bad('what stands in lines '+l['from_line']+' to '+l['to_line'])
for w in ('# Utah had two AI bills in 2026. One said what a chatbot may not do with a child. The billboards were for the other one\n','Representative Doug Fiefia, a Republican, had two bills on AI',"The White House wrote against H.B. 286, and then a parents' group in Utah answered with billboards.",'**H.B. 286 had something for children, too.** The companies would have had to publish a plan for the protection of children and keep to it.','the Child First Policy Center, spoke for both bills. And the White House had written against one of them only.','Claude, which is made by Anthropic, read both bills and wrote this page. Anthropic is one of the companies that H.B. 286 was written for.','"Public safety plan for catastrophic risks" and "Child protection plan"','a chemical, biological, radiological, or nuclear weapon, by a cyberattack or a crime that an AI commits without a human watching','(lines 60 to 72)','there\'s more on catastrophes alone (95) than on children alone (58). Most of the bill, 234 lines of 387, is on both or on neither.','memo](','of February 12, 2026 on H.B. 286, all of it: ','said Governor Spencer Cox on the last night of the session','Mike Schultz, the Republican speaker of the House, on H.B. 286','And on H.B. 438: ','H.B. 438 was replaced twice, by its second and by its fifth version','was put in 15 minutes before the vote. It needed 15 of 29.','signed on September 29, 2025, four months before H.B. 286.','every run of five words in a row, from "Be it enacted" to the end.','H.B. 438 has none of them, its longest run is a stock phrase of lawyers.','Anthropic endorsed SB 53 on September 8, 2025','UT is Utah. The post names no bill in Utah. Shared words don\'t say who sent them: other states\' bills repeat SB 53 as well, and nobody from Anthropic stands in the [minutes]','So said Representative Fiefia of H.B. 286 before the committee on January 27, 2026','a group that campaigns for AI rules',"Fiefia sits in the state's Senate from 2027 on.","writes that Fiefia plans for the next session:"): need(w)
for w in ('The memo is one sentence and gives no reason beyond',"is the governor's word, and no paper of the White House says it.",'**That David Sacks wrote the memo.**','It spoke for both. It put up the billboards after the White House had written against H.B. 286','H.B. 286 has that word in its title, H.B. 438 doesn\'t.','wasn\'t read here','Axios wrote about them on February 26, 2026.','report incidents within 15 days','**That H.B. 438 would have caught every chatbot.**','passed on February 20, 2026','every three hours','**The lines were counted once more by another rule.**','**Who took the words from whom.**','nobody here has read every AI bill of that session in Utah','**Nobody was asked.**',"**Anthropic's part in Utah isn't known here.**",'names Utah in a post, and the post names no bill there.','No paper that we hold says that the company wrote or paid for either of these two.','Neither of the two would have covered the chat site'): need(w,L)
for s in S:
    if '('+s['address']+')' not in X: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for u in re.findall(r'\]\(([^)]+)\)',X):
    if u.startswith('http'):
        if u not in {s['address'] for s in S}: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
if '--papers' in sys.argv:
    P=Path(sys.argv[sys.argv.index('--papers')+1]); have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in P.rglob('*') if p.is_file()}; M={}; norm=lambda t:re.sub(r'[\s-]+','',t.replace('\\n',' ').replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"').replace('\u200b','').replace('\u2011','-')).lower()
    def file(i):
        p=have.get(K[i]['sha256_of_the_saved_file']) if i in K else None
        if not p: bad('no copy of '+i)
        return p
    def pdf(i):
        p=file(i); return subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,text=True).stdout if p else ''
    def lines(i):   # the bill by its own line numbers
        N={}
        for l in pdf(i).split('\n'):
            m=re.match(r'^\s{0,6}(\d{1,3}) {2,}(\S.*)$',l)
            if m: N.setdefault(int(m[1]),m[2].strip())
        return N
    LN={i:lines(i) for i in ('S1','S2','S3')}; span=lambda i,a,b:norm(' '.join(LN[i].get(k,'') for k in range(a,b+1)))
    def text(i):
        if i not in M:
            p=file(i)
            if i in LN: t=norm(' '.join(LN[i][k] for k in sorted(LN[i])))
            elif p is None: t=''
            elif p.suffix=='.pdf': t=norm(pdf(i))
            else: x=p.read_text(encoding='utf-8',errors='replace'); t=norm(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style)\b.*?</\1>','',x))))+norm(html.unescape(x))
            M[i]=t
        return M[i]
    n=0
    for q in Q:
        if norm(q['words']) in text(q['source_id']): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    print(n,'of',len(Q),'quotations found in the papers')
    def at(i,a,b,*ws):
        for w in ws:
            if norm(w) not in span(i,a,b): bad(f'{i}, lines {a} to {b}, does not have {w}')
    at('S1',60,62,'the death or serious bodily injury of more than 50 individuals','exceeding $1,000,000,000'); at('S1',64,72,'chemical, biological, radiological, or nuclear weapon','cyberattack','without meaningful human oversight','evading control'); at('S1',94,98,'at least 1,000,000 monthly active users'); at('S1',121,135,'10^26','annual revenue of at least $500,000,000'); at('S1',99,99,'"Covered risk" means a catastrophic risk or a child safety risk'); at('S1',145,148,'Public safety plan for catastrophic risks','comply with'); at('S1',180,183,'operates a covered chatbot','comply with','child protection plan'); at('S1',293,294,'$1,000,000','$3,000,000'); at('S1',1,1,'Transparency')
    at('S2',446,455,'simulates a relationship','prior interaction'); at('S2',496,501,'at least every hour','take a break','not interacting with a human'); at('S2',510,519,'harmful to minors','illegal substances','consume alcohol','tobacco','engage in sexual conduct','engage in self-harm','engage in illegal conduct'); at('S2',520,526,'targeted advertising','parent',"sell a user's personal data"); at('S2',554,560,'annually report'); at('S2',571,572,'up to $2,500'); at('S3',467,467,'every three hours'); at('S3',483,483,'reasonable and proportionate steps'); at('S3',498,498,'time limits')
    for l,(a,b,_) in zip(LI,num):
        t=span('S1',a,b); c,k=('catastroph' in t or 'publicsafetyplan' in t or 'criticalsafety' in t),('child' in t or 'minor' in t or 'chatbot' in t)
        if (c,k)!=((True,False) if l['only_on']=='catastrophes' else (False,True)): bad(f'lines {a} to {b} are not on {l["only_on"]} alone')
    W=lambda t:re.findall(r'[a-z0-9$]+',t.lower().replace('\u2019','').replace("'",'')); five=lambda w:[tuple(w[i:i+5]) for i in range(len(w)-4)]
    def utah(i):
        o=[m[1] for l in pdf(i).split('\n') for m in [re.match(r'^ *\d{1,3} {1,}(.*)$',l.replace('\f',''))] if m and not re.search(r'\d\d-\d\d \d\d:\d\d|H\.B\. \d+ *$',l)]; t='\n'.join(o); return five(W(t[t.find('Be it enacted'):]))
    def cal(i): p=file(i); t=p.read_text(encoding='utf-8') if p else ''; return set(five(W(t[t.find('do enact as follows'):])))
    for w in WO:
        a,b=w['source_ids'].split() if len(w['source_ids'].split())==2 else ('S1','S19'); H,D=utah(a),cal(b); n=r=0
        for x in H: r=r+1 if x in D else 0; n=max(n,r)
        if [w['runs_of_five_words'],w['the_same'],w['longest_run']]!=[str(len(H)),str(sum(x in D for x in H)),str(n+4)]: bad('the shared words of '+w['bill']+' and '+w['laid_over'])
    if 'anthropic' in text('S12'): bad('Anthropic in the minutes')
    if 'Transparency' in LN['S2'].get(1,''): bad('the title of H.B. 438')
    for i,k in (('S1',435),):
        if any(re.search(r'\bparent',LN[i].get(j,'')) for j in range(49,k+1)): bad('the word parent in H.B. 286')
    for i in ('S4','S5'):
        p=file(i)
        if not p: continue
        d=json.loads(p.read_text()); H=[(a['actionDate'][:10],a['actionDate'][11:16],a['description'],a['voteStr'] or '') for a in d['actionHistoryList']]
        for v in V:
            if v['source_id']!=i or ' to ' not in v['result']: continue
            y,no=re.match(r'(\d+) to (\d+)',v['result']).groups(); ab={'one':'1','two':'2','six':'6'}[re.search(r', (\w+) absent',v['result'])[1]]
            if not any(a==v['day'] and s==f'{y}-{no}-{ab}' for a,_,_,s in H): bad('vote not in the record: '+v['bill']+' '+v['day'])
        if i=='S5' and [(a,c) for a,_,c,_ in H if c in ('Senate Comm - Substitute Recommendation','Senate/ substituted')]!=[('2026-03-02','Senate Comm - Substitute Recommendation'),('2026-03-05','Senate/ substituted')]: bad('replaced twice')
        if i=='S5' and [(a,b) for a,b,c,_ in H if c in('Senate/ substituted','Senate/ failed') and a=='2026-03-05']!=[('2026-03-05','19:35'),('2026-03-05','19:50')]: bad('15 minutes')
        if i=='S4' and (any('passed' in c for _,_,c,_ in H) or ('2026-03-06','House/ strike enacting clause') not in [(a,c) for a,_,c,_ in H]): bad('H.B. 286 on the floor')
print(tot,len(B),'rows,',len(V),'votes,',len(Q),'quotations,',len(S),'sources')
for f in F: print('FAULT',f)
print('count: '+('FAIL' if F else 'PASS')); sys.exit(bool(F))
