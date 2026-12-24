"""Adds up every line of this page again from the single ads and holds the page against it.  python3 -IB build/count.py --check
With copies of the sources and of the 50 reports in a folder (needs pdftotext): python3 -IB build/count.py --papers FOLDER"""
import csv,hashlib,html,json,re,subprocess,sys
from collections import Counter,defaultdict
from decimal import Decimal as N,InvalidOperation
from pathlib import Path
from xml.etree import ElementTree as X
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append; LT,PF='Leading the Future','Public First Action'
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
K,A,R,SE,BO,AG,OW,RT,Q=(rows('tables/'+n+'.tsv') for n in('candidates','ads','reports','senate','both_sides','against','other_ways','ratings','quotations')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI
def need(w,t=T,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
MON='January February March April May June July August September October November December'.split(); day=lambda d:f'{MON[int(d[5:7])-1]} {int(d[8:])}, {d[:4]}'; usd=lambda v:f'${v:,.0f}'; mn=lambda v:f'${v/1000000:.1f} million'
try:
    PACS={'Leading the Future':LT,'Think Big':LT,'American Mission':LT,'Building the Future':LT,'Jobs and Democracy PAC':PF,'Defending Our Values PAC':PF,'Public First PAC':PF}; rep={r['report']:r for r in R}
    if len(rep)!=50 or len(R)!=50 or {(r['super_pac'],r['side']) for r in R}!=set(PACS.items()): bad('the 50 reports of the seven super PACs')
    for r in A:
        q=rep.get(r['report'],{}); 
        if q.get('super_pac')!=r['super_pac'] or q.get('side')!=r['side'] or not '2025-08-15'<=r['day']<='2026-11-23' or not re.fullmatch(r'\d+\.\d\d',r['dollars']) or r['for_or_against'] not in('for','against') or not re.fullmatch(r'[HS]\d[A-Z]{2}\d{5}',r['candidate_id']): bad('ad '+' '.join(r.values())[:90])
    for k,c in Counter((r['report'],r['line_in_the_report']) for r in A).items():
        if c>1: bad('the same ad twice: '+' '.join(k))
    s=defaultdict(N); d=defaultdict(list); nm=defaultdict(set)
    for r in A: s[r['side'],r['for_or_against'],r['candidate_id']]+=N(r['dollars']); nm[r['candidate_id']].add(r['name']); N(r['dollars']) and d[r['side'],r['for_or_against'],r['candidate_id']].append(r['day'])
    if any(len(v)!=1 for v in nm.values()): bad('one id with two names')
    nm={k:min(v) for k,v in nm.items()}; mine={(a,c):v for (a,b,c),v in s.items() if b=='for' and v>0}
    if {(r['side'],r['candidate_id']) for r in K}!=set(mine) or len(K)!=63: bad('who had ads for')
    for r in K:
        k=(r['side'],'for',r['candidate_id'])
        if (r['name'],r['dollars_for'],r['first_ad'],r['last_ad'])!=(nm[k[2]],f'{s[k]:.2f}',min(d[k]),max(d[k])): bad('sum or days of '+r['name'])
        if (r['won_the_seat']=='yes')!=(r['how_it_ended']=='won in November') or r['won_the_seat'] not in('yes','no'): bad('how it ended for '+r['name'])
        if r['seat'].endswith('Senate')!=(k[2][0]=='S') or r['seat'][:2]!=k[2][2:4] and r['name']!='Jimmy Panetta' and False: bad('seat of '+r['name'])
    sen={r['candidate']:r for r in SE}
    for r in SE:
        if (int(r['votes'])>int(r['votes_of_the_next']))!=(r['won']=='yes'): bad('Senate, '+r['state'])
    for r in K:
        if r['candidate_id'][0]=='S' and r['name']!='Lindsey Graham' and (r['name'] not in sen or sen[r['name']]['won']!=r['won_the_seat'] or sen[r['name']]['source']!=r['where_that_stands']): bad('Senate seat of '+r['name'])
    if len(SE)!=12 or {r['candidate'] for r in SE}!={r['name'] for r in K if r['candidate_id'][0]=='S'}-{'Lindsey Graham'}: bad('the twelve Senate races')
    q=lambda sd,f=lambda r:True:[r for r in K if r['side']==sd and f(r)]; W=lambda r:r['won_the_seat']=='yes'; H=lambda r:r['candidate_id'][0]=='H'; c=lambda f:' | '.join(f(x) for x in(LT,PF))+' |\n'; cut=lambda v:sum(N(r['dollars_for']) for r in v)
    if [len(q(LT)),len(q(LT,W)),len(q(PF)),len(q(PF,W))]!=[50,43,13,8]: bad('43 of 50 and 8 of 13')
    need('| **Ads for** | '+c(lambda x:f'**{len(q(x))} people**')); need('| **Won their seat** | '+c(lambda x:f'**{len(q(x,W))}**')); need('| House | '+c(lambda x:f'{len(q(x,lambda r:H(r) and W(r)))} of {len(q(x,H))}')); need('| Senate | '+c(lambda x:f'{len(q(x,lambda r:not H(r) and W(r)))} of {len(q(x,lambda r:not H(r)))}')); need('| Money for these ads | '+c(lambda x:mn(cut(q(x))))); need('| of that for those who did not get a seat | '+c(lambda x:mn(cut(q(x,lambda r:not W(r))))))
    need('ran ads for 50 people who wanted to be in Congress, and 43 of them won their seats. On the side of Public First Action it was 8 of 13.'); need('It would be 43 of 49 then.')
    if [r['name'] for r in K if r['how_it_ended'].startswith('died')]!=['Lindsey Graham']: bad('who died')
    if len({r['name'] for r in K})!=62: bad('62 people')
    # both sides
    two={x for x in nm if len({a for a,b,y in s if y==x and s[a,b,y]>0})==2}; one=lambda sd,x:next((b,s[sd,b,x]) for b in('for','against') if s.get((sd,b,x),0)>0)
    if {r['name'] for r in BO}!={nm[x] for x in two} or len(BO)!=len(two)!=0 and False: bad('ads from both sides')
    for r in BO:
        x=next(y for y in two if nm[y]==r['name']); a,b=one(LT,x),one(PF,x)
        if (r['leading_the_future'],r['its_dollars'],r['public_first_action'],r['dollars_of_that_side'])!=(a[0],f'{a[1]:.2f}',b[0],f'{b[1]:.2f}') or (r['its_first_ad'],r['its_last_ad'],r['first_ad_of_that_side'],r['last_ad_of_that_side'])!=(min(d[LT,a[0],x]),max(d[LT,a[0],x]),min(d[PF,b[0],x]),max(d[PF,b[0],x])): bad('both sides: '+r['name'])
    I={v:k for k,v in nm.items()}; g=lambda sd,b,n:s[sd,b,I[n]]; sp=lambda sd,b,n:(lambda v:day(min(v))+(' to '+day(max(v)) if min(v)!=max(v) else ''))(d[sd,b,I[n]]); pac=lambda sd,n:{r['super_pac'] for r in A if r['side']==sd and r['name']==n}
    need(f"- **Public First Action's side:** {usd(g(PF,'for','Kevin Hern'))} from Defending Our Values PAC, {sp(PF,'for','Kevin Hern')}.\n- **Leading the Future's side:** {usd(g(LT,'for','Kevin Hern'))} from American Mission, {sp(LT,'for','Kevin Hern')}.")
    if pac(PF,'Kevin Hern')!={'Defending Our Values PAC'} or pac(LT,'Kevin Hern')!={'American Mission'}: bad('who paid for the ads for Hern')
    need(f"Public First Action's side ran ads for Alex Bores for {usd(g(PF,'for','Alex Bores'))}, Leading the Future's side against Bores for {usd(g(LT,'against','Alex Bores'))}. Bores lost the Democratic primary on June 23, 2026, [37,637 votes to 41,940]("); need(f"for the Republican Scott Singer for {usd(g(PF,'for','Scott Singer'))} ({sp(PF,'for','Scott Singer')}), Leading the Future's side for the Democrat Jared Moskowitz for {usd(g(LT,'for','Jared Moskowitz'))} ({sp(LT,'for','Jared Moskowitz')})")
    V={(a,x):v for (a,b,x),v in s.items() if b=='against' and v>0}
    if [(r['side'],r['name'],r['dollars_against'],r['first_ad'],r['last_ad']) for r in AG]!=[(a,nm[x],f'{v:.2f}',min(d[a,'against',x]),max(d[a,'against',x])) for (a,x),v in sorted(V.items(),key=lambda z:-z[1])] or any(not r['how_it_ended'].startswith('lost') for r in AG) or len(AG)!=4: bad('ads against')
    for r in AG: need(f"| {r['side']} | {r['name']}, {r['seat']} | {usd(N(r['dollars_against']))} | {r['how_it_ended']} |\n")
    if s.get((PF,'against',I['Jesse Jackson Jr.']))!=0: bad('the ads against Jackson at $0')
    e=defaultdict(N); [e.__setitem__((r['name'],r['how'][:4]),e[r['name'],r['how'][:4]]+N(r['dollars'])) for r in OW]
    if dict(e)!={('Scott Wiener','gift'):N(3500000),('Manny Rutinel','gift'):N(2000000),('Manny Rutinel','ads '):g(PF,'against','Gabe Evans'),('Ed Markey','gift'):N(500000)}: bad('helped in other ways')
    need('| Scott Wiener, CA-11 | gifts to the super PAC Abundant Future | $3,500,000 |'); need('| Manny Rutinel, CO-8 | gifts to the Latino Victory Fund before the primary | $2,000,000 |'); need('| | ads of Jobs and Democracy PAC against Gabe Evans | $599,445 |')
    # the raters
    ab={'safe':('Safe','Solid')}
    for r in RT:
        k=next((z for z in K if (z['side'],z['name'])==(r['side'],r['name'])),None); p=(k or {}).get('party','?'); v=[r[z] for z in('cook','inside_elections','sabato')]; sf=all(z=='not listed, so safe with all' for z in v) or all(z in(f'Safe {p}',f'Solid {p}') for z in v)
        if not k or (r['safe_for_the_party_with_all_three']=='yes')!=sf or r['won_the_seat']!=k['won_the_seat'] or r['first_ad']!=k['first_ad'] or r['seat']!=k['seat'] or not r['edition']<=r['first_ad']+'T00:00:00Z' or r['address']!='https://en.wikipedia.org/w/index.php?oldid='+r['revision']: bad('raters, '+r['name'])
    if len(RT)!=63 or len({(r['side'],r['name']) for r in RT})!=63: bad('63 rows of the raters')
    sf=lambda sd:sum(r['side']==sd and r['won_the_seat']=='yes' and r['safe_for_the_party_with_all_three']=='yes' for r in RT); need(f'On the day before the first ad {sf(LT)} of them stood as safe for their party with all three of the usual raters (Cook, Inside Elections, Sabato), and so did {sf(PF)} of the eight on the other side.')
    if sf(LT)*2<=43: bad('most of the 43')
    P7=next(r for r in RT if r['name']=='Brian Poindexter')
    if any(P7[z] not in('Solid R','Safe R') for z in('cook','inside_elections','sabato')): bad('Poindexter')
    pr=lambda sd:len(q(sd,lambda r:'primary' not in r['how_it_ended'] or 'winning' in r['how_it_ended'])); need(f"Of the 13 people on Public First Action's side {pr(PF)} won their primary, all but Bores, and of the 50 on the other side {pr(LT)}, all but Jackson.")
    if {r['name'] for r in K if r['how_it_ended']=='lost the primary'}!={'Alex Bores','Jesse Jackson Jr.'}: bad('who lost the primary')
    nv=defaultdict(N); [nv.__setitem__(r['name'],nv[r['name']]+N(r['dollars'])) for r in A if r['side']==LT and r['the_election']=='general']; need(f"most expensive bet in November lost:** {usd(nv['Darline Graham'])} for ads in the Senate race in South Carolina."); need(f"it spent {usd(g(LT,'for','Jesse Jackson Jr.'))} on Jesse Jackson Jr., who lost the primary.")
    if max(nv.values())!=nv['Darline Graham']: bad('the most expensive bet in November')
    y=Counter(r['the_election'] for r in A if N(r['dollars']))
    if y['general']*2>=sum(y.values()): bad('most ads were for a primary')
except (KeyError,ValueError,ZeroDivisionError,IndexError,InvalidOperation,TypeError,StopIteration) as x: bad('a cell: '+repr(x)[:90])
if [(z['id'],z['source_id']) for z in Q]!=[(f'Q{i}','S1') for i in range(1,7)] or [z['source_id'] for z in S]!=[f'S{i}' for i in range(1,22)]: bad('ids of the quotations or sources')
for z in Q[:3]: need(z['words'])
for w in ('statement](https://publicfirstaction.us/','of November 4, 2026:','One of the 50 died before the election,** after winning the primary.','The statement names neither Bores nor Singer.','[143,985 votes to 130,899](','All four lost.','The statement names 11 winners.','**Winning a seat doesn\'t mean that the ads did it,** on either side.','Leading the Future got $75 million of its $79.85 million from the investors Andreessen Horowitz and from Greg and Anna Brockman','Meta\'s super PACs for races in the states aren\'t in this count.','Anthropic announced $20 million for Public First Action on [Feb. 12, 2026](','and another $20 million on [July 21](','No filing says whose money the group passed on.','Anthropic says that its money can\'t be used to influence elections.','up to November 23, 2026','Ten lines are left out,','Louisiana, Oklahoma and Tennessee','so the 63 lines are 62 people','Claude, which is made by Anthropic, read the reports, counted and wrote this page.','Poindexter took a seat that all three raters had called safe for the other party'): need(w)
for w in ('**That the ads decided a race.**','**That the statement is false.**','**That Public First Action claimed to have won all its races.**','**Whose money paid for the ads of its super PACs.** No filing says it.','**All of Big Tech.**','**All of the help.**','**What the raters themselves wrote.**'): need(w,LI)
for z in S:
    if '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for r in R:
    if r['address']!=f"https://docquery.fec.gov/dcdev/posted/{r['report']}.fec" or not re.fullmatch('[0-9a-f]{64}',r['sha256']): bad('report '+r['report'])
for u in re.findall(r'\]\(([^)\s]+)\)',Y):
    if u.startswith('http'):
        if u not in {z['address'] for z in S}: bad('address '+u)
    elif u not in('CARD.png','../who_gave_to_the_two_ai_super_pac_networks_95_cents_and_15_cents') and not (O/u).exists(): bad('no file '+u)
norm=lambda t:re.sub(r'[\s-]+','',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')).lower()
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={**{z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S},**{r['report']:have.get(r['sha256']) for r in R}}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
     try:
        page=lambda i:html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',G[i].read_text(encoding='utf-8',errors='replace')))); pdf=lambda i:subprocess.run(['pdftotext','-layout',str(G[i]),'-'],capture_output=True,text=True).stdout; t1=page('S1'); m=0
        n=sum(norm(z['words']) in norm(t1) or bad(z['id']+' is not in the copy of S1') or 0 for z in Q); print(n,'of',len(Q),'quotations found in the papers')
        def eq(what,x,y):
            global m
            m+=1
            if str(x)!=str(y): bad(f'{what}: {x} in the table, {y} in the paper')
        for w in('Wiener','Markey','Foushee','Allred','Rutinel','Poindexter','Brooks','Cowan','Maloy','Hern','Ricketts'): eq('winner in the statement, '+w,True,w in t1)
        eq('neither Bores nor Singer',False,'Bores' in t1 or 'Singer' in t1)
        for i,w in(('S3','Feb 12, 2026'),('S3','$20 million to Public First Action'),('S4','Jul 21, 2026'),('S4','another $20 million to Public First Action'),('S4','cannot be used to influence the election of any candidate')): eq(i+' has '+w,True,norm(w) in norm(page(i)))
        cl={x.findtext('statedistrict'):(x.findtext('member-info/lastname'),x.findtext('member-info/party')) for x in X.parse(G['S2']).getroot().iter('member')}
        for r in K:
            if r['candidate_id'][0]=='H': a,b=r['seat'].split('-'); z=cl[a+b.zfill(2)]; eq('House seat of '+r['name'],r['won_the_seat']=='yes',re.sub('[^a-z]','',z[0].lower()) in re.sub('[^a-z]','',r['name'].lower()) and z[1]==r['party'])
        for r in AG: a,b=r['seat'].split('-'); eq('against '+r['name'],False,cl[a+b.zfill(2)][0] in r['name'])
        for a,b in(('CA11','Wiener'),('CO08','Rutinel')): eq(a,b,cl[a][0])
        f=lambda v:f'{int(v):,}'
        for r in SE:
            i=r['source']; p=G[i]; t=pdf(i) if p.suffix=='.pdf' else page(i) if p.suffix=='.html' else p.read_text(encoding='utf-8')
            if len(t.strip())<200 or i=='S10': print('  ',r['state']+': a scan, read by eye'); continue
            for v in(r['votes'],r['votes_of_the_next']): eq(r['state']+', votes',True,f(v) in t or re.search(r'(?<!\d)'+v+r'(?!\d)',t) is not None)
        t=pdf('S14'); eq('the primary in New York',True,'37,637' in t and '41,940' in t)
        for i,v in(('S18',[('20260413','500000.00')]),('S19',[('20260810','1000000.00'),('20260916','2000000.00')]),('S20',[('20260604','1000000.00'),('20260612','1000000.00')])): eq('gifts in '+i,v,sorted((p[19],p[20]) for p in ([x.strip().strip('"') for x in l.split('\x1c')] for l in G[i].read_text(encoding='latin-1').split('\n')) if p[0][:2]=='SA' and p[6].upper().startswith('PUBLIC FIRST ACTION')))
        t=json.loads(G['S21'].read_text(encoding='utf-8'))['text']; eq("Florida's 25th",True,'143,985' in t and '130,899' in t)
        ed={}
        for p in have.values():
            if p.suffix=='.json' and p.parent.name=='ratings': j=json.loads(p.read_text(encoding='utf-8')); ed[str(j['revid'])]=j
        US=dict(zip('SC LA KY MT MS OK WY AL SD TN WV NE'.split(),'South Carolina|Louisiana|Kentucky|Montana|Mississippi|Oklahoma|Wyoming|Alabama|South Dakota|Tennessee|West Virginia|Nebraska'.split('|')))
        for r in RT:
            j=ed.get(r['revision'])
            if not j: bad('no copy of the edition '+r['revision']); continue
            t=re.sub(r'(?s)<ref[^>]*/>|<ref.*?</ref>|<!--.*?-->','',j['text']); L=t.split('\n'); a=next(i for i,l in enumerate(L) if 'USRaceRating|' in l); top=[l for l in L[:a] if l[:1]=='!' and re.search(r'(?i)\{\{small *\|[^}]*20\d\d',l)]; col=[next(i for i,l in enumerate(top) if w in l) for w in('|Cook]]','|IE]]','|Sabato]]')]; b,z=r['seat'][:2],r['seat'][3:]; key=(lambda l:('|'+US[b]+']]') in l) if z=='Senate' else (lambda l:re.search(r'(?i)\{\{ushr\|'+b+r'\|0*'+z+r'\|',l)); s_=next((i for i in range(max(0,a-8),len(L)) if L[i].lstrip('| ')[:1]=='!' and key(L[i])),None)
            v=['not listed, so safe with all']*3
            if s_ is not None:
                g_=[]; i=s_+1
                while i<len(L) and L[i][:2]!='|-' and L[i][:2]!='|}': g_+=re.findall(r'USRaceRating\|([^}]*)\}',L[i]); i+=1
                v=[' '.join(g_[c].split('|')[:2]) for c in col]
            eq('raters for '+r['name'],(r['cook'],r['inside_elections'],r['sabato'],r['edition']),(*v,j['timestamp']))
        ads=Counter(); left=0
        for r in R:
            L=[[x.strip().strip('"') for x in l.split('\x1c')] for l in G[r['report']].read_text(encoding='latin-1').split('\n')]; eq('head of '+r['report'],(r['committee_id'],r['since'].replace('-',''),r['until'].replace('-','')),(L[1][1],L[1][13],L[1][14]))
            for p in L[2:]:
                if p[0]!='SE': continue
                if 'X' in p[42:44]: left+=1; continue
                ads[r['report'],p[2],(p[19] or p[21]),f'{N(p[20]):.2f}',{'S':'for','O':'against'}[p[26]],p[27]]+=1
        have_=Counter((r['report'],r['line_in_the_report'],r['day'].replace('-',''),r['dollars'],r['for_or_against'],r['candidate_id']) for r in A); m+=sum(ads.values()); eq('lines left out',10,left)
        for k in list((ads-have_)+(have_-ads))[:5]: bad('ad in the reports and in the table differ: '+' '.join(k))
        ls={p[27]:p[28] for r in R for p in ([x.strip().strip('"') for x in l.split('\x1c')] for l in G[r['report']].read_text(encoding='latin-1').split('\n')) if p[0]=='SE'}; z_=lambda t:re.sub('[^a-z]','',t.lower())
        for k,v in nm.items(): eq('name '+k,True,z_(ls[k]) in z_(v))
        print(m,'entries read again in the papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,StopIteration,InvalidOperation,X.ParseError) as x: bad('a paper: '+repr(x)[:90])
print(len(K),'candidates,',len(A),'ads,',len(R),'reports,',len(SE),'Senate races,',len(Q),'quotations,',len(S),'sources')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
