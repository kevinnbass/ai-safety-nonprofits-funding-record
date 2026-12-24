"""Does all the math of this page again from its tables and holds the page against it.  python3 -IB build/count.py --check
With copies of the sources in a folder (needs pdftotext): python3 -IB build/count.py --papers FOLDER"""
import csv,hashlib,html,json,math,re,subprocess,sys,zipfile
from datetime import date
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
C,K,R,G,Q=(rows('tables/'+n+'.tsv') for n in('all_countries','countries','results','grants','quotations')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; I={r['country']:r for r in C}; f=lambda x:float(x)
def need(w,t=T,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
def solve(M,v):
    n=len(v); A=[r[:]+[x] for r,x in zip(M,v)]
    for i in range(n):
        p=max(range(i,n),key=lambda q:abs(A[q][i])); A[i],A[p]=A[p],A[i]
        for q in range(n):
            if q!=i: z=A[q][i]/A[i][i]; A[q]=[a-z*b for a,b in zip(A[q],A[i])]
    return [A[i][n]/A[i][i] for i in range(n)]
def two_sided(t,df,n=4000):
    c=math.exp(math.lgamma((df+1)/2)-math.lgamma(df/2))/math.sqrt(df*math.pi); s=0; t=abs(t)
    for i in range(n): u=(i+.5)/n; x=t+u/(1-u); s+=c*(1+x*x/df)**(-(df+1)/2)/(1-u)**2
    return 2*s/n
def fit(y,*X):
    Z=[[1.]+list(r) for r in zip(*[[x-sum(v)/len(v) for x in v] for v in X])]; k=len(Z[0]); n=len(y); M=[[sum(z[a]*z[b] for z in Z) for b in range(k)] for a in range(k)]; b=solve(M,[sum(z[a]*q for z,q in zip(Z,y)) for a in range(k)]); E=[sum(p*q for p,q in zip(b,z)) for z in Z]; ss=sum((q-e)**2 for q,e in zip(y,E)); m=sum(y)/n; r2=1-ss/sum((q-m)**2 for q in y)
    return r2,[two_sided(b[a]/math.sqrt(ss/(n-k)*solve(M,[float(j==a) for j in range(k)])[a]),n-k) for a in range(k)],E
SC=(('new','individualism'),('hofstede','individualism_hofstede'),('2026','collectivism_2026')); W={}
def run(y,s,which):
    c=dict(SC)[s]; X=[dict(r) for r in C]
    if which.startswith('Saudi'):
        for r in X:
            if r['country']=='Saudi Arabia': r[c]='38'
    L=[r for r in X if r[y] and r[c] and r['gdp_per_person_2021'] and r['median_age_2021'] and r[y.split('_')[0]+'_2021'] and (which!='Western countries' or r['western']=='yes') and (not which.startswith('the countries') or r['sample_2021']=='whole country')]
    v=[f(r[y]) for r in L]; i=[f(r[c]) for r in L]; w=[math.log(f(r['gdp_per_person_2021'])) for r in L]; a=[f(r['median_age_2021']) for r in L]; u=[[float(r['sample_2021']=='whole country') for r in L]] if which.endswith('held still, too') else []; B=fit(v,i,w,*u); e={r['country']:x for r,x in zip(L,B[2])}
    mi,mw=sum(i)/len(i),sum(w)/len(w); W[y,s,which]=dict(n=len(L),i=fit(v,i)[0],w=fit(v,w)[0],a=fit(v,a)[0],b=B[0],pi=B[1][1],pw=B[1][2],pa=fit(v,i,w,a,*u)[1][3],e=e,v={r['country']:x for r,x in zip(L,v)},r=sum((p-mi)*(q-mw) for p,q in zip(i,w))/math.sqrt(sum((p-mi)**2 for p in i)*sum((q-mw)**2 for q in w))); return W[y,s,which]
try:
    AL='all with a score'; WH='the countries where the people asked stand for the whole country'; plan=[(y,s,AL) for y in('benefits_2021','benefits_2026','nervous_2021') for s,_ in SC]+[('benefits_2021',s,'Western countries') for s,_ in SC]+[('benefits_2021',s,WH) for s,_ in SC]+[('benefits_2021','new','all with a score, the kind of sample held still, too')]+[('benefits_2021','hofstede','Saudi Arabia with the score for Arab countries')]
    if [(r['question'],r['scale'],r['which']) for r in R]!=plan: bad('the rows of the results')
    for r in R:
        z=run(r['question'],r['scale'],r['which']); g=lambda c:f"{z['e'][c]:.1f}" if c in z['e'] else ''
        w=dict(countries=str(z['n']),r2_individualism=f"{z['i']:.3f}",r2_wealth=f"{z['w']:.3f}",r2_age=f"{z['a']:.3f}",r2_both=f"{z['b']:.3f}",p_individualism_wealth_held=f"{z['pi']:.2g}",p_wealth_individualism_held=f"{z['pw']:.2g}",p_age_on_top=f"{z['pa']:.2g}",china_expected=g('China'),united_states_expected=g('United States'))
        for k,x in w.items():
            if r[k]!=x: bad(f"result {r['question']} {r['scale']} {k}: {r[k]} and not {x}")
    pr=lambda x:f'{x*100:.0f} percent'; pp=lambda x:'under 0.001' if x<.001 else f'{x:.3f}' if x<.01 else f'{x:.2f}'; Z=[W['benefits_2021',s,AL] for s,_ in SC]; Z6=[W['benefits_2026',s,AL] for s,_ in SC]; H=lambda g:' | '.join(g(z) for z in Z)
    for w in('| Countries with a score | '+H(lambda z:str(z['n'])),'| Individualism alone | '+H(lambda z:pr(z['i'])),'| Wealth alone | '+H(lambda z:pr(z['w'])),'| **Both together** | '+H(lambda z:'**'+pr(z['b'])+'**'),'| p for individualism, wealth held still | '+H(lambda z:pp(z['pi'])),'| p for wealth, individualism held still | '+H(lambda z:pp(z['pw'])),'| p for age on top of the two | '+H(lambda z:pp(z['pa'])),'| China, expected by the two (actual: 78) | '+H(lambda z:f"{z['e']['China']:.0f}"),'| America, expected by the two (actual: 35) | '+H(lambda z:f"{z['e']['United States']:.0f}"),'| How many of the 43 points between them that is | '+H(lambda z:f"{z['e']['China']-z['e']['United States']:.0f}"),'| Both together, spring 2026 | '+' | '.join(f"{pr(z['b'])} ({z['n']} countries)" for z in Z6)): need(w+' |\n')
    d=lambda z:sorted(((z['v'][c]-z['e'][c],c) for c in z['v']),reverse=True); o=d(Z[0]); need('By the new scale it\'s about half, and China stands 17 points above what the two things let you expect. No other of the 26 countries is that far above, South Korea is next with 11. By the scale of 2026 China is 1 point above.')
    if o[0][1]!='China' or round(o[0][0])!=17 or o[1][1]!='South Korea' or round(o[1][0])!=11 or round(78-Z[2]['e']['China'])!=1: bad('who is above the line')
    if [f"{z['r']:.2f}" for z in Z]!=['0.76','0.68','-0.68']: bad('wealth and individualism together: '+str([z['r'] for z in Z]))
    need("In this poll the richer and more individualist countries like AI less. In another one they don't\n"); need("The picture's title and the 77 percent below are about Ipsos's poll alone."); bad('the 77 percent') if pr(Z[0]['b'])!='77 percent' else 0; need('hardly account for the fear:** '+', '.join(pr(W['nervous_2021',s,AL]['b']) for s,_ in SC)+' by the three scales, in 2021. Here it\'s age that counts. Older countries are less nervous (p '+', '.join(pp(W['nervous_2021',s,AL]['pa']) for s,_ in SC)+' by the three scales'); wh=[W['benefits_2021',s,WH] for s,_ in SC]; need('together still account for '+', '.join(pr(z['b']) for z in wh)+f" by the three scales. By the new scale {wh[0]['n']} countries are left then, with a p of {pp(wh[0]['pi'])} for individualism and {pp(wh[0]['pw'])} for wealth."); WE=[W['benefits_2021',s,'Western countries'] for s,_ in SC]; need('give by the three scales '+', '.join(f"{pr(z['b'])} (p {pp(z['pi'])} and {pp(z['pw'])}, {z['n']} countries)" for z in WE)+'. In brackets'); need('his 86 percent fall to '+pr(W['benefits_2021','hofstede',plan[-1][2]]['b'])); need('\n'.join(['| | Both together | p for individualism | p for wealth |','|---|---:|---:|---:|']+[f"| {n} | {pr(z['b'])} | {pp(z['pi'])} | {pp(z['pw'])} |" for n,z in(('all 26 countries, new scale',Z[0]),('all 28 countries, scale of 2026',Z[2]),('26 countries, new scale, with the kind of sample held still, too',W['benefits_2021','new','all with a score, the kind of sample held still, too']),('only the 15 where the people asked stand for the whole country, new scale',wh[0]),('only the 12 Western countries, new scale',WE[0]))])+'\n')
    need('still account for '+pr(wh[0]['b'])+' by the new scale',LI)
    if [(r['country'],r['benefits_2021'],r['individualism'],r['gdp_per_person_2021']) for r in sorted(K,key=lambda r:r['country'])]!=[(r['country'],r['benefits_2021'],r['individualism'],r['gdp_per_person_2021']) for r in C if r['benefits_2021'] and r['individualism']]: bad('the 26 countries of the picture')
    for r in K:
        if f"{Z[0]['e'][r['country']]:.1f}"!=r['expected_2021'] or f"{f(r['benefits_2021'])-Z[0]['e'][r['country']]:+.1f}"!=r['actual_minus_expected'] or any(r[x]!=I[r['country']][x] for x in('benefits_2026','nervous_2021','nervous_2023','nervous_2026','median_age_2021','sample_2021')): bad('picture table, '+r['country'])
    b=sorted((r for r in C if r['benefits_2021']),key=lambda r:-f(r['benefits_2021']))
    if len(b)!=28 or b[0]['country']!='China' or I['China']['benefits_2021']!='78' or I['United States']['benefits_2021']!='35' or (I['China']['benefits_2026'],I['United States']['benefits_2026'])!=('85','38') or [I[c]['benefits_2021'] for c in('India','Peru','Mexico','Saudi Arabia')]!=['71','70','65','76']: bad('the poll of 2021')
    for c in 'United States|Canada|Great Britain|France|Italy|Germany|South Korea|Japan|China'.split('|'): need(f'| {c} | '+' | '.join(I[c]['nervous_'+y] or 'not asked' for y in('2021','2023','2024','2025','2026'))+' |\n')
    u=sorted((f(r['nervous_2023'])-f(r['nervous_2021']),r['country']) for r in C if r['nervous_2021'] and r['nervous_2023'] and r['country']!='India')
    if len(u)!=24 or u[0]!=(1,'South Africa') or u[-1]!=(24,'Italy') or u[1][0]<=0 or f(I['United States']['nervous_2023'])-f(I['United States']['nervous_2021'])!=11 or (I['India']['nervous_2021'],I['India']['nervous_2023'])!=('53','58') or round(sum(x for x,_ in u)/24)!=12: bad('the rise to 2023')
    en={r['country'] for r in C if r['english_speaking']=='yes'}; top=lambda y,k:{r['country'] for r in sorted((r for r in C if r[y]),key=lambda r:-f(r[y]))[:k]}
    if len(en)!=6 or top('nervous_2023',6)!=en or top('nervous_2026',7)!=en|{'India'} or not {'United States','Australia','Great Britain','Canada'}<top('nervous_2021',7) or [sum(bool(r[y]) for r in C) for y in('nervous_2021','nervous_2023','nervous_2026')]!=[28,31,32] or [I[c]['nervous_2023'] for c in('Australia','Great Britain','Canada','New Zealand','United States','Ireland')]!=['69','65','63','63','63','62'] or I['India']['nervous_2026']!='63': bad('the English-speaking countries')
    h=[f(r['benefits_2026'])-f(r['benefits_2021']) for r in C if r['benefits_2021'] and r['benefits_2026']]
    if (len(h),sum(x>0 for x in h),sum(x==0 for x in h),sum(x<0 for x in h),min(h))!=(26,20,2,4,-3): bad('the hope to 2026')
    cs=[g for g in G if g['who']=='Center for AI Safety']
    if sum(int(g['dollars']) for g in cs)!=10618729 or [(g['day'],g['dollars']) for g in cs]!=[('2022-11-16','5160000'),('2023-02-02','1433000'),('2023-04-18','4025729')] or sum('General Support' in g['what_for'] for g in cs)!=2: bad('the grants to the Center for AI Safety')
    if [(g['who'],g['dollars'],g['head_on_the_list']) for g in G if g['who'] in('University of Pavia','Effisciences')]!=[('Effisciences','9600','Global Catastrophic Risks Opportunities'),('University of Pavia','23245','Navigating Transformative AI')] or {(g['who'],g['dollars']) for g in G}!={(g['who'],g['dollars']) for g in cs}|{('University of Pavia','23245'),('Effisciences','9600'),('Gaëtan Selle','50000'),('Successif','778570'),('Effective Altruism-Related Translation Projects','1758135')} or sorted(r['country'] for r in C if r['sample_2021'].startswith('more'))!='Brazil|Chile|China|Colombia|India|Malaysia|Mexico|Peru|Russia|Saudi Arabia|South Africa|Turkey'.split('|') or sum(r['sample_2021']=='whole country' for r in C)!=16 or any(g['day']>'2023-06-09' for g in G): bad('the other grants')
    if (date(2023,5,30)-date(2023,5,26)).days!=4: bad('four days')
    # the other poll: Gallup's answers stand in the table with both polls on the page
    P2={m[0]:[f(x) for x in m[1:]] for m in re.findall(r'(?m)^\| ([A-Z][A-Za-z ]+) \| (\d\d) \| (\d\d) \| (\d+\.\d\d) \| (\d+\.\d\d) \| (\d+\.\d\d) \| (\d+\.\d\d) \|$',T)}
    if set(P2)!={r['country'] for r in C if r['benefits_2021']} or any(P2[c][0]!=f(I[c]['benefits_2021']) for c in P2): bad('the countries or Ipsos in the table with both polls')
    def rr(a,b): x,y=sum(a)/len(a),sum(b)/len(b); return sum((p-x)*(q-y) for p,q in zip(a,b))/math.sqrt(sum((p-x)**2 for p in a)*sum((q-y)**2 for q in b))
    A2=[r for r in C if r['benefits_2021'] and r['individualism']]; W2=[r for r in A2 if r['sample_2021']=='whole country']
    def cell(L,k,w): z=rr([P2[r['country']][k] for r in L],[math.log(f(r['gdp_per_person_2021'])) if w else f(r['individualism']) for r in L]); return f"{z:+.2f} ({pr(z*z)}, p {pp(two_sided(z*math.sqrt((len(L)-2)/(1-z*z)),len(L)-2))})"
    for w,L,g in(('Wealth, 26 countries',A2,1),('Individualism, 26 countries',A2,0),("Wealth, the 15 countries where Ipsos's people stand for the whole country",W2,1),('Individualism, the same 15',W2,0)): need(f'| {w} | {cell(L,0,g)} | {cell(L,2,g)} | {cell(L,4,g)} |\n')
    if (len(P2),len(A2),len(W2),f"{rr([z[0] for z in P2.values()],[z[2] for z in P2.values()]):.2f}")!=(28,26,15,'-0.23') or any(abs(P2[c][k]-x)>.5 for c,k,x in(('China',2,56),('China',3,13),('United States',2,32),('United States',3,34),('India',2,31),('Peru',2,30),('Mexico',2,36),('United States',4,40),('United States',5,48),('China',4,59),('China',5,9))): bad('the two polls together, or China, America, India, Peru and Mexico at Gallup')
    kn=[P2[r['country']][1] for r in A2]; q=fit([f(r['benefits_2021']) for r in A2],[math.log(f(r['gdp_per_person_2021'])) for r in A2],[f(r['individualism']) for r in A2],kn)[1]; need(f"(r = {rr([z[0] for z in P2.values()],[z[1] for z in P2.values()]):.2f}). Beside that one wealth and individualism aren't certain any more (p {pp(q[1])} and {pp(q[2])}, {len(A2)} countries).",LI)
except (KeyError,ValueError,ZeroDivisionError,IndexError) as x: bad('a cell: '+repr(x)[:90])
if [(q['id'],q['source_id']) for q in Q]!=[(f'Q{i+1}',x) for i,x in enumerate('S12 S13 S13 S3 S6 S10 S1 S14 S15 S24 S1'.split())] or [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,25)]: bad('ids of the quotations or sources')
for q in Q[1:]: need(q['words'])
for w in ("**Corrected on Dec. 24, 2026: this page said that rich and individualist countries like AI less.** That's true of one question in Ipsos's online polls (late 2021, and again in spring 2026), and we took it for more than that.",'Over the 28 countries that both asked, the two polls don\'t go together (r = -0.23), and in Gallup\'s the richer countries weren\'t less hopeful.','in Gallup\'s of 2021 it\'s 56 percent help and 13 harm in China, and 32 and 34 in America. We don\'t know why.',"In Gallup's poll of 2021 only 31, 30 and 36 percent of them say that it will mostly help.",'Gallup asked people in whole countries in 2019 and 2021 if AI will "mostly HELP or mostly HARM people in this country in the next 20 years".','Gallup took samples of whole countries, 142 of them in 2019 and 121 in 2021 ([data of 2019](','), [data of 2021](','by the [report on 2021](','| | Ipsos, late 2021 | Gallup, 2021 | Gallup, 2019 |\n','Among the 15 countries where both polls stand for the whole country it shows neither the one nor the other, none of the four numbers is certain.','about thinking machines and the next 20 years, and not about products and services.','| | Ipsos, late 2021: more benefits | Ipsos: "I know which types of products and services use artificial intelligence" | Gallup, 2021: mostly help | 2021: mostly harm | Gallup, 2019: mostly help | 2019: mostly harm |','**In America many expected harm long before ChatGPT.** In Gallup\'s poll of 2019 it was 48 percent, and 40 percent expected help. In China it was 9 and 59.','**Gallup\'s poll doesn\'t have the pattern.**','**So even in Ipsos\'s poll nobody can say for sure how much of the gap between China and America goes with the two.**',"We held Ipsos's answers of 2021 against two things:","**So Gallup's poll doesn't prove the opposite, either.**","In Gallup's they aren't that hopeful |",'And in 11 of the 26 countries Ipsos asked people who are more urban, educated or affluent than the rest.'): need(w)
for w in ('ChatGPT came out on November 30, 2022.','it went up in every country that was asked both times.** Ipsos compares 24 of them, from 1 point in South Africa to 24 in Italy. In the United States it was 11, on average 12. The 25th is India,','There it went from 53 to 58.','Leading the Future\'s first report starts on [August 15, 2025](','Public First announced its super PACs on [November 25, 2025](','Elon Musk signed it, too','signed by the heads of OpenAI, Google DeepMind and Anthropic','published on July 20, 2017','The poll of 2023 was open from [May 26 to June 9](','four days after it had started','$10,618,729','$5,160,000 on November 16, 2022, $1,433,000 on February 2, 2023, and $4,025,729 on April 18, 2023','stand 211 grants up to June 9, 2023, and we find one for Italy among them, $23,245 for a course','had blocked ChatGPT from [March 31](','to [April 28, 2023](','$50,000 for videos by Gaëtan Selle, $9,600 for Effisciences, and $1,758,135 for translations','In China 40 percent said in spring 2026 that AI makes them nervous. In 2021 it was 30.','it was 35, 37, 39, 42 and 38','Claude, which is made by Anthropic, read the reports, did the math and wrote this page.','**It does not show why anybody likes or fears AI. It shows what goes together with what.**','**It\'s a pattern between countries and no proof of a cause.**','**Both still count when the other one is held still, but not in every count.**','**In 12 of the 28 countries the people in the poll don\'t stand for the whole country,**','12,247 people in 100 cultures, mostly students'): need(w)
for w in ('**That rich or individualist countries like AI less in general, or that they like it more.**','Among the 15 countries where both asked the whole country, Gallup\'s shows neither.','**That nobody was afraid of AI before ChatGPT.** In Gallup\'s poll of 2019 48 percent in America said that it will mostly harm, and 40 that it will mostly help. In 2021 it was 34 and 32, and 31 had no opinion.','In Ipsos\'s poll wealth and individualism go together with the hope.','**Why people like or fear AI.**','**That China\'s order of 2017 made the 78 percent,**','**That China kept the warnings from its people.**','**That the money of a foundation made anybody afraid,**','**That the letters made the fear.**','**Which scale of individualism is right.**','**What the grants to other countries were.**','**What the whole country thinks**'): need(w,LI)
for s in S:
    if '('+s['address']+')' not in Y: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for u in re.findall(r'\]\(([^)\s]+)\)',Y):
    if u.startswith('http'):
        if u not in {s['address'] for s in S}: bad('address '+u)
    elif u[0]=='#':
        if not any(re.sub(r'[^a-z0-9 -]','',l.lstrip('# ').lower()).replace(' ','-')==u[1:] for l in T.split('\n') if l.startswith('#')): bad('no heading '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
norm=lambda t:re.sub(r'[\s-]+','',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"').replace('\u2010','-').replace('\u2011','-')).lower()
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; A={s['source_id']:have.get(s['sha256_of_the_saved_file']) for s in S}
    for i,p in A.items():
        if not p: bad('no copy of '+i)
    if all(A.values()):
        pdf=lambda i,*o:subprocess.run(['pdftotext',*o,str(A[i]),'-'],capture_output=True,text=True).stdout; page=lambda i:html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',A[i].read_text(encoding='utf-8',errors='replace')))); X={i:pdf(i) if A[i].suffix=='.pdf' else page(i) for i in A if A[i].suffix in('.pdf','.html','.xml','.json')}
        n=sum(norm(q['words']) in norm(X[q['source_id']]) or bad(q['id']+' is not in the copy of '+q['source_id']) or 0 for q in Q); print(n,'of',len(Q),'quotations found in the papers')
        for i,w in(('S2','interviewed May 26 – June 9, 2023'),('S3','between March 20, 2026 and April 3, 2026'),('S9','12,247 people in 100 cultures'),('S12','Demis Hassabis CEO, Google DeepMind'),('S12','Sam Altman CEO, OpenAI'),('S12','Dario Amodei CEO, Anthropic'),('S13','2017年07月20日'),('S14','曾毅、清华大学教授张亚勤、助理教授詹仙园'),('S14','2023年06月01日'),('S15','2023-05-31'),('S16','Elon Musk'),('S17','Rome, 31 March 2023' if 'Rome, 31 March 2023' in X['S17'] else '31 March 2023'),('S18','28 April 2023'),('S20','Bipartisan Super PACs'),('S21','interviewed March 21 – April 4, 2025')):
            if norm(w) not in norm(X[i]): bad(i+' does not have '+w)
        a=A['S19'].read_text(encoding='latin-1').split('\n')[1].replace('"','').split('\x1c')
        if a[2].strip()!='LEADING THE FUTURE' or a[13]!='20250815': bad('S19')
        m=0
        def eq(what,x,y):
            global m
            m+=1
            if str(x)!=str(y): bad(f'{what}: {x} in the table, {y} in the paper')
        t=pdf('S1','-layout'); k=t[t.index('AGREEMENT BY COUNTRY'):]; k=k[:k.index('January 2022')]
        for r in C:
            if r['benefits_2021']: eq(r['country']+' 2021',r['benefits_2021'],(re.search(r'(?<!mainland )'+r['country']+r'\s+(\d\d)%',k) or [0,'none'])[1])
        L=t.split('\n'); z0=z=next(j for j,l in enumerate(L) if '– BY COUNTRY' in l); j=next(j for j in range(z,z+60) if 'make me nervous' in L[j]); v=next(x for x in(re.findall(r'(\d\d)%',L[j-q]) for q in(0,1)) if len(x)==29)
        for c,x in zip('Argentina|Australia|Belgium|Brazil|Canada|Chile|China|Colombia|Germany|Spain|France|Great Britain|Hungary|India|Italy|Japan|South Korea|Mexico|Malaysia|Netherlands|Peru|Poland|Russia|Saudi Arabia|Sweden|Turkey|United States|South Africa'.split('|'),v[1:]): eq(c+' nervous 2021',I[c]['nervous_2021'],x)
        L3=pdf('S2','-layout').split('\n'); v3=next(x for x in(re.findall(r'(\d\d)%',L3[j-q]) for j in range(len(L3)) if 'make me nervous' in L3[j] for q in(0,1)) if len(x)==32)
        for c,x in zip('Argentina|Australia|Belgium|Brazil|Canada|Chile|Colombia|France|Germany|Great Britain|Hungary|India|Indonesia|Ireland|Italy|Japan|Malaysia|Mexico|Netherlands|New Zealand|Peru|Poland|Romania|Singapore|South Africa|South Korea|Spain|Sweden|Thailand|Turkey|United States'.split('|'),v3[1:]): eq(c+' nervous 2023, report of 2023',I[c]['nervous_2023'],x)
        P=[p for p in pdf('S3','-layout').replace('Türkiye','Turkey').split('\f') if 'Disagree' in p and '/ 25' in p]; pb=next(p for p in P if 'more benefits than' in p); pn=next(p for p in P if 'me nervous' in p); num=lambda s:'' if s=='N/A' else s.rstrip('%')
        for r in C:
            if r['nervous_2026']:
                a=re.search(r'(?:^|\s)'+r['country']+r'\s+(\d\d)%\s+\d\d%\s+(\S+)\s+(\S+)\s+(\S+)',pn); b=re.search(r'(?:^|\s)'+r['country']+r'\s+(\d\d)%\s+\d\d%\s',pb)
                eq(r['country']+' nervous 2026, 2025, 2024',(r['nervous_2026'],r['nervous_2025'],r['nervous_2024']),(a[1],num(a[2]),num(a[3]))); eq(r['country']+' 2026',r['benefits_2026'],b[1])
                if num(a[4]): eq(r['country']+' nervous 2023',r['nervous_2023'],num(a[4]))
        py=next(p for p in pdf('S21','-layout').replace('Türkiye','Turkey').split('\f') if 'me nervous' in p and 'South Korea' in p and re.search(r'Japan\s+\d\d%\s+\d\d%',p)); [eq(r['country']+' nervous 2025, report of 2025',r['nervous_2025'],x[1]) for r in C if r['nervous_2025'] and (x:=re.search(r'(?:^|\s)'+r['country']+r'\s+(\d\d)%\s+\d\d%',py))]; us=re.search(r'United States\s+(\d\d)%\s+\d\d%\s+(\d\d)%\s+(\d\d)%\s+(\d\d)%',pb); eq('America over the years',('38','42','39','37'),us.groups())
        al={'Korea, Rep.':'South Korea','United Kingdom':'Great Britain','Turkiye':'Turkey','Russian Federation':'Russia','South Korea ':'South Korea','U.S.A.':'United States','Korea South':'South Korea','Türkiye':'Turkey','UK':'Great Britain','USA':'United States'}; nm=lambda s:al.get(s.strip(),s.strip())
        gd={nm(r['country']['value']):r['value'] for r in json.loads(A['S4'].read_text())[1]}; ag={nm(r['entity']):r for r in csv.DictReader(A['S11'].read_text(encoding='utf-8').splitlines()) if r['year']=='2021'}; ho={nm(r[1]):r[3] for r in csv.reader(A['S7'].read_text(encoding='latin-1').splitlines(),delimiter=';') if len(r)>3}
        def sheet(p):
            q=zipfile.ZipFile(p); s=[html.unescape(''.join(re.findall(r'<t[^>]*>([^<]*)</t>',x))) for x in re.findall(r'(?s)<si>(.*?)</si>',q.read('xl/sharedStrings.xml').decode())]
            for r in re.findall(r'(?s)<row.*?</row>',q.read('xl/worksheets/sheet1.xml').decode()): yield [s[int(v)] if 't="s"' in a else v for a,v in re.findall(r'(?s)<c ([^>]*?)>.*?<v>(.*?)</v>.*?</c>',r)]
        nw={nm(r[0]):f'{float(r[2]):.1f}' for r in sheet(A['S5']) if len(r)>2 and r[0]!='country'}; rs={nm(r[0]):f'{float(r[1]):.1f}' for r in sheet(A['S8']) if len(r)>1 and re.fullmatch(r'-?[\d.]+(E-?\d+)?',r[1])}
        for r in C:
            c=r['country']; eq(c+' wealth',r['gdp_per_person_2021'],round(gd[c])); eq(c+' age',r['median_age_2021'],round(float(ag[c]['median_age__sex_all__age_all__variant_estimates']),1)); eq(c+' Hofstede',r['individualism_hofstede'],ho.get(c,'') if ho.get(c,'').isdigit() else ''); eq(c+' new scale',r['individualism'],nw.get(c,'')); eq(c+' scale of 2026',r['collectivism_2026'],rs.get(c,''))
        for i,y,q,k,n,m2 in(('S22',2021,'WP22227',2,121,125911),('S23',2019,'L4C',4,142,154195)):
            D={}; N=0
            with open(A[i],encoding='utf-8-sig',newline='') as t:
                x=csv.reader(t); z=next(x); a,b,w=z.index('Country'),z.index(q),z.index('WGT')
                for l in x: d=D.setdefault(l[a],[0,0,0,0]); N+=1; u=float(l[w]); d[0]+=u; d[3]+=u*(l[b] in('3','3.0')); d[1]+=u*(l[b] in('1','1.0')); d[2]+=u*(l[b] in('2','2.0'))
            eq(f'Gallup {y}, countries and people',(n,m2),(len(D),N)); us=D['United States']; eq(f'America without an opinion, Gallup {y}',{2021:31,2019:11}[y],round(100*us[3]/us[0]))
            for c in P2: d=D.get(c) or D[{'Great Britain':'United Kingdom','Turkey':'Türkiye'}[c]]; eq(f'{c}, Gallup {y}',(f'{P2[c][k]:.2f}',f'{P2[c][k+1]:.2f}'),(f'{100*d[1]/d[0]:.2f}',f'{100*d[2]/d[0]:.2f}'))
        j=next(j for j in range(z0,z0+60) if 'I know which types of products and' in L[j]); v=next(x for x in(re.findall(r'(\d\d)%',L[j+q]) for q in(0,1)) if len(x)==29)
        for c,x in zip('Argentina|Australia|Belgium|Brazil|Canada|Chile|China|Colombia|Germany|Spain|France|Great Britain|Hungary|India|Italy|Japan|South Korea|Mexico|Malaysia|Netherlands|Peru|Poland|Russia|Saudi Arabia|Sweden|Turkey|United States|South Africa'.split('|'),v[1:]): eq(c+' knows which products',int(P2[c][1]),int(x))
        eq('Arab countries','38',ho['Arab countries']); print(m,'numbers read again in the papers')
print(len(C),'countries,',len(R),'results,',len(G),'grants,',len(Q),'quotations,',len(S),'sources')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
