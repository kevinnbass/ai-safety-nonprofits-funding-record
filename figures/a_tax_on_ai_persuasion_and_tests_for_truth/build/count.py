"""Holds this page against its tables.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,B,S=(rows(n) for n in ('tables/quotations.tsv','tables/the_ideas.tsv','sources.tsv')); R,L=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); A=R+L; K={s['source_id']:s for s in S}; V={q['id']:q for q in Q}
flat=lambda x:x.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,5)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,27)]: bad('ids of the sources or quotations')
if ' '.join(q['source_id']+(':'+q['page'] if q['page'] else '') for q in Q)!='S1:62 S1:62 S1:62 S1:61 S1:61 S1:61 S1:63 S2 S2 S2 S2 S2 S2 S2 S2 S3 S1:62 S1:2 S4 S1:62 S2 S2 S2 S2 S2 S2': bad('a quotation with another source or page')
for q in Q: need('"'+q['words']+'"',L if q['id'] in ('Q17','Q18','Q20') else R)
ideas=[('a tax','Q1'),('an agency with a target','Q2'),('an AI that answers every post','Q10'),('lie detectors for politicians','Q11'),('and for whom else','Q12'),('tests for truth before an AI may grow','Q8'),('the Constitution','Q14')]
where=lambda i:'page '+V[i]['page'] if V[i]['page'] else 'the paper'
if [(b['idea'],b['quotation_id']) for b in B]!=ideas or any(b['where']!=where(b['quotation_id']) or b['source_id']!=V[b['quotation_id']]['source_id'] for b in B): bad('the ideas')
elif [l for l in R.split('\n') if re.match(r'\| (a tax|an |lie det|and for|tests|the Const)',l)]!=[f"| {b['idea']} | {b['where']} | \"{V[b['quotation_id']]['words']}\" |" for b in B]: bad('the table of the ideas')
for w in ('# The plan of the people behind AI 2027 would tax AI that tries to persuade people, with an agency that keeps persuasion at a target level. The paper beside it wants the government to look at tests for truth before an AI may grow','It came out in July 2026.','by Eli Lifland, one of the plan\'s authors','**They want to protect people from being manipulated, by companies and by governments.** Good arguments are meant to stay free of the tax.','Nothing here says that anybody has asked Congress for any of it.','read by Claude, which is made by Anthropic. Claude is one of the AIs that such a tax and such tests would be about.','pages 61 to 63 with the side notes','as the second of six ideas','On December 24, 2026 [that page]','The sentence stands in a list near the end.',"The paper doesn't say which part of the Constitution."): need(w)
for w in ('**A plan, not a bill.**','their current best guess','**Only AI would be taxed.** Nothing here is about people who argue with each other.','is the post\'s plain word for "intuition/anecdotes"','are one of several things that the government would look at','goes against governments, too','is meant for politicians and other public figures. They could refuse an answer.',"in a list of ideas that aren't worked out. It names no amendment and no part.","isn't theirs, as far as this page knows",'may have been put there after the paper came out','is written in the first person'): need(w,L)
for x in S:
    if '('+x['address']+')' not in A: bad('source without a link: '+x['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',x['sha256_of_the_saved_file']): bad('hash of '+x['source_id'])
for u in re.findall(r'\]\(([^)]+)\)',A):
    if u.startswith('http'):
        if u not in {x['address'] for x in S}: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
body='\n'.join(l for l in A.split('\n') if not l.startswith('![')); own=[q['words'] for q in Q]
for w in sorted(own,key=len,reverse=True): body=body.replace('"'+w+'"','')
for x in re.findall(r'"([^"\n]+)"',body):
    if not any(x.strip('., ') in w for w in own+['AI for Epistemics','A feeling','We']): bad('words that are in no table: '+x[:80])
if '--papers' in sys.argv:
    P=Path(sys.argv[sys.argv.index('--papers')+1]); by={hashlib.sha256(p.read_bytes()).hexdigest():p for p in P.rglob('*') if p.is_file()}; norm=lambda t:re.sub(r'[\s\u200b\u2060\u00ad\u2010\-]+','',flat(t)); n=0; C={}
    def text(i,page=''):
        if (i,page) in C: return C[i,page]
        p=by.get(K[i]['sha256_of_the_saved_file'])
        if not p: bad('no copy of '+i); return ''
        if p.suffix=='.pdf': t=subprocess.run(['pdftotext','-f',page,'-l',page,str(p),'-'],capture_output=True,text=True).stdout
        else: t=html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style|sup)\b.*?</\1>','',p.read_bytes().decode('utf-8','replace'))))
        C[i,page]=t; return t
    for q in Q:
        if norm(q['words']) in norm(text(q['source_id'],q['page'])): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id']+' '+q['page'])
    print(n,'of',len(Q),'quotations found in the papers, those of the PDF on their own page')
    e=norm(text('S2')); a,b,c=(e.find(norm(V[i]['words'])) for i in ('Q13','Q14','Q15'))
    if not 0<a<b: bad('the list with the Constitution')
    if 'EliLifland' not in e or e.count('Constitution')!=1: bad('the paper says more on the Constitution')
    m=re.sub(r'\s+',' ',text('S1','63')); k=[m.find(f' {i}. ') for i in range(1,7)]
    if k!=sorted(k) or min(k)<0 or not k[1]<m.find('Create evaluations of AI')<k[2]: bad('the second of six ideas')
    w=norm(text('S3')); z=w.find(norm(V['Q16']['words'])); 
    if not 0<=z<200: bad('the line does not stand at the top of the wiki')
print(f'{len(B)} ideas, {len(Q)} quotations, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
