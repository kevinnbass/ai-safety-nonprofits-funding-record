"""Holds this page against its tables.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,T1,G,S=(rows(n) for n in ('tables/quotations.tsv','tables/the_steps.tsv','tables/the_money.tsv','sources.tsv')); R,L=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); A=R+L; K={s['source_id']:s for s in S}; V={q['id']:q for q in Q}
flat=lambda x:x.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"'); us=lambda x:f'${int(x):,}'
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
def table(first,want):
    if [l for l in R.split('\n') if re.match(first,l)]!=want: bad('the table that begins with '+(want or ['?'])[0][:40])
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,11)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,30)]: bad('ids of the sources or quotations')
if ' '.join(q['source_id']+(':'+q['page'] if q['page'] else '') for q in Q)!='S3 S1:36 S1:37 S1:37 S1:37 S1:37 S1:37 S1:38 S1:36 S1:36 S1:36 S1:40 S1:2 S2 S2 S2 S2 S2 S2 S2 S2 S2 S4 S4 S5 S5 S8 S9 S2': bad('a quotation with another source or page')
for q in Q: need('"'+q['words']+'"',L if q['id'] in ('Q9','Q10','Q11','Q12','Q13','Q19','Q20','Q21','Q22','Q29') else R)
if any(q['who']!='Space Governance Plan, "Thomas\'s takes"' for q in Q if q['id'] in ('Q16','Q17','Q18','Q29')) or V['Q15']['who']!='Space Governance Plan, "Mia\'s takes"': bad('who said it')
# the steps and the money
if [(t['step'],t['what'],t['quotation_id']) for t in T1]!=[('1','a vote is turned down','Q2'),('2','everybody gets a ticket','Q3'),('3','another 10 percent for the selfless','Q4'),('4','tickets are sold','Q5'),('5','the wealthy end up with more','Q6'),('6','the AIs keep order','Q7')] or any(t['page']!=V[t['quotation_id']]['page'] or t['source_id']!='S1' for t in T1): bad('the steps')
else: table(r'\| \d\. ',[f"| {t['step']}. {t['what']} | {t['page']} | \"{V[t['quotation_id']]['words']}\" |" for t in T1])
if [(g['list'],g['giver_in_the_row'],g['group'],g['dollars_recommended'],g['of_it_matching_pledge'],g['source_id'],g['purpose']) for g in G]!=[('2025','Jaan Tallinn','AI Futures Project','2035000','500000','S6','General support'),('2025','Jaan Tallinn','Forethought Research','103000','0','S6','General support'),('2026','Jaan Tallinn','AI Futures Project','1305000','0','S7','General support')]: bad('the money')
table(r'\| \[20\d\d\]',[f"| [{g['list']}]({K[g['source_id']]['address']}) | {g['giver_in_the_row']} | {g['group']} | {us(g['dollars_recommended'])} | {us(g['of_it_matching_pledge'])} |" for g in G])
for w in ('# Who gets the galaxies, in the plan of the people behind AI 2027: no vote, a lottery ticket for everybody, and the rich buy more. Its lead author cares about power "going to virtuous people"',"**It's a scenario, and the authors call this part speculation.** Nothing here says that Anthropic wants it, or that anybody has asked Congress for it.",'pages 36 to 40 of the PDF','It came out in July 2026.','which is made by Anthropic, and Anthropic comes up in this story',"The epilogue doesn't say who gives out the 10 percent.",'by Mia Taylor, Fin Moorhouse and Max Dalton of Forethought and Thomas Larsen of the AI Futures Project','It names three ways as the most promising','**Mia Taylor:** "For these reasons, my top choice','**Thomas Larsen,** on voting: "All voting systems','**Thomas Larsen,** on power: "I care a lot',"Larsen is the plan's lead author, by the group's own website",'For the last three months of 2023 it reported $98,000 for that',"The big donor isn't named there.","Tallinn led Anthropic's first funding round:",'([Anthropic, May 28, 2021]('): need(w)
for w in ('**A scenario, not a bill.**','**Everybody gets something.**','**"No vote" is only said of the stars.** This page says nothing about votes on Earth.','and then the countries agree on the lottery','In the paper a vote is still one of the three most promising ways',"**The paper isn't sure.**","for a technology that doesn't exist yet",'it would be unjust to force it on people',"is Thomas Larsen's own view, under his own name. It isn't a rule of the plan.","His example is sociopaths","not everybody should have to follow his morals","It isn't about the elections of today.",'**Nothing was hidden.**','**Recommended is not paid.**','Nothing here says that this money came out of shares of Anthropic, or that a giver had a say in the plan.','and not at what Larsen did there or until when','are not part of this page'): need(w,L)
for x in S:
    if '('+x['address']+')' not in A: bad('source without a link: '+x['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',x['sha256_of_the_saved_file']): bad('hash of '+x['source_id'])
for u in re.findall(r'\]\(([^)]+)\)',A):
    if u.startswith('http'):
        if u not in {x['address'] for x in S}: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
body='\n'.join(l for l in A.split('\n') if not l.startswith('![')); pool=[q['words'] for q in Q]+['Takes','No vote','society','Virtuous people']
for x in re.findall(r'"([^"\n]+)"',body):
    if not any(x.strip('., ') in w for w in pool): bad('words that are in no table: '+x[:80])
for x in re.findall(r'(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, 20\d\d',body):
    if x!='May 28, 2021': bad('date '+x)
if '--papers' in sys.argv:
    P=Path(sys.argv[sys.argv.index('--papers')+1]); by={hashlib.sha256(p.read_bytes()).hexdigest():p for p in P.rglob('*') if p.is_file()}; norm=lambda t:re.sub(r'[\s\u200b\u2060\u00ad]+','',re.sub(r'\u2010\s*','',flat(t))); n=0; C={}
    def text(i,page=''):
        if (i,page) in C: return C[i,page]
        p=by.get(K[i]['sha256_of_the_saved_file'])
        if not p: bad('no copy of '+i); return ''
        if p.suffix=='.pdf': a,b=(page.split('-')*2)[:2]; t=subprocess.run(['pdftotext','-f',a,'-l',b,str(p),'-'],capture_output=True,text=True).stdout
        else: t=html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style|sup)\b.*?</\1>','',p.read_bytes().decode('utf-8','replace'))))
        C[i,page]=t; return t
    for q in Q:
        if norm(q['words']) in norm(text(q['source_id'],q['page'])): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id']+' '+q['page'])
    print(n,'of',len(Q),'quotations found in the papers, those of the PDF on their own page')
    e=text('S1','36-40'); print(len(e.split()),'words on pages 36 to 40')
    if len(e.split())<2500 or len(re.findall('selfless',e))!=1 or len(re.findall(r'\baward',e))!=1: bad('the epilogue says more on the 10 percent')
    s=text('S2'); a,b,c=s.rfind('Mia\u2019s takes'),s.rfind('Thomas\u2019s takes'),len(s)
    for i,(x,y) in {'Q15':(a,b),'Q22':(a,b),'Q16':(b,c),'Q17':(b,c),'Q18':(b,c),'Q29':(b,c)}.items():
        if not 0<x<y or norm(V[i]['words']) not in norm(s[x:y]): bad(i+' stands under another name')
    if 'Mia Taylor (Forethought), Fin Moorhouse (Forethought), Max Dalton (Forethought), Thomas Larsen (AI Futures Project)' not in re.sub(r'\s+',' ',s): bad('the authors of the paper')
    x=re.sub(r'\s+',' ',text('S10').replace('\u200b',''))
    for w in ('Center for AI Policy, Inc.','2023','98,000.00','City Washington'):
        if w not in x: bad('the lobbying report: '+w)
    for g in G:
        p=by[K[g['source_id']]['sha256_of_the_saved_file']]; c=[re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',x))).strip() for x in re.findall(r'(?s)<div class="in-grid"><div>(.*?)</div></div>',p.read_text(encoding='utf-8'))]
        k=[i for i in range(1,len(c)-2) if c[i]==g['group'] and c[i+1].startswith('Main: ')]
        if len(k)!=1 or c[k[0]-1]!=g['giver_in_the_row'] or not (c[k[0]+2]+' ').startswith(us(g['dollars_recommended'])+' '): bad('the row of the fund: '+g['group']+' '+g['list'])
print(f'{len(T1)} steps, {len(G)} rows of money, {len(Q)} quotations, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
