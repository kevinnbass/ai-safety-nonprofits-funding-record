"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder (needs pdftotext): python3 -IB build/count.py --papers FOLDER"""
import csv,hashlib,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
LO,Q=(rows('tables/'+n+'.tsv') for n in('lobbying','quotations')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
def need(w,t=T,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"','\ufb01':'fi','\ufb02':'fl','\ufb00':'ff'}); norm=lambda t:re.sub(r'[\s-]+','',t.translate(fix)).lower()
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(8)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(15)] or any(z['source_id'] not in AD for z in Q+LO): bad('ids of the sources or quotations')
    if [(r['from_day'],r['to_day']) for r in LO]!=[('2025-04-01','2025-06-30'),('2025-07-01','2025-09-30'),('2025-10-01','2025-12-31'),('2026-01-01','2026-03-31'),('2026-04-01','2026-06-30'),('2026-07-01','2026-09-30')] or not all(re.fullmatch(r'3\d{6}',r['report']) and 'SB 53' in r['subject'] and AD[r['source_id']].endswith('dbwebexport.zip') for r in LO): bad('the lobbying')
    s=sum(int(r['paid']) for r in LO); need(f"| Paid to its lobbying firm in Sacramento, April 2025 to September 2026 | ${s:,} | six reports of Capitol Connection in [the state's export](")
    if s!=255000: bad('the sum of the lobbying')
    need('| From one fund that hands out money of Jaan Tallinn, for 2025 | $520,000 | [Survival and Flourishing Fund](')
    if 520000-383000!=137000: bad('the difference')
except (KeyError,ValueError,IndexError,TypeError) as x: bad('a cell: '+repr(x)[:90])
for z in Q:
    if T.count(z['words'])!=1: bad(f"{z['id']} stands {T.count(z['words'])} times on the page")
for w in ('# Small donations help an AI group "convey to lawmakers that their work is widely supported", says a guide for donors. The same guide says that such donations aren\'t publicly disclosed\n','a forum for people who worry about AI, on December 24, 2026. It\'s by Eric Neyman, who writes:','The group is the Secure AI Project (SAIP).','- **What small donations are good for:**','- **Who can see them:**',"**The guide isn't by the group.** The group itself hasn't said that its small donors are for that, as far as we know.",'The Secure AI Project comes second:','(AIPN is the AI Policy Network, the first one on the list.) But for small donors:','it recommended $383,000 for the group and had already awarded it a grant of $520,000 before that.','- **It was paid out.** The fund prints what went out above its recommendations:','Its 88 recommendations are $34,334,950. Seven grants are above theirs, together $589,911, and the $137,000 of this group is one of the seven.','), May 2021)',"- **It was a sponsor of California's AI law, SB 53:**",'- **The guide says of it:**','- **A small donation from a real person is real support.**','The head of the group said on December 21, 2026:',' ([80,000 Hours](','), printed text). We haven\'t seen these polls.',"- **A group like this doesn't have to name its donors.**",'- **There are other reasons for the guide:**','Claude, which is made by Anthropic, read the papers and wrote this page.'): need(w)
for w in ('**That the group asked for the guide** or knew of it.','**That anybody has told a lawmaker about the small donors.**','**How many small donors there are,**',"**That the support isn't real.** Nothing here says that the donors don't mean it, and there are polls.","**All of the group's money.** We have one lobbying firm in one state and one fund.",'**That a rule was broken.** We know of none.','**Every word of the talk.**'): need(w,LI)
bare=re.sub(r'\]\([^)]*\)',']',Y); D='(?:January|February|March|April|May|June|July|August|September|October|November|December)'
if set(re.findall(D+r' \d\d?(?:, 20\d\d)?\b',bare))!={'December 24, 2026','December 21, 2026'} or set(re.findall(D+r' 20\d\d\b',bare))!={'April 2025','September 2026','May 2021'} or set(re.findall(r'\b(?:SB|AB) \d+',bare))!={'SB 53','AB 1','SB 27','SB 315'}: bad('a day or a bill on the page')
if set(re.findall(r'\$[\d,.]*\d[kM]*',bare))!={'$1k','$255,000','$520,000','$383,000','$34,334,950','$589,911','$137,000','$0.59M'}: bad('a sum on the page')
for z in S:
    if '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values(): bad('address '+a)
    elif a not in('CARD.png','../the_sponsor_of_californias_ai_law_looks_for_the_people_who_enforce_it') and not (O/a).exists(): bad('no file '+a)
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
     try:
        C={}; m=0
        def text(i,s=''):
            if (i,s) not in C:
                p=G[i]; C[i,s]=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,text=True).stdout if p.suffix=='.pdf' else p.read_text(encoding='utf-8') if p.suffix=='.tsv' else html.unescape(re.sub(r'<[^>]+>',s,re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',p.read_text(encoding='utf-8',errors='replace'))))
            return C[i,s]
        def eq(what,x,y):
            global m
            m+=1
            if x!=y: bad(f'{what}: {x} on the page, {y} in the paper')
        k=0; N={}; at=lambda w:next(i for i,a in AD.items() if w in a)
        for z in Q:
            i=z['source_id']; N.setdefault(i,norm(text(i)))
            if norm(z['words']) in N[i]: k+=1
            else: bad(z['id']+' is not in the copy of '+i)
        print(k,'of',len(Q),'quotations found in the papers')
        eq('the lobbying',[tuple(r[c] for c in('from_day','to_day','report','paid','subject')) for r in LO],sorted((r['from'],r['to'],r['report'],str(int(float(r['paid_in_the_quarter']))),r['subject']) for r in csv.DictReader(text(at('dbwebexport')).splitlines(),delimiter='\t',quoting=csv.QUOTE_NONE) if r['client'].upper()=='SECURE AI PROJECT' and 'CAPITOL' in r['firm'] and r['from']>='2025-04-01'))
        t=re.sub(r'\s+',' ',text(at('survivalandflourishing'),' ')); X=[]; v=lambda x:int(x.replace(',','')) if x else 0
        for r in re.finditer(r'(.{0,60})Main: \$([\d,]+) Freedom: \$([\d,]+) Fairness: \$([\d,]+) Mean: \$([\d,]+) \$([\d,]+)(?: Speculation: \(\$([\d,]+)\)†)?',t): X.append((r[1],v(r[6]),v(r[7])))
        E=[b-a for _,a,b in X if b>a]; eq('the list of the fund',(88,34334950,7,589911),(len(X),sum(a for _,a,_ in X),len(E),sum(E))); eq('the group on it',[(383000,520000)],[(a,b) for n,a,b in X if 'Secure AI Project' in n]); eq('the sums that the fund prints',True,'$34.33MM' in t and '($0.59M)' in t)
        t=re.sub(r'\s+',' ',text(at('lesswrong'),' ')); eq('the day and the author',True,'24th Dec 2026' in t and 'by Eric Neyman' in t); i=t.index('My 501(c)(4) donation recommendations'); j=[t.index(w,i) for w in('AI Policy Network The AI Policy Network','Secure AI Project SAIP is a nonpartisan','Ban RSI Ban RSI')]; eq('the order of the groups',j,sorted(j)); eq('from most to least','in order of how strongly I recommend marginal funding (from most to least)' in t,True)
        eq('December 21, the polls',True,bool(re.search(r'December 21(?:st|,)?,? 2026',re.sub(r'\s+',' ',text(at('80000hours'),' '))))); print(m,'entries read again in the papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,StopIteration) as x: bad('a paper: '+repr(x)[:120])
print(len(Q),'quotations,',len(S),'sources,',len(LO),'reports of the lobbying firm')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
