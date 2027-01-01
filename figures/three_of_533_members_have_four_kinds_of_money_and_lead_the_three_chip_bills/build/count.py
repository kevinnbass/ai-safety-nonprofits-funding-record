"""Adds up every yes of this page again from its lines and holds the page against it.  python3 -IB build/count.py --check
With copies of the sources and of the PACs' reports in a folder (needs pdftotext): python3 -IB build/count.py --papers FOLDER"""
import csv,hashlib,html,math,re,subprocess,sys
from collections import Counter,defaultdict
from decimal import Decimal as N,InvalidOperation
from pathlib import Path
from xml.etree import ElementTree as X
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
M,L,T3,B,AI,R,Q=(rows('tables/'+n+'.tsv') for n in('members','lines','the_three','bills','ai_bills','reports','quotations')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI
def need(w,t=T,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
MON='January February March April May June July August September October November December'.split(); day=lambda d:f'{MON[int(d[5:7])-1]} {int(d[8:])}, {d[:4]}'; usd=lambda v:f'${v:,.0f}' if v==int(v) else f'${v:,.2f}'
COL={'people_at_anthropic':'people at Anthropic','anthropac':'AnthroPAC','ari_pac':'ARI PAC','super_pac_ads':'super PAC ads','nonprofit_ads':"the nonprofit's own ads"}; OF={'people at Anthropic':{'S7','S8','report'},'AnthroPAC':{'report'},'ARI PAC':{'report','S8'},'super PAC ads':{'report'},"the nonprofit's own ads":{'S9'}}
try:
    I={m['key']:m for m in M}
    if len(M)!=533 or len(I)!=533: bad('533 members')
    if Counter(m['chamber'] for m in M)!=Counter({'House':433,'Senate':100}): bad('the two houses: '+str(Counter(m['chamber'] for m in M)))
    for r in L:
        if r['key'] not in I or r['kind'] not in OF or r['source'] not in OF[r['kind']] or not '2025-01-01'<=r['day']<='2026-11-23' or not re.fullmatch(r'-?\d+\.\d\d',r['dollars']) or (r['kind']!="the nonprofit's own ads" and not re.fullmatch(r'C\d{8}',r['committee_id'])): bad('line '+' '.join(r.values())[:90])
    for r,k in Counter((r['kind'],r['committee_id'],r['report'],r['line_in_the_report'],r['key']) for r in L).items():
        if k>1: bad('the same line twice: '+' '.join(r))
    def kinds(only):
        f=defaultdict(N)
        for r in L:
            if not only or r['kind_of_committee'] in('campaign committee','ads'): f[r['kind'],r['key'],r['committee_id']]+=N(r['dollars'])
        w={c:defaultdict(N) for c in OF}
        for (c,k,_),v in f.items(): w[c][k]=max(w[c][k],v) if c=='people at Anthropic' else w[c][k]+v
        return w,{c:{k for k,v in w[c].items() if c=="the nonprofit's own ads" or v>=(1000 if c=='people at Anthropic' else N('0.01'))} for c in OF}
    W,Z=kinds(False); _,Z1=kinds(True); num=lambda Z:Counter(sum(k in Z[c] for c in OF) for k in I); H,H1=num(Z),num(Z1)
    for m in M:
        for c,g in COL.items():
            if m[c] not in('yes','') or (m[c]=='yes')!=(m['key'] in Z[g]): bad(f"{m['name']}, {g}: {m[c] or 'no'} in the table, the lines say something else")
        if m['kinds']!=str(sum(m['key'] in Z[g] for g in OF)): bad(f"{m['name']}: {m['kinds']} kinds")
    if [H[i] for i in range(6)]!=[254,148,85,43,3,0]: bad('the ladder: '+str(H))
    for a,b in(('| **People who work at Anthropic**, $1,000 or more to one fund of the member','people at Anthropic'),("| **AnthroPAC**, the company's PAC",'AnthroPAC'),("| **ARI PAC**, the PAC of Americans for Responsible Innovation, Brad Carson's lobbying group",'ARI PAC'),('| **Ads of Public First Action**, the nonprofit that Carson runs, too',"the nonprofit's own ads"),('| **Ads of its super PACs** for the member','super PAC ads')): need(f'{a} | {len(Z[b])} |\n')
    for i,w in((4,'**four:** Tom Cotton, Pete Ricketts, Brian Mast'),(3,'three'),(2,'two'),(1,'one'),(0,'none')): need(f'| {w} | {H[i]} |\n')
    n4=lambda Z:sorted(k for k in I if sum(k in Z[c] for c in OF)>=4)
    if n4(Z)!=['cotton','mast','ricketts'] or n4(Z1)!=['mast','ricketts'] or sum('cotton' in Z1[c] for c in OF)!=3 or H1[5]: bad('who has four kinds')
    need('Cotton has three kinds, Ricketts and Mast have four, and nobody else does'); need(f'{533-H[0]} of the 533 have at least one of the five kinds.',LI)
    lead={b['key'] for b in B}; three=[k for k in I if I[k]['kinds']=='3']; need(f"**{len(three)} other members have three kinds,** and {len(set(three)-lead)} of them led none of the three acts."); k3={k for k in I if int(I[k]['kinds'])>=3}; need(f"{dict(zip(range(7),'None One Two Three Four Five Six'.split()))[len(k3&lead)]} of the six have three kinds or more. Of all 533 members it's {len(k3)}.")
    small=min(v for v in W['people at Anthropic'].values() if v>=1000); need(f'The smallest yes is ${small:,.2f}.'); le=sorted(((v,k) for k,v in W['people at Anthropic'].items() if v<1000),reverse=True); need(f"Six members have something from people there, but less than that: "+', '.join(f"{I[k]['name']} {usd(v)}" for v,k in le[:-1])+f" and {I[le[-1][1]]['name']} {usd(le[-1][0])}.")
    if len(le)!=6: bad('six members with less')
    old=[r for r in L if 'C00873356' in r['note']]; new={k for k in I if sum(N(r['dollars']) for r in L if r['kind']=='ARI PAC' and r['key']==k and r not in old)>0}
    if len(old)!=6 or any(r['day']>'2025-04-01' for r in old) or Z['ARI PAC']-new!={'cruz'}: bad('the older PAC')
    # the three
    BY={b['key']:b for b in B}; K3=('cotton','ricketts','mast'); g=lambda k,c:sorted((r for r in L if r['key']==k and r['kind']==c),key=lambda r:r['day']); s=lambda q:sum(N(r['dollars']) for r in q); span=lambda q:day(q[0]['day'])+(' to '+day(q[-1]['day']) if q[0]['day']!=q[-1]['day'] else ''); row=lambda t,f:need(f'| {t} | '+' | '.join(f(k) for k in K3)+' |\n'); pac=lambda k,c:f'{usd(s(g(k,c)))}, {span(g(k,c))}' if g(k,c) else 'none'
    row('Led',lambda k:f"{BY[k]['act']} in the {BY[k]['house']}, {BY[k]['bill']}"); row('since',lambda k:day(BY[k]['introduced'])); row('People at Anthropic',lambda k:span(g(k,'people at Anthropic'))); row('of that at the own campaign',lambda k:usd(s([r for r in g(k,'people at Anthropic') if r['kind_of_committee']=='campaign committee']))); row('AnthroPAC',lambda k:pac(k,'AnthroPAC')); row('ARI PAC',lambda k:pac(k,'ARI PAC')); row('Ads of its super PACs',lambda k:pac(k,'super PAC ads'))
    row("Public First Action's own ads",lambda k:(lambda q:f"at least {usd(N(q[0]['dollars']))}, {day(q[0]['day'])} to {day(re.search(r'until ([0-9-]+)',q[0]['note'])[1])}" if q else 'none')(g(k,"the nonprofit's own ads"))); need('| For the package | its sponsor | its first cosponsor | moved to pass it in the House |\n')
    if [tuple(r.values()) for r in T3]!=[('Tom Cotton','Chip Security Act','S. 1705','Senate','brought the package into the Senate'),('Pete Ricketts','MATCH Act','S. 4281','Senate',"the package's first cosponsor"),('Brian J. Mast','AI OVERWATCH Act','H.R. 6875','House','moved the package in the House')]: bad('the three')
    big=sorted(((N(r['dollars']),r['key'],r['day'],r['kind_of_committee']) for r in L if r['kind']=='people at Anthropic'),reverse=True); need('On October 5, 2026, somebody who works at Anthropic gave $100,000 to a joint fund of Ricketts.')
    if big[0]!=(N(100000),'ricketts','2026-10-05','joint fundraising committee') or big[1][0]>=100000: bad('the biggest gift')
    f1=lambda k,c:g(k,c)[0]['day']; first=min(r['day'] for r in L if r['key']=='cotton'); after=[r for k in K3 for r in g(k,'people at Anthropic') if r['day']>BY[k]['introduced']]
    if first<=BY['cotton']['introduced'] or any(f1(k,'ARI PAC')>=BY[k]['introduced'] for k in('mast','ricketts')) or len(after)*2<=sum(len(g(k,'people at Anthropic')) for k in K3) or max(r['day'] for r in L if r['key'] in K3)>='2026-11-30': bad('the days')
    if (s(g('cotton','ARI PAC')),len(g('cotton','ARI PAC')),g('cotton','ARI PAC')[0]['kind_of_committee'])!=(1500,1,'joint fundraising committee'): bad("Cotton's fourth kind")
    # the six
    if [(b['bill'],b['key'],b['house']) for b in B]!=[('S. 1705','cotton','Senate'),('H.R. 3447','huizenga','House'),('H.R. 6875','mast','House'),('S. 4456','banks','Senate'),('H.R. 8170','baumgartner','House'),('S. 4281','ricketts','Senate')]: bad('the six sponsors')
    for b in B:
        if b['kinds']!=I[b['key']]['kinds'] or b['sponsor']!=I[b['key']]['name'] or I[b['key']]['chamber']!=b['house'] or (b['the_essay_links_to_it']=='yes')!=(b['house']=='House') or I[b['key']]['leads_one_of_the_three']!=f"{b['act']}, {b['bill']}": bad('sponsor '+b['bill'])
        need(f"| {b['act']} | {b['house']}, {b['bill']} | {b['sponsor'].replace('Brian J. Mast','Brian Mast')} | {day(b['introduced'])} | {b['kinds']} |\n")
    if {k for k in I if I[k]['leads_one_of_the_three']}!=lead: bad('who leads one of the three')
    need(f"Two of them were led by Bill Huizenga ({['none','one','two','three'][int(I['huizenga']['kinds'])]} of the five kinds) and Michael Baumgartner ({['none','one','two','three'][int(I['baumgartner']['kinds'])]}).")
    # the lot
    led={r['key'] for r in AI}; rep=lambda c:sum(m['party']=='R' and m['chamber']==c and m['key'] in led for m in M); a,b=rep('Senate'),rep('House'); need(f'{a} in the Senate and {b} in the House ('); all_=math.comb(a,3)*math.comb(b,3)
    if any((m['leads_an_ai_bill']=='yes')!=(m['key'] in led) for m in M) or len(AI)!=548 or len({r['bill'] for r in AI})!=548: bad('who leads a bill on AI')
    need(f'once in {all_/(math.comb(a-2,1)*math.comb(b-1,2)):,.0f} draws.'); need(f"it's once in {all_/(math.comb(a-1,2)*math.comb(b-1,2)):,.0f}. Nobody deals out bills by lot")
except (KeyError,ValueError,ZeroDivisionError,IndexError,InvalidOperation,TypeError) as x: bad('a cell: '+repr(x)[:90])
if [(q['id'],q['source_id']) for q in Q]!=[('Q1','S1'),('Q2','S3'),('Q3','S4'),('Q4','S6'),('Q5','S21'),('Q6','S21'),('Q7','S21'),('Q8','S21'),('Q9','S20'),('Q10','S19'),('Q11','S19'),('Q12','S21'),('Q13','S21')] or [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,22)]: bad('ids of the quotations or sources')
for q in Q: need(q['words'])
for w in ('**Nothing here says that anybody planned it together.**','No filing says whose money paid for the ads.','Anthropic announced $20 million for Public First Action on [Feb. 12, 2026](','and another $20 million on [July 21](','On December 20, 2026, Tom Cotton brought them into the Senate in a package of its own','each of them rewritten','The House passed it 331 to 0, and it went to the President on the same day.','among the cosponsors of the package are Chuck Schumer and Elizabeth Warren','**OpenAI supports the three bills, too.**',"**The essay's links go to the House versions.**",'**Giving to somebody whose bill you like is legal,**','that\'s a measure of how rare it is and no proof of anything','Claude, which is made by Anthropic, read the reports, counted and wrote this page.','are 548 of the 119th Congress','His fourth kind is one gift of $1,500 from ARI PAC, and it went to a joint fund.','$11,860 for a Ricketts ad stand in two reports','Without them Ted Cruz wouldn\'t have this kind','page H8129','**The group did it openly.**','Cotton\'s bill is older than all of Cotton\'s money here.','The reports end a week before the essay','stand in the ads for six of them, too: Moolenaar, Rogers, Shreve, Davidson, Biggs and Baird. Of the 18 ads read here, only Cotton\'s names one of the three acts on the screen. Three more aren\'t read here, among them the one for Jim Banks, who led the AI OVERWATCH Act in the Senate.','A joint fund shares what it gets','the biggest single gift from anybody there that we have for the 533',f"It also ran ads for {len(Z[COL['nonprofit_ads']]-{'cotton','mast'})} other members",'In Cotton\'s ad one of the two readings hears "CHIPS Security Act".','Chris Stewart runs Public First Action together with Carson.'): need(w)
for w in ('**That anybody planned it together.**','**That money moved a bill or a vote,**','**Whose money paid for the ads.**','**That the chance number proves something.**','331 to 0'): need(w,LI)
for s in S:
    if '('+s['address']+')' not in Y: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for r in R:
    if r['address']!=f"https://docquery.fec.gov/dcdev/posted/{r['report']}.fec" or not re.fullmatch('[0-9a-f]{64}',r['sha256']): bad('report '+r['report'])
if {r['report'] for r in L if r['source']=='report'}!={r['report'] for r in R} or len(R)!=24: bad('the reports of the PACs')
for u in re.findall(r'\]\(([^)\s]+)\)',Y):
    if u.startswith('http'):
        if u not in {s['address'] for s in S}|{'https://github.com/kevinnbass/chip-rules-record/tree/main/figures/two_votes_on_ai_and_what_amodei_asked_for'}: bad('address '+u)
    elif u not in('CARD.png','../how_much_of_public_first_actions_money_went_to_politics') and not (O/u).exists(): bad('no file '+u)
norm=lambda t:re.sub(r'[\s-]+','',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')).lower()
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; A={**{s['source_id']:have.get(s['sha256_of_the_saved_file']) for s in S},**{r['report']:have.get(r['sha256']) for r in R}}
    for i,p in A.items():
        if not p: bad('no copy of '+i)
    if all(A.values()):
     try:
        page=lambda i:html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',A[i].read_text(encoding='utf-8',errors='replace')))); cr=subprocess.run(['pdftotext','-raw',str(A['S3']),'-'],capture_output=True,text=True).stdout; txt={i:page(i) for i in('S1','S4','S5','S6','S18','S19','S20')}; txt['S3']=cr; txt['S21']=A['S21'].read_text(encoding='utf-8')
        n=sum(norm(q['words']) in norm(txt[q['source_id']]) or bad(q['id']+' is not in the copy of '+q['source_id']) or 0 for q in Q); print(n,'of',len(Q),'quotations found in the papers')
        m=0
        def eq(what,x,y):
            global m
            m+=1
            if str(x)!=str(y): bad(f'{what}: {x} in the table, {y} in the paper')
        ts=lambda p:list(csv.DictReader(p.read_text(encoding='utf-8').splitlines(),delimiter='\t')); pf=[(r['member_named'],r['picture_reading_2_closing_card_lines'].replace(' /','').upper()) for r in ts(A['S21'])]; eq("Mast's last screen",sorted(['Brian J. Mast','John R. Moolenaar','Mike Rogers','Jefferson Shreve','Warren Davidson','Sheri Biggs','James R. Baird']),sorted(a for a,b in pf if 'KEEP ADVANCED CHIPS FROM GOING TO OUR ENEMIES' in b)); eq("Cotton's last screen",['Tom Cotton'],[a for a,b in pf if re.search('CHIP SECURITY ACT|OVERWATCH|MATCH ACT',b)]); eq('ads that could be read',(18,3,1),(sum(bool(b.strip()) for _,b in pf),sum(not b.strip() for _,b in pf),sum(a=='Jim Banks' and not b.strip() for a,b in pf)))
        raw=A['S1'].read_text(encoding='utf-8',errors='replace'); c=raw[raw.index('I urge Congress to pass'):][:1200]; eq('links of the essay',['8170','6875','3447'],re.findall(r'119th-congress/house-bill/(\d+)',c)[:3])
        for i,w in(('S5','Feb 12, 2026'),('S5','$20 million to Public First Action'),('S6','Jul 21, 2026'),('S6','another $20 million to Public First Action'),('S18','Brad Carson'),('S19','Blackburn'),('S19','Feb 12'),('S20','Jul 17'),('S20','Rep. Brian Mast'),('S3','H8129')):
            if norm(w) not in norm(txt[i]): bad(i+' does not have '+w)
        SM=ts(A['S10']); BIO={r['bioguide']:r['member_key'] for r in SM}; eq('the members',sorted((k['key'],k['name'],k['party'],k['chamber'],k['state']) for k in M),sorted((r['member_key'],r['name'],r['party'],r['chamber'],r['state']) for r in SM))
        for b in B:
            x=X.parse(A[b['source']]).getroot().find('bill'); eq(b['bill'],(b['key'],b['introduced'],b['bill'].replace('.','').replace(' ','')),(BIO[x.findtext('sponsors/item/bioguideId')],x.findtext('introducedDate'),x.findtext('type')+x.findtext('number')))
        x=X.parse(A['S2']).getroot().find('bill'); eq('S. 6088',('cotton','ricketts','2026-12-20'),(BIO[x.findtext('sponsors/item/bioguideId')],BIO[x.findtext('cosponsors/item/bioguideId')],x.findtext('introducedDate'))); co={BIO.get(i.findtext('bioguideId')) for i in x.findall('cosponsors/item')}; ac=' '.join((i.findtext('actionDate') or '')+' '+(i.findtext('text') or '') for i in x.findall('actions/item'))
        for w in('2026-12-21 Presented to President.','331 - 0','2026-12-21 Mr. Mast moved to suspend the rules and pass the bill.','2026-12-20 Passed Senate'): eq(w,True,w in ac)
        eq('Schumer and Warren',True,{'schumer','warren'}<=co)
        own=defaultdict(set); [own[r['committee_id']].add((r['member_key'],r['kind'])) for r in ts(A['S11'])]
        st=Counter((r['member_key'],r['date'],f"{float(r['usd']):.2f}",r['committee_as_filed_id'],r['filing_file'] or r['donor_filing_file'],r['filing_tran'] or r['donor_filing_tran']) for r in ts(A['S7']) if r['date']>='2025-01-01' and (r['filing_file'] or r['donor_filing_file'])); mine=Counter((r['key'],r['day'],r['dollars'],r['committee_id'],r['report'],r['line_in_the_report']) for r in L if r['source']=='S7'); eq('the lines of the study',sum(mine.values()),sum(st.values())); m+=sum(mine.values())
        for k in list((st-mine)+(mine-st))[:5]: bad('line of the study: '+' '.join(k))
        bk=defaultdict(list)
        for l in A['S8'].read_text(encoding='latin-1').split('\n'):
            p=l.split('|')
            if len(p)==21: bk[p[0],p[16]].append((f'{p[13][4:]}-{p[13][:2]}-{p[13][2:4]}',N(p[14])*(-1 if p[5] in('20Y','21Y','22Y','22Z') else 1),p[17],bool(re.search('ANTHROPIC|ANTROPIC|ANTRHOPIC',(p[11]+p[12]).upper()))))
            elif len(p)==22: bk[p[15],p[17]].append((f'{p[13][4:]}-{p[13][:2]}-{p[13][2:4]}',N(p[14]),p[18],p[0]=='C00873356'))
        for r in L:
            if r['source']=='S8': eq('bulk line '+r['committee_id']+' '+r['line_in_the_report'],True,(r['day'],N(r['dollars']),r['report'],True) in bk[r['committee_id'],r['line_in_the_report']])
            if r['source'] in('S8','report') and r['kind']!='super PAC ads': eq('whose committee, '+r['committee_id'],True,(r['key'],r['kind_of_committee']) in own[r['committee_id']])
        fl={i:[[x.strip().strip('"') for x in l.split('\x1c')] for l in A[i].read_text(encoding='latin-1').split('\n')] for i in {r['report'] for r in R}}; ln={(i,p[2]):p for i,X_ in fl.items() for p in X_[2:] if len(p)>20 and p[0] in('SB23','SE','SA12','SA11AI')}; who={'AnthroPAC':{'C00946111'},'ARI PAC':{'C00893883'},'super PAC ads':{'C00928390','C00928374'}}
        for r in R: h_=fl[r['report']][1]; eq('head of report '+r['report'],(r['committee_id'],r['committee'],r['form'],r['from'].replace('-',''),r['until'].replace('-','')),(h_[1],h_[2],h_[0],h_[13],h_[14]))
        for r in L:
            if r['source']=='report' and r['kind']=='people at Anthropic':
                p=ln.get((r['report'],r['line_in_the_report'])); eq(f"report {r['report']} line {r['line_in_the_report']}",(True,r['day'].replace('-',''),N(r['dollars'])),(bool(p) and p[0] in('SA12','SA11AI') and p[1]==r['committee_id'] and 'ANTHROPIC' in ' '.join(p[21:]).upper(),p[19] if p else '',N(p[20]) if p else ''))
            elif r['source']=='report':
                p=ln.get((r['report'],r['line_in_the_report'])); ok=p and (p[0]=='SE')==(r['kind']=='super PAC ads') and p[1] in who[r['kind']] and (p[0]!='SE' or 'S' in p[20:30]); eq(f"report {r['report']} line {r['line_in_the_report']}",(True,r['day'].replace('-',''),N(r['dollars'])),(bool(ok),p[19] if p else '',N(p[20]) if p else ''))
                if p and p[0]=='SB23' and p[24]: eq('payee '+r['line_in_the_report'],r['committee_id'],p[24])
        # and no gift of the two PACs to a member's fund is missing
        for g_,c in(('AnthroPAC','C00946111'),('ARI PAC','C00893883')):
            miss=[(i,p[2]) for (i,t),p in ln.items() if p[0]=='SB23' and p[1]==c and p[24] in own and len(own[p[24]])==1 and p[19]>='20250101' and (i,t) not in {(r['report'],r['line_in_the_report']) for r in L if r['kind']==g_}]; eq('gifts of '+g_+' that the table lacks',[],miss)
        ad=ts(A['S9']); nn=[r for r in L if r['source']=='S9']; eq("the nonprofit's ads",sorted((r['first_day'],f"{float(r['dollars_low']):.2f}",r['last_day']) for r in ad),sorted((r['day'],r['dollars'],(re.search(r'until ([0-9-]+)',r['note']) or ['',''])[1]) for r in nn)); last=lambda s:re.sub('[^a-z]','',re.sub(r'\b(Jr|Sr)\.?','',s).lower())
        for r in nn: eq('ads for '+r['key'],True,any(a['first_day']==r['day'] and f"{float(a['dollars_low']):.2f}"==r['dollars'] and last(a['member'].split()[0])[:3] in last(I[r['key']]['name']) and a['seat'][:2]==I[r['key']]['state'] for a in ad))
        print(m,'entries read again in the papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,StopIteration,X.ParseError) as x: bad('a paper: '+repr(x)[:90])
print(len(M),'members,',len(L),'lines,',len(AI),'bills,',len(R),'reports,',len(Q),'quotations,',len(S),'sources')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
