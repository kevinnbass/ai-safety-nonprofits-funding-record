"""Holds this page against its tables and counts the words in the captions again.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,json,re,subprocess,sys
from datetime import date
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,G,I,K=(rows('tables/'+n+'.tsv') for n in ('quotations','the_days','the_introductions','the_search')); S=rows('sources.tsv'); A={s['source_id']:s for s in S}; R,LI=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); X=R+LI; ad=lambda i:A[i]['address'] if i in A else '?'
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
def table(start,want):
    L=R.split('\n'); i=next((k for k,l in enumerate(L) if l.startswith(start)),-9)
    if L[i+2:i+3+len(want)]!=want+['']: bad('the table '+start)
M='x January February March April May June July August September October November December'.split(); day=lambda d:f'{M[int(d[5:7])]} {int(d[8:])}, {d[:4]}'; W=('anthropic','public_first','super_pac','twenty_million','claude'); T=('Anthropic','Public First','super PAC','20 million','Claude')
if any(not re.fullmatch(r'2026-\d\d-\d\d',g['day']) for g in G): bad('a day')
else:
    table('| Day | What |',[f"| [{day(g['day'])}]({ad(g['source_id'])}) | {g['what']} |" for g in G])
    if [(g['day'],g['source_id']) for g in G]!=[('2026-02-12','S5'),('2026-03-18','S1'),('2026-03-19','S7'),('2026-07-21','S6')] or (date.fromisoformat(G[1]['day'])-date.fromisoformat(G[0]['day'])).days!=34: bad('the days, or the 34 days')
table('| Witness | The chairman |',[f"| {i['witness']} | \"{i['the_chairmans_words']}\" |" for i in I]); table('| Record | Anthropic |',[f"| [{k['record']}]({ad(k['source_id'])}) | {' | '.join(k[w] for w in W)} |" for k in K])
if any(i['source_id']!='S1' for i in I) or [i['witness'] for i in I]!=['Daphne Keller','Nadine Farid Johnson','Matthew Bergman','Brad Carson'] or 'previously served as associate general counsel at Google' not in I[0]['the_chairmans_words'] or any(x in i['the_chairmans_words'] for i in I for x in ('Public First','Anthropic')): bad('the introductions')
if [k['source_id'] for k in K]!=['S1','S4','S3','S18'] or any(k['public_first']!='0' or k['super_pac']!='0' or k['twenty_million']!='0' for k in K) or [k['anthropic'] for k in K if k['source_id']!='S4']!=['1','0','1'] or [k['claude'] for k in K if k['source_id']!='S4']!=['1','1','2']: bad('the search')
count=lambda t:[str(len(re.findall(re.escape(x),re.sub(r'\s+',' ',t),re.I))) for x in T]
C=(O/'data/captions.txt').read_text(encoding='utf-8')
if len(C.split())<15000 or not re.search(r'CARSON',C) or [count(C)]!=[[k[w] for w in W] for k in K if k['source_id']=='S4'] or hashlib.sha256((O/'data/captions.txt').read_bytes()).hexdigest()!=A.get('S4',{}).get('sha256_of_the_saved_file'): bad('the captions')
if [(q['id'],q['source_id']) for q in Q]!=[(f'Q{i+1}',x) for i,x in enumerate('S1 S7 S11 S1 S1 S1 S1 S3 S10 S9 S12 S5 S1 S13'.split())] or [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,19)]: bad('ids of the quotations or sources')
for q in Q[:4]+Q[10:14]:
    if q['words'] not in R: bad(q['id']+' does not stand on the page')
for w in ('# On March 18, 2026 Brad Carson told senators that Anthropic is "an incredible AI lab". 34 days before, Anthropic had announced $20 million for a group that Carson runs, and nobody at the hearing said so\n','Anthropic announced $20 million for Public First Action on [February 12, 2026]','and another $20 million on [July 21]','has Carson as its president.','The senator didn\'t name the company.','**It does not show that Carson broke a rule.**','Claude, which is made by Anthropic, read the hearing and wrote this page.',"They didn't hear about Public First Action or Anthropic's money.",'was recorded around the primary in Illinois','**No.** The [rules of the Senate]',"They don't ask about ties or money.",'The House asks for the office and not for the givers.','he spoke against the AI companies, and he named Anthropic\'s Claude','Anthropic\'s gift was public.','a hearing of almost two hours','Public First, super PAC and Anthropic stand in none of them.','on the first page of [the written testimony]','One of the three parts of his written testimony is on that.','**He wanted that before the money came.** On September 29, 2025 he wrote','Two other witnesses criticized'): need(w)
for w in ('**That Carson broke a rule.**','nothing here says that Carson said anything false.','and not why.','He had the same view in September 2025, before Public First Action existed.','letter of invitation isn\'t public','Nothing here says that Anthropic knew of the question','It was announced for Public First Action.','has $0 of pay for him','**Answers for the record.**',"This page isn't about that.",'is by Tech Policy Press and not official','run from February 12 to March 18, 2026','No filing says that'): need(w,LI)
for s in S:
    if '('+s['address']+')' not in X and s['source_id']!='S4': bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for u in re.findall(r'\]\(([^)\s]+)\)',X):
    if u.startswith('http'):
        if u not in {s['address'] for s in S}: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
norm=lambda t:re.sub(r'\s+','',t.replace('\\n',' ').replace('\\r',' ').replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"').replace('\u00a0',' ')).lower()
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; Z={}
    def plain(i):
        p=have.get(A[i]['sha256_of_the_saved_file']) if i in A else None
        if not p: bad('no copy of '+i); return ''
        if p.suffix=='.pdf': return subprocess.run(['pdftotext',str(p),'-'],capture_output=True,text=True).stdout
        x=p.read_text(encoding='utf-8',errors='replace')
        if i=='S7': return ' '.join(w['text'] for s in json.loads(x)['segments'] for w in s['words'])
        if i=='S9': return html.unescape(re.sub(r'<[^>]+>',' ',x))                       # the rules stand in the data of that page
        return html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',x))) if i!='S8' else x
    Z={i:plain(i) for i in A}; n=0
    for q in Q:
        if norm(q['words']) in norm(Z.get(q['source_id'],'')): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    for i in I:
        if norm(i['the_chairmans_words']) not in norm(Z.get('S1','')): bad('the introduction of '+i['witness'])
    print(n,'of',len(Q),'quotations found in the papers')
    for k in K:
        if count(Z.get(k['source_id'],''))!=[k[w] for w in W]: bad('the words in '+k['record'])
    for i in ('S14','S15','S16'):
        if 'carson' not in Z.get(i,'').lower() or norm('Americans for Responsible Innovation') not in norm(Z.get(i,'')) or any(norm(w) in norm(Z.get(i,'')) for w in ('Public First','super PAC','Anthropic')): bad('the words in '+i)
    for i,w in (('S13','Sep 29, 2025'),('S3','Preemption Without A Federal Framework Would Repeat Section 230'),('S5','$20 million'),('S6','$20 million'),('S8','<TitleTxt>PRESIDENT</TitleTxt>'),('S2','March 18, 2026'),('S18','Response to Written Questions Submitted by Hon. Maria Cantwell to Brad Carson'),('S18','Response to Written Questions Submitted by Hon. Amy Klobuchar to Brad Carson'),('S18','Response to Written Questions Submitted by Hon. Brian Schatz to Brad Carson'),('S18','an incredible AI lab at Anthropic')):
        if norm(w) not in norm(Z.get(i,'')): bad(i+' does not have '+w)
print(len(G),'days,',len(Q),'quotations,',len(S),'sources,',len(C.split()),'words of captions')
for f in F[:40]: print('FAULT',f)
print('count: '+('FAIL' if F else 'PASS')); sys.exit(bool(F))
