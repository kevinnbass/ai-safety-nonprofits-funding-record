"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder (needs pdftotext): python3 -IB build/count.py --papers FOLDER"""
import csv,hashlib,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
TI,FI,MO,Q=(rows('tables/'+n+'.tsv') for n in('the_four_ties','fields','state_money','quotations')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
def need(w,t=T,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
u=lambda v:f'${int(v):,}'
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(34)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(48)] or any(z['source_id'] not in AD for z in Q): bad('ids of the sources or quotations')
    CC,OE="California Council on Science and Technology","Governor's Office of Emergency Services"
    if [(r['from'],r['to'],r['how']) for r in TI]!=[('Omidyar Network',CC,'gave money to'),(CC,OE,'employs two experts and places them in'),('Omidyar Network','Anthropic','in 2024 bought shares of'),('Anthropic',OE,'has to report dangerous incidents to')]: bad('the four ties')
    if [AD[r['source_id']] for r in TI]!=['https://ccst.us/artificial-intelligence/','https://ccst.us/ccst-places-a-new-ai-science-advisor/','https://omidyar.com/update/omidyar-network-purchases-shares-of-anthropic/','https://research.californiacompute.org/raw/legislative/sb-53-chaptered-2025-09-29/']: bad('sources of the four ties')
    # the money of the state
    B=[r for r in MO if r['budget']]; s=sum(int(r['from_the_state']) for r in B)
    if [r['year_of_the_tax_return'] for r in MO]!=['2021','2022','2023','2024'] or [r['budget'] for r in B]!=['2021-22','2022-23','2023-24'] or s!=25000000: bad('the money of the state')
    need(f'The State of California gave it ${s//1000000} million in three budgets:')
    for r in MO:
        a=f"[{r['budget']}]({AD[r['source_of_the_budget']]})" if r['budget'] else ''
        need(f"| {a} | {u(r['from_the_state']) if r['budget'] else ''} | {r['what_for']} | {r['year_of_the_tax_return']}: {u(r['government_grants_in_the_return'])} |")
        if r['budget'] and not 0<=int(r['government_grants_in_the_return'])-int(r['from_the_state'])<400000: bad('budget and tax return, '+r['budget'])
        if AD[r['source_of_the_return']] not in T or r['budget'] and ('20'+r['budget'][5:])[:4]!=str(int(r['budget'][:4])+1): bad('sources, '+r['budget'])
    if any(r[c] for r in MO if not r['budget'] for c in('from_the_state','what_for','source_of_the_budget')) or [r['what_for'] for r in B]!=['not named','policy fellows','policy fellows']: bad('what for, or the year without a budget')
    # the experts by field
    n=lambda f:sum(int(r['experts']) for r in FI if f(r)); em=lambda r:r['office']==OE
    if (n(em),n(lambda r:r['office']=='Department of Technology'),n(lambda r:r['field']=='natural resources'),n(lambda r:r['since'].startswith('planned')),n(lambda r:r['field'].startswith('policy')),len(FI))!=(2,1,1,1,14,7): bad('the experts by field')
    need(f"| **AI,** Office of Emergency Services | {n(em)} advisers, since {' and '.join(r['since'].split()[0] for r in FI if em(r))} 2026 | Omidyar Network and Ralston Family Fund among others |")
    need('| **AI,** Department of Technology | 1 adviser, since June 2026 | the same program ([its page]('); need("| **Natural resources,** the secretary's office | 1 adviser, since January 2026 | \"Placement is in partnership with the Gordon and Betty Moore Foundation.\""); need('| **New technologies,** two state offices | 1 adviser, planned for fall 2026 | '); need(f"| **Policy fellows,** Legislature and state offices | {n(lambda r:r['field'].startswith('policy'))} in 2025, more than 200 in 17 years |")
    if [(r['office'],r['since'],r['who_pays']) for r in FI if r['field']=='AI']!=[(OE,'June 2026',)+(w:=('Omidyar Network and Ralston Family Fund among others',)),(OE,'August 2026')+w,('Department of Technology','June 2026')+w] or [(r['office'],r['experts'],r['since'],r['who_pays']) for r in FI if r['field']!='AI']!=[('Natural Resources Agency, office of the secretary','1','January 2026','in partnership with the Gordon and Betty Moore Foundation'),("Governor's Office of Business and Economic Development and Labor and Workforce Development Agency",'1','planned for fall 2026','not said'),('Legislature','8','2025','State of California and donors'),('state agencies','6','2025','State of California and donors')]: bad('offices, days or payers by field')
    if [AD[r['source_id']].split('/')[3][:16] for r in FI]!=['ccst-launches-ca','ccst-places-a-ne','ccst-launches-ca']+['reports']*4: bad('sources by field')
    if [r['field'] for r in FI]!=['AI']*3+['natural resources','new technologies']+['policy fellows of 2025']*2 or any('picture' in next(z['what'] for z in S if z['source_id']==r['source_id']) for r in FI): bad('names or sources by field')
    lo,hi=(float(x.replace(',','')) for x in re.search(r'"\$([\d,.]+) - \$([\d,.]+) per Month"',T).groups()); need(f"That's {u(lo*12)} to {u(hi*12)} a year.")
except (KeyError,ValueError,IndexError,TypeError,AttributeError) as x: bad('a cell: '+repr(x)[:90])
for z in Q:
    if z['words'] not in T: bad(z['id']+' is not on the page')
for w in ("and both experts worked at METR, which tests the companies' models",'both worked at METR. The first started in June 2026, the second was announced on August 19','the philanthropy of the founder of eBay','everybody who gave in 2025 Omidyar Network','- **March 12, 2026:** METR publishes',"- **May 19, 2026:** METR's [report on the risks inside four AI companies](",'lists the same person among its contributors.','- **June 2026:** the same person starts','- **August 19, 2026:** the council announces','the state\'s budget of 2016 told','in the budget of 2022:','which began in 2026.','It wrote on April 1, 2024','of March 22, 2024 has','out of 29,465,891 shares in all','it\'s Omidyar Network alone.','verified on September 9, 2025. Anthropic itself endorsed it, too.','at "$10,000+", like six others','section 22757.13','section 22757.12',"The law doesn't say if that takes in people on somebody else's payroll.",'of April 1, 2026 has as its first duty','is one of its five authors','the same person starts at the state\'s office',"The council's releases have both names. We leave them out",'The jobs run from January to December 2027','of November 2026:',"It doesn't mention the council.","We don't know who got it.","sits in the Department of Technology. The council's release says where that one worked before, and METR isn't among it",'for 2024 has $1,600,161,912 in "PUBLICLY TRADED SECURITIES"','the Sempra Energy Foundation stands on the [list of those who gave more than $5,000 in ten years](',"We don't know in which year the gift came.",'gave $250,000 in 2020','**For those two the council\'s pages don\'t say that the state pays a part.** But the agreement between the council and the office isn\'t public.','On November 10, 2026 the Carnegie Endowment','One of its 13 authors is one of the two experts','policy fellows, the sister program:',"this author's work on it was done at the University of Oxford",'the adviser reports to a commander of the state','told its utilities commission "to request CCST','- **In 2013,**','letter A-13-070','so here it would be the council and not its donors','**METR takes no money from AI companies,** but free use of their models.','- **In 2008,**','letter I-08-089',"**Whether the two AI experts have reported their pay to the state** isn't known to us.",'**Nothing of it is hidden.**',"**The two advise, they don't decide.**","**How much each donor gave isn't known,**",'It names the policy fellows, and not the AI experts.','(Corrected on Dec. 24, 2026: until then this page and its picture had just under 50,000 shares for all three buyers together.',"Whether it still has them isn't known.",'Claude, which is made by Anthropic, read the papers and wrote this page.'): need(w)
for w in ('**That anybody did something wrong.**','**That the donors chose the experts or asked for something.**','**That Anthropic pays for them.**','**That Omidyar Network still has the shares.**','**How much each donor gave,**','**Who is behind the Ralston Family Fund.**','**What the agreement says.**','**What the two have read so far.**',"**That METR's tests are right or wrong.**",'**That METR sent them.** Both worked there before, and that doesn\'t show that it sent them.','asked for at least ten years of professional experience'): need(w,LI)
for d,a in re.findall(r'\[release of ((?:July|August) \d+)(?:, 2026)?\]\(([^)]+)\)',T):
    if a!={'July 7':'https://ccst.us/ccst-launches-california-ai-science-residency/','August 19':'https://ccst.us/ccst-places-a-new-ai-science-advisor/'}.get(d): bad('release of '+d)
if len(re.findall(r'\[release of (?:July 7|August 19)(?:, 2026)?\]\(',T))!=len(re.findall(r'\[release of',T)) or set(re.findall(r'\bSB \d+',Y))!={'SB 53'} or set(re.findall(r'Opus \d\.\d',Y))!={'Opus 4.6'} or set(re.findall(r'(?:January|February|March|April|May|June|July|August|September|October|November|December) (?:\d+, )?20\d\d',Y))!={'January 2026','March 12, 2026','March 22, 2024','April 1, 2024','April 1, 2026','May 19, 2026','June 2026','July 2026','August 2026','August 19, 2026','September 9, 2025','November 2026','November 10, 2026','December 2027'}: bad('a day, a month, the bill or the model on the page')
for z in S:
    if '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values(): bad('address '+a)
    elif a not in('CARD.png','../brad_carson_no_money_from_the_tech_sector') and not (O/a).exists(): bad('no file '+a)
norm=lambda t:re.sub(r'[\s-]+','',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')).lower()
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
     try:
        C={}; m=0
        def text(i):
            if i not in C:
                p=G[i]; C[i]=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,text=True).stdout if p.suffix=='.pdf' else p.read_text(encoding='utf-8-sig',errors='replace') if p.suffix=='.xml' else '' if p.suffix=='.jpg' else html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',p.read_text(encoding='utf-8',errors='replace'))))
            return C[i]
        k=0
        for z in Q:
            if norm(z['words']) in norm(text(z['source_id'])): k+=1
            else: bad(z['id']+' is not in the copy of '+z['source_id'])
        print(k,'of',len(Q),'quotations found in the papers'); by={z['address'].split('/')[-1] or z['address'].split('/')[-2]:z['source_id'] for z in S if not z['what'].startswith('the same')}; P=lambda n:text(next(z['source_id'] for z in S if n in z['what'] and not z['what'].startswith('the same')))
        def eq(what,x,y):
            global m
            m+=1
            if x!=y: bad(f'{what}: {x} on the page, {y} in the paper')
        for r in MO:
            t=text(r['source_of_the_return']); eq('tax return '+r['year_of_the_tax_return'],(r['government_grants_in_the_return'],r['year_of_the_tax_return']+'-12-31'),(re.search(r'<GovernmentGrantsAmt>(\d+)<',t)[1],re.search(r'<TaxPeriodEndDt>([^<]+)<',t)[1])); eq('whose return','943093624' in t,True)
            if r['budget']:
                b=norm(text(r['source_of_the_budget'])); d=u(r['from_the_state']); eq('budget '+r['budget'],norm(d+(' for the ' if r['budget']=='2021-22' else ' is available for the ')+CC) in b,True)
                eq('what for, '+r['budget'],norm(d+' is available for the '+CC+' to sustain the California Science and Technology Policy Fellowships program') in b,r['what_for']=='policy fellows')
        t=P('Moore Foundation'); eq('securities of the Moore Foundation',re.search(r'PUBLICLY TRADED SECURITIES</StockNm>\s*<EOYBookValueAmt>\d+</EOYBookValueAmt>\s*<EOYFMVAmt>(\d+)<',t)[1],'1600161912'); eq('year',re.search(r'<TaxPeriodEndDt>([^<]+)<',t)[1],'2024-12-31')
        t=P('Bechtel'); a=t[t.index('FUNDS TO SUPPORT TWO CCST SCIENCE FELLOWS'):]; eq('gift of the Bechtel foundation',re.search(r'<Amt>(\d+)<',a)[1],'250000'); eq('year',re.search(r'<TaxPeriodEndDt>([^<]+)<',t)[1],'2020-12-31')
        t=P('annual report 2025-26'); a=t[t.index('2025 Fellows',t.index('What Legislators Are Saying')):t.index('Board Chair Cowhey Steps Down')]; b=a.index('California State Agencies and Offices of the Governor'); eq('policy fellows of 2025',(8,6),(a[:b].count('PhD: '),a[b:].count('PhD: '))); eq('January 2026',norm('In January 2026, CCST marked the beginning of its new Science Residency Program') in norm(t),True)
        t=P('annual report 2024-25'); eq('Sempra','Sempra Energy Foundation' in t and norm('donors who have given greater than $5,000 in the past 10 years') in norm(t),True)
        eq('SB 826','SB 826 (Budget Act of 2016)' in P('with its history') and 'directing the Public Utilities Commission' in P('with its history'),True)
        t=re.sub(r'\s+',' ',P('Senate Floor Analyses')); a=t[t.index('SUPPORT:'):t.index('OPPOSITION:')]; eq('Omidyar Network on the list of supporters',('Omidyar Network' in a,'9/9/2025' in a[:40]),(True,True))
        t=P('review of the Anthropic'); a=re.search(r'author = \{([^}]*)\}',t)[1].split(', '); eq('authors of the review',5,len(a)); c=P('Trust but Verify'); w=[x for x in a if x+' is a PhD student' in c]; eq('one of the five wrote for Carnegie, too',1,len(w)); j=P('release of July 7'); g_=P('release of August 19'); eq('and is the first expert',norm(f'As the AI Science Advisor to the California Governor\'s Office of Emergency Services (Cal OES), {w[0]} will advise') in norm(j),True); y=re.sub(r'\s+',' ',P('Frontier Risk Report')); a=y[y.index('Contributors Writing'):y.index('Thanks also to')]; eq('among the contributors of May 19',w[0] in a,True); eq('its day and the four companies',('DATE May 19, 2026' in y,all(q in y for q in('Anthropic','Google','Meta','OpenAI'))),(True,True)); eq('March 12, 2026','2026-03-12' in next(z['address'] for z in S if 'review of the Anthropic' in z['what']),True)
        i=c.index('Scott Singer'); a=c[i:c.index('Published on',i)]; eq('authors of the Carnegie paper',13,len([x for x in re.split(r',|\n',a) if x.strip()])); eq('work done at Oxford',norm('Work completed at University of Oxford, now at California Office of Emergency Services') in norm(c),True); eq('its day',re.search(r'Published on\s*(\w+ \d+, \d{4})',c)[1],'Nov 10, 2026')
        eq('day of the first release','July 7, 2026' in j,True); eq('day of the second release','August 19, 2026' in g_,True); eq('both from METR',(norm('previously worked on evaluations-based AI governance at METR') in norm(j),norm('joins Cal OES from METR') in norm(g_)),(True,True)); a=j[j.index('Department of Technology (CDT), Justin'):]; eq('the third one, METR',False,'METR' in a[:a.index('I am honored')])
        t=P('ad for the AI Science Advisor'); eq('reports to',norm('this position is expected to report directly to Cal-CSIC Commander') in norm(t),True); eq('ad of April 1','April 1, 2026' in t,True); eq('ten years',norm('At least 10 years of professional experience') in norm(t),True); a=norm(t); eq('its first duty',norm('Key responsibilities of the Science Advisor include:Advise on frontier AI critical safety incident reporting and review') in a,True)
        t=P('ad for the Senior AI Fellow'); eq('the two years',norm('full-time from January 2027 to December 2027') in norm(t),True); t=P('AI Cybersecurity Policy Analyst'); eq('last day of the state job','7/26/2026' in t,True)
        t=norm(P('SB 53, chapter 138')); eq('sections',t.index('22757.12.(a)')<t.index(norm('every three months or pursuant'))<t.index('22757.13.(a)')<t.index(norm('within 15 days of discovering the critical safety incident')),True); eq('letters of the commission',('A-13-070' in P('A-13-070'),norm('CCST') in norm(P('I-08-089'))),(True,True)); t=P('Omidyar Network, April 1'); eq('Omidyar Network and Anthropic','shares in Anthropic' in t,True); t=P('floor report on the budget'); a=t[t.index('Approves $618,000'):][:900]; eq('no council in the item','Council on Science' in a or 'CCST' in a,False)
        print(m,'entries read again in the papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,StopIteration) as x: bad('a paper: '+repr(x)[:120])
print(len(Q),'quotations,',len(S),'sources,',len(FI),'lines of experts,',len(MO),'years of public money')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
