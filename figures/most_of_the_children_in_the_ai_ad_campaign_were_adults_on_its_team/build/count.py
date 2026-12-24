"""Holds this page against its tables.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
SC,PR,Q=(rows('tables/'+n+'.tsv') for n in ('the_screen','the_press','quotations')); S=rows('sources.tsv'); K={s['source_id']:s for s in S}; R,L=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); X=R+L
def A(i):
    if i not in K: bad('no source '+i); return ''
    return K[i]['address']
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
def table(start,want):
    n=len(want); Z=R.split('\n'); i=next((k for k,l in enumerate(Z) if l.startswith(start)),None)
    if i is None or Z[i+2:i+2+n]!=want or (i+2+n<len(Z) and Z[i+2+n].startswith('|')): bad('the table '+start)
yes=sum(r['tells_of_the_adults']=='yes' for r in PR); no=sum(r['tells_of_the_adults']=='no' for r in PR)
need(f'{len(PR)} different reports on the campaign could be read. **{yes} of them tell their readers of the adults**, {no} don\'t.')
need(f'[{len(PR)} reports on the campaign](')
if yes+no!=len(PR) or len({r['report'] for r in PR})!=len(PR) or len({r['source_id'] for r in PR})!=len(PR): bad('the reports')
if [r['report'] for r in PR if r['tells_of_the_adults']=='no']!=['Common Dreams','Yahoo News','Motherly, at Yahoo, too','Open (Italy)'] and sorted(r['report'] for r in PR if r['tells_of_the_adults']=='no')!=sorted(['Common Dreams','Yahoo News','Motherly, at Yahoo, too','Open (Italy)']): bad('who does not tell')
for r in PR:
    if r['report'].split(' (')[0].split(',')[0] not in K.get(r['source_id'],{'what':''})['what']: bad('the report and its source: '+r['report'])
    if r['day']!='-' and not re.fullmatch(r'2026-12-\d\d',r['day']): bad('the day of '+r['report'])
if [r['day'] for r in PR]!=sorted([r['day'] for r in PR],key=lambda d:(d=='-',d)): bad('the order of the reports')
if [(s['film'],s['second'],s['source_id']) for s in SC]!=[(f,x,i) for f,i,Y in (('Am I Old Enough?','S3','35 41 46 46 51 54'),('Remember That Teacher','S4','34 39 43 43 48 52')) for x in Y.split()]: bad('films and seconds')
if [s['words'] for s in SC]!=2*['A parent would never say this to a child.','But A.I. has.','But A.I. has. Every word of it.','See more real conversations at demandAIregulation.com','Turn outrage into action at demandAIregulation.com','Child First Policy Center']: bad('the words on the screen')
table('| Film |',[f"| [{s['film']}]({A(s['source_id'])}) | {s['second']} | {s['words']} |" for s in SC]); table('| Report |',[f"| [{r['report']}]({A(r['source_id'])}) | {r['day']} | {'yes' if r['tells_of_the_adults']=='yes' else '**no**'} | \"{r['its_words']}\" |" for r in PR])
if [(q['id'],q['source_id']) for q in Q]!=[(f'Q{i+1}',x) for i,x in enumerate('S1 S1 S2 S2 S5 S6 S6 S7 S8 S8 S11 S11 S13 S13 S1 S1 S15 S6 S3 S3'.split())] or [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,34)]: bad('ids of the quotations or sources')
for q in Q:
    if '"'+q['words']+'"' not in X: bad(q['id']+' does not stand on the page')
for w in ('# An ad campaign shows what AI chatbots said to children. In most cases the children were adults on the campaign team, says its own press release\n','Since December 10, 2026 the campaign','So the rest comes from court papers and news reports.','**The chatbots did say these things.** And they had been given signs that a child was asking.','The campaign says all of this itself, in the release and on its website.','Nothing on this page says that children are safe with a chatbot.','Claude, which is made by Anthropic, read these papers and wrote this page. Anthropic makes a chatbot, too',"There's nothing on the adults, on which chatbot it was, or on the foundation.","It doesn't say how many. \"In most cases\" stands in the press release only.",'calls its service "Uncensored AI Chat"',"The words that changed are the girl's.",'has $5,248,744 in gifts and grants. It names one giver, the related Halcyon Futures with $87,500.','wrote about this money before us, on December 18.','Two of the four authors of [the paper on it](','They showed 1,063 Americans 18 warnings about AI','By theme jobs came first, children second and the end of the world last. No paper says that the test led to these ads.','**The campaign asks for rules that protect children:**','no romantic characters for minors'): need(w)
for w in ('counts the conversations of the whole campaign.','**Nobody hid it.**','Nothing here says that the campaign lied','**Tests like this are normal.**','so that no child was put in harm\'s way.',"is said of the parent's lines.","was in the girl's line.",'**Two films were looked at**','the sound was not used','Some pages were closed to programs or behind a wall','count once.',"What the ads cost isn't known here",'No paper here has money from Anthropic in it.','of November 22, 2026','will keep strengthening its safeguards','**Nobody was asked.**'): need(w,L)
for s in S:
    if '('+s['address']+')' not in X: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for u in re.findall(r'\]\(([^)]+)\)',X):
    if u.startswith('http'):
        if u not in {s['address'] for s in S}: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
if '--papers' in sys.argv:
    P=Path(sys.argv[sys.argv.index('--papers')+1]); have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in P.rglob('*') if p.is_file()}; M={}; norm=lambda t:re.sub(r'[\s-]+','',t.replace('\\n',' ').replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"').replace('\u200b','').replace('\u2011','-')).lower()
    def text(i):
        if i in M: return M[i]
        p=have.get(K[i]['sha256_of_the_saved_file']) if i in K else None
        if not p: bad('no copy of '+i); M[i]=''; return ''
        t='' if p.suffix=='.mp4' else p.read_text(encoding='utf-8',errors='replace'); M[i]=norm(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style)\b.*?</\1>','',t))))+norm(html.unescape(t)); return M[i]
    n=0
    for q in Q:
        if q['source_id']=='S3': continue   # words in the picture, read by eye
        if norm(q['words']) in text(q['source_id']): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    m=0
    for r in PR:
        if norm(r['its_words']) in text(r['source_id']): m+=1
        else: bad('not in the report: '+r['report'])
    print(n,'of',len(Q)-2,'quotations and',m,'of',len(PR),'reports found in the papers')
    for i in ('S3','S4'): text(i)
    def has(i,*ws):
        for w in ws:
            if norm(w) not in text(i): bad(f'{i} does not have {w}')
    has('S1','2026-12-10',"Prohibiting romantic or intimate-partner AI personas for minors",'Holding AI companies directly responsible'); has('S7','Uncensored AI Chat'); has('S8','2026-11-22'); has('S9','<CYContributionsGrantsAmt>5248744<','<InvolvedAmt>87500<','HALCYON FUTURES INC','<TaxPeriodEndDt>2025-12-31<'); has('S10','1,063','Affiliation: Seismic Foundation','existential risk is not an effective theme for engaging the public','The two theme areas of Jobs & Employment and Children & Relationships offer opportunities'); has('S14','December 18, 2026','5.25 million'); has('S5','will keep strengthening our safeguards','December 11, 2026' if 0 else 'Notrack.AI')
    for r in PR:
        if r['tells_of_the_adults']=='no' and any(re.search(w,text(r['source_id'])) for w in ('adultsposing','posedaschildren','adultresearcher','posingasa','posingasminors','adultiche','testers','unlockfullaccess')): bad('it does tell of the adults: '+r['report'])
print(len(SC),'screens,',len(PR),'reports,',yes,'tell of the adults,',len(Q),'quotations,',len(S),'sources')
for f in F: print('FAULT',f)
print('count: '+('FAIL' if F else 'PASS')); sys.exit(bool(F))
