"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder (needs pdftotext): python3 -IB build/count.py --papers FOLDER"""
import csv,hashlib,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
ST,OR,LO,KL,WH,Q=(rows('tables/'+n+'.tsv') for n in('the_four_steps','own_reports','lobbying','clients_of_capitol_connection','who_names_the_emergency_office','quotations')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
def need(w,t=T,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
u=lambda v:f'${int(v):,}'; fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"','\ufb01':'fi','\ufb02':'fl','\ufb00':'ff','\ufb03':'ffi'}); norm=lambda t:re.sub(r'[\s-]+','',t.translate(fix)).lower()
QUARTERS=[('2025-04-01','2025-06-30'),('2025-07-01','2025-09-30'),('2025-10-01','2025-12-31'),('2026-01-01','2026-03-31'),('2026-04-01','2026-06-30'),('2026-07-01','2026-09-30')]; MO={'01':'January','03':'March','04':'April','06':'June','07':'July','09':'September','10':'October','12':'December'}
SB=lambda t:bool(re.search(r'\bSB\s*(?:\d+\s*(?:\([^)]*\))?[\s,;&]*(?:and\s+)?)*?\b53\b',t)); OE=lambda t:bool(re.search(r'emergency serv|\bOES\b',t,re.I))
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(21)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(29)] or any(z['source_id'] not in AD for z in Q+LO+OR+KL+WH+ST): bad('ids of the sources or quotations')
    at=lambda w:next(k for k,a in AD.items() if w in a); CAL=[k for k,a in AD.items() if a.endswith('dbwebexport.zip')]
    # the lobbying
    if [(r['firm'],r['from_day'],r['to_day']) for r in LO]!=[(f,*q) for f in('Capitol Connection','Rapier Rocha') for q in QUARTERS] or {r['source_id'] for r in LO}!={CAL[0]}: bad('firms, quarters or source of the lobbying')
    if len({r['report'] for r in LO})!=12 or not all(re.fullmatch(r'3\d{6}',r['report']) for r in LO): bad('numbers of the reports')
    for r in LO:
        if (r['sb_53_in_it']=='yes')!=bool(re.search(r'SB ?53\b',r['subject'])) or r['sb_53_in_it'] not in('yes','no'): bad('SB 53, report '+r['report'])
    c=lambda r:f"{u(r['paid'])} ({r['report']}{', **SB 53**' if r['sb_53_in_it']=='yes' else ''})"; by={(r['firm'],r['from_day']):r for r in LO}; s=lambda f:sum(int(r['paid']) for r in LO if r['firm']==f); a,b=s('Capitol Connection'),s('Rapier Rocha')
    for q,e in QUARTERS: need(f"| {MO[q[5:7]]} to {MO[e[5:7]]} {q[:4]} | {c(by['Capitol Connection',q])} | {c(by['Rapier Rocha',q])} |\n")
    if len(re.findall(r'\n\| [A-Z][a-z]+ to [A-Z][a-z]+ 20\d\d \|',T))!=6: bad('lines of the lobbying')
    need(f'| **Together {u(a+b)}** | **{u(a)}** | **{u(b)}** |'); need(f"- **SB 53** stands in {sum(r['sb_53_in_it']=='yes' for r in LO)} of these {len(LO)} reports. A third firm reported $6,000 in early 2025 for earlier work.")
    if (a,b,a+b)!=(245000,169971,414971): bad('the sums of the two firms')
    # its own reports
    if [(r['from_day'],r['to_day'],r['report']) for r in OR]!=[(*q,n) for q,n in zip(QUARTERS,('3095951','3095979','3103374','3139896','3179266','3225007'))] or {r['source_id'] for r in OR}!={CAL[2]} or any(float(r['lobbyists_of_its_own']) for r in OR): bad('its own reports')
    for r in OR:
        if [int(float(r[c])) for c in('capitol_connection','rapier_rocha')]!=[int(by[f,r['from_day']]['paid']) for f in('Capitol Connection','Rapier Rocha')]: bad('the two records, '+r['from_day'])
    need(f"They have ${sum(float(r['receptions_meals_hotel']) for r in OR):,.2f} more from April to September 2026 for receptions and meals with officials and for two hotel nights of officials who spoke at its staff retreat.")
    if [float(r['receptions_meals_hotel'])>0 for r in OR]!=[False]*4+[True]*2: bad('the quarters with receptions')
    # the clients of the firm
    N=[r['client'] for r in KL]; need(f'From April 2025 to September 2026 the firm had {len(N)} clients, [all of them are here]'); k={r['client']:r for r in KL}
    if len(set(N))!=len(N) or 'SECURE AI PROJECT' not in N or any('anthropic' in x.lower() for x in N) or float(k['OMIDYAR NETWORK']['paid'])!=a or any(not 1<=int(r['reports_of_six'])<=6 or not re.fullmatch(r'\d+\.\d\d',r['paid']) for r in KL) or {r['source_id'] for r in KL}!={CAL[0]}: bad('the clients of the firm')
    # who names the emergency office
    if [r['company'] for r in WH]!=['OpenAI','Google','Meta','Microsoft','Amazon','Anthropic'] or {r['source_id'] for r in WH}!={CAL[1]} or any(r['quarters']!='7' for r in WH): bad('the six companies')
    for r in WH:
        n,d=r['company'],r['quarters_with_the_emergency_office']; z='**' if n=='Anthropic' else ''; need(f"| {z}{n}{z} | {r['quarters']} | {r['quarters_with_sb_53']} | {d if d=='0' else '**'+d+'**'} |\n")
        if (n=='Anthropic')!=(d=='1') or d not in('0','1') or not int(d)<=int(r['quarters_with_sb_53'])<=7: bad('the emergency office, '+n)
    # the four steps
    W={z['words'] for z in Q}
    if [(r['step'],r['what'],r['day'],AD[r['source_id']].split('/')[-1] or AD[r['source_id']].split('/')[-2]) for r in ST]!=[('The law','wrote a letter for SB 53, and its two lobbying firms worked on it','2025-08-18','SB-53-ON-Support_Final-8.14.pdf'),("The lawmakers' staff",'helps to pay for their class on AI','2025-10','artificial-intelligence'),('The emergency office','helps to pay for two AI experts there','2026-06 and 2026-08','artificial-intelligence'),('The inspectors','wrote letters for SB 813 and AB 1405, both signed in September 2026','2026-06-22','AB-1405_ON-Support-Ltr_FINAL.pdf')]: bad('the four steps')
    if any(r['words'] not in W or not any(z['words']==r['words'] and z['source_id']==r['source_id'] for z in Q) for r in ST): bad('words of the four steps')
except (KeyError,ValueError,IndexError,TypeError,StopIteration) as x: bad('a cell: '+repr(x)[:90])
for z in Q:
    if T.count(z['words'])!=1: bad(f"{z['id']} stands {T.count(z['words'])} times on the page")
for w in ("# One donor paid lobbyists for California's AI law, helps to pay for the class for the lawmakers' staff and for the experts in the office that gets the AI companies' reports, and bought Anthropic stock\n",'the philanthropy of Pierre Omidyar, who founded eBay.','| **1. The law,** SB 53 | wrote to the Assembly for it, and two lobbying firms worked on it | August 18, 2025, signed on [September 29](',"| **2. The lawmakers' staff** | helps to pay for their class on AI | since October 2025 |",'| **3. The emergency office** | helps to pay for the two AI experts there | [June](','| **4. The inspectors** that AI companies can hire | wrote letters for both bills | June 22, 2026, [signed](',') in September 2026 |',') 2026 | "The CCST AI Science Residency Program','- **April 1, 2024:**','- **Anthropic endorsed SB 53** on September 8, 2025, three weeks after the letter ([Anthropic](','filed with the bankruptcy court on March 22, 2024, has "Omidyar Network Fund LLC" with **49,992 shares for $1,499,985.** It belongs to a [notice of a sale to come](','On page 2 a short line runs through the name, as if it were crossed out. It\'s the line for the footnotes of the page before:','the 24 buyers add up to the printed total of 29,465,891 shares only with these 49,992. The whole notice has them a second time, at $30.0045 a share.','- **December 17, 2024:**',"- **Since then:** we don't know if it has sold any.",'He names two companies. Of Anthropic he says in the first piece that they thought it would be "one of the better governed".','Mike Kubzansky ran Omidyar Network when it bought the stock.','In the podcast The Philanthropists of [November 5, 2026](',"This is the show's own printed text, with its slips. It's one answer in three pieces","He doesn't speak about the class, about the two experts or about SB 53 by its number.",'The sums are for all of its bills in that quarter and not for SB 53 alone.','The sponsors were three groups:',"Omidyar Network and the Secure AI Project are two of them. Anthropic isn't one.",', section 22757.13).','We searched the lobbying reports of six AI companies since January 2025, with their attachments','Anthropic\'s report 3145971, for January to March 2026, has ',"and they aren't AI companies: Economic Security California Action (",'and Encode, two sponsors of the law, in report 3089274, and the bank JPMorgan Chase (','in report 3228962.','OpenAI\'s reports have the word "Administration"',"- **It isn't the only donor,**","so three companies that aren't Anthropic.",'## The four steps\n','- **Its former head says why it bought the stock,** see above:','**Omidyar Network\'s own reports have the same two firms and the same sums,** quarter by quarter to the dollar (','and nothing for lobbyists of its own.','- **It began before SB 53.** From July to September 2024 Rapier Rocha reported $5,000 from Omidyar Network for ','(report 2978408). SB 1047 was the first try at such a law, and the governor vetoed it. We don\'t know if Omidyar Network was for or against that bill.','- **Nobody says that it picked** the teachers or the experts, and we found nothing on that.','next to the $884,109,327 of the whole list.','Claude, which is made by Anthropic, read the papers and wrote this page.'): need(w)
for w in ('**That Omidyar Network bought the law, the class or the experts.**','**That it did any of this for Anthropic,**',"**That it still has the shares,** and what they're worth today. The papers on this page are of 2024, and its former head spoke of the purchase in November 2026.",'**How much it gave for the class and for the experts.**','**How much of the lobbying was for SB 53.**','**What the lobbyists said.**','**That Anthropic was the only one who talked to the emergency office.**','**Every spoken word of the podcast.**','**That the two sponsors and the donor work together**','**All that it did in Sacramento.**'): need(w,LI)
bare=re.sub(r'\]\([^)]*\)',']',Y); D='(?:January|February|March|April|May|June|July|August|September|October|November|December)'
if set(re.findall(D+r' \d\d?(?:, 20\d\d)?\b',bare))!={'April 1, 2024','March 22, 2024','December 17, 2024','August 18, 2025','September 8, 2025','September 29','June 22, 2026','November 5, 2026'} or set(re.findall(r'\b(?:SB|AB) \d+',bare))!={'SB 53','SB 813','AB 1405','SB 52','SB 361','SB 1047'}: bad('a day or a bill on the page')
if set(re.findall(D+r' 20\d\d\b',bare))-{'September 2024','April 2025','September 2026','October 2025','January 2025','November 2026','June 2025','September 2025','December 2025','March 2026','June 2026'}: bad('a month on the page')
for z in S:
    if '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values(): bad('address '+a)
    elif a not in('CARD.png','../who_employs_the_two_ai_experts_in_californias_emergency_office') and not (O/a).exists(): bad('no file '+a)
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
     try:
        C={}; m=0
        def text(i):
            if i not in C:
                p=G[i]; C[i]=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,text=True).stdout if p.suffix=='.pdf' else p.read_text(encoding='utf-8') if p.suffix=='.tsv' else html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',p.read_text(encoding='utf-8',errors='replace'))))
            return C[i]
        def eq(what,x,y):
            global m
            m+=1
            if x!=y: bad(f'{what}: {x} on the page, {y} in the paper')
        k=0; NO={}
        for z in Q:
            i=z['source_id']; NO.setdefault(i,norm(text(i)))
            if norm(z['words']) in NO[i]: k+=1
            else: bad(z['id']+' is not in the copy of '+i)
        print(k,'of',len(Q),'quotations found in the papers'); P=lambda w:text(at(w)); has=lambda w,x:norm(x) in norm(P(w))
        tab=lambda i:list(csv.DictReader(text(i).splitlines(),delimiter='\t',quoting=csv.QUOTE_NONE)); B=tab(CAL[0])
        mine={(r['firm'],r['from_day'],r['to_day'],r['report'],r['paid'],r['subject'],r['sb_53_in_it']) for r in LO}; file=set()
        for r in B:
            if r['client'].upper()=='OMIDYAR NETWORK' and float(r['paid_in_the_quarter']) and r['from']>'2025': file.add(('Capitol Connection' if 'CAPITOL' in r['firm'] else 'Rapier Rocha',r['from'],r['to'],r['report'],str(int(float(r['paid_in_the_quarter']))),r['attachment'] or r['subject'],'yes' if SB(r['subject']+' '+r['attachment']) else 'no'))
        eq('the lobbying, line by line',sorted(mine),sorted(file)); K={}
        for r in B:
            if 'CAPITOL' in r['firm'] and r['from']>='2025-04-01': K.setdefault(r['client'],{})[r['report']]=float(r['paid_in_the_quarter'])
        eq('the clients',sorted((r['client'],int(r['reports_of_six']),r['paid']) for r in KL),sorted((n,len(v),f'{sum(v.values()):.2f}') for n,v in K.items())); H={}
        for r in tab(CAL[1]):
            if r['kind']=='its own report': x=H.setdefault(re.match(r'\w+',r['client'])[0].lower(),{}).setdefault(r['from'],[0,0]); t=r['subject']+' '+r['attachment']; x[0]|=SB(t); x[1]|=OE(t)
        for r in WH: v=H[r['company'].lower()]; eq('reports of '+r['company'],(int(r['quarters']),int(r['quarters_with_sb_53']),int(r['quarters_with_the_emergency_office'])),(len(v),sum(x[0] for x in v.values()),sum(x[1] for x in v.values())))
        for n,w,x in(('3145971','Anthropic','Office of Emergency Service re: SB 53'),('3089274','Economic Security','OES: SB 53'),('3089274','Encode','OES: SB 53'),('3228962','JP Morgan','Office of Emergency Services Re: SB 53 Implementation')): eq('report '+n+', '+w,True,any(r['report']==n and w in r['client'] and x in r['subject'] for r in tab(CAL[1])))
        X=tab(CAL[2])
        for r in OR:
            Z=[x for x in X if x['from']==r['from_day']]; z=max(x['amendment'] for x in Z); v=lambda w:sum(float(x['amount']) for x in Z if x['amendment']==z and w in x['line']); eq('its own report of '+r['from_day'],(r['report'],r['capitol_connection'],r['rapier_rocha'],r['lobbyists_of_its_own'],r['receptions_meals_hotel']),(Z[0]['report'],*(f'{v(w):.2f}' for w in('paid to the firm Capitol','paid to the firm Rapier','line A,','line C,')))); eq('receptions, meals, hotel, '+r['from_day'],f"{v('activity expense, 2')+0:.2f}",r['receptions_meals_hotel']); eq('no other payments',0.0,v('line D,'))
        eq('two hotel nights',2,sum(x['amount'] and 'hotel night' in x['line'] for x in X)); eq('the report of 2024',True,any((r['report'],r['firm'],r['from'],r['to'],r['client'],r['paid_in_the_quarter'],r['subject'])==('2978408','Rapier Rocha LLC','2024-07-01','2024-09-30','Omidyar Network','5000','Legislature re SB 1047, AI policy and regulatory frameworks') for r in B)); eq('SB 1047 and the veto',True,has('sb-53-wiener','In the 2024 legislative session, SB 1047 (Wiener) sought to address concerns surrounding frontier models') and has('sb-53-wiener','In vetoing the bill, Governor Gavin Newsom'))
        eq('Administration in the reports of OpenAI',True,any('OpenAI' in r['client'] and 'Administration' in r['subject'] for r in tab(CAL[1])))
        t,n=(re.sub(r'\s+',' ',P(w)) for w in('188450.10241.1.pdf','ftx-notice')); eq('the line of the buyer, both copies',(True,True),tuple('Omidyar Network Fund LLC 49,992 $1,499,985' in x for x in(t,n))); Z=[int(x.replace(',','')) for x in re.findall(r'(?m)^.*?\s(\d{1,3}(?:,\d{3})+)\s+\$\d{1,3}(?:,\d{3})+\s*$',P('188450.10241.1.pdf'))]; eq('a second time in the whole notice',True,'Omidyar Network Fund LLC 49,992 $30.0045' in n); eq('the column of the shares',(24,29465891,True),(len(Z)-1,Z[-1],sum(Z[:-1])==Z[-1] and 49992 in Z)); eq('the sum of the list',True,'$884,109,327' in t and '03/22/24' in t and '22-11068' in t and 'Doc 10241-1' in t)
        eq('the day of the release',True,has('purchases-shares','Apr 1, 2024')); eq('the day of the strategy',True,has('three-important','Dec 17, 2024')); eq('together',True,has('three-important','Together, we are applying')); eq('eBay',True,has('SB-53','founder\'s work at two great California companies, PayPal and eBay')); eq('the letter for SB 53',True,has('SB-53','8/18/2025') and has('SB-53','Chair, Assembly Appropriations Committee'))
        for w in('SB-813','AB-1405'): eq('day of the letter '+w,True,has(w,'June 22, 2026'))
        eq('letters on rents and data brokers',True,has('SB-52-','8/18/2025') and has('SB-361','8/18/2025')); eq('the law was signed',True,has('sb-53-chaptered','[Approved by Governor September 29, 2025.')); t=norm(P('sb-53-chaptered')); eq('section 22757.13',True,t.index('22757.13.(a)')<t.index(norm('within 15 days of discovering the critical safety incident')))
        t=P('philanthropists') if any('philanthropists' in a for a in AD.values()) else text(at('podcasts.apple.com')); i,j,l,n=(t.index(x) for x in('if your goal is the intentional','we would never let Merck','the toolkit rolls out','None of our peer foundations')); eq('the order of the answer',True,i<j<l<n<i+6000); eq('former head',True,'former CEO of' in t and 'became CEO in 2018' in t)
        eq('the experts, June and August',True,has('ccst-launches','July 7, 2026') and has('ccst-places','August 19, 2026')); eq('the day of the endorsement',True,has('anthropic-is-endorsing','Sep 8, 2025'))
        print(m,'entries read again in the papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,StopIteration) as x: bad('a paper: '+repr(x)[:120])
print(len(Q),'quotations,',len(S),'sources,',len(LO),'reports of the two firms,',len(KL),'clients,',len(WH),'AI companies')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
