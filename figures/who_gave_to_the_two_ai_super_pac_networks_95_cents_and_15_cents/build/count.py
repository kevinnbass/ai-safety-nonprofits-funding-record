"""Adds up this page's tables again and holds the page against them.  python3 -IB build/count.py --check
With copies of the 50 reports and the pages in a folder: python3 -IB build/count.py --papers FOLDER
With copies of the 36 reports of the four party networks: python3 -IB build/count.py --party FOLDER"""
import hashlib,html,re,subprocess,sys
from collections import defaultdict
from decimal import Decimal as N
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,G,L,P,W,X_,B,E2=(rows('tables/'+n+'.tsv') for n in ('quotations','the_givers','the_lines','the_reports','the_party_networks','the_party_networks_gifts','the_party_networks_reports','two_more_examples')); S=rows('sources.tsv'); A={s['source_id']:s for s in S}; R,LI=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); Y=R+LI
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
us=lambda v:f'${v:,.2f}'.replace('.00',''); LT,PF='Leading the Future','Public First Action'; NAMED,OWN,IN,REF='with a name','own nonprofit','inside','refund or interest'
PACS={'C00916114':(LT,'Leading the Future'),'C00923417':(LT,'Think Big'),'C00916692':(LT,'American Mission'),'C00960328':(LT,'Building the Future'),'C00930503':(PF,'Public First PAC'),'C00928374':(PF,'Jobs and Democracy PAC'),'C00928390':(PF,'Defending Our Values PAC')}
SELF={LT:('LEADING THE FUTURE','THINK BIG','AMERICAN MISSION','BUILDING THE FUTURE'),PF:('PUBLIC FIRST','PUBLIC FIRST PAC','JOBS AND DEMOCRACY PAC','DEFENDING OUR VALUES PAC')}; MOTHER={LT:'BUILD AMERICAN AI',PF:'PUBLIC FIRST ACTION'}
def kind(g,line,n):
    if line[:4]=='SA15' or line[:4]=='SA17' and 'BANK' in n: return REF
    if n in SELF[g]: return IN
    return OWN if re.fullmatch(re.escape(MOTHER[g])+r'(,? INC\.?)?',n) else NAMED
try:
    T=defaultdict(N); by=defaultdict(N); per=defaultdict(N); ids={r['report']:r for r in P}
    if len(ids)!=50 or len(P)!=50: bad('the number of the reports')
    for r in P:
        if PACS.get(r['committee_id'])!=(r['group'],r['super_pac']) or r['address']!=f"https://docquery.fec.gov/dcdev/posted/{r['report']}.fec" or not '2025-07-01'<=r['from']<=r['to']<='2026-11-23' or not re.fullmatch('[0-9a-f]{64}',r['sha256_of_the_file']): bad('report '+r['report'])
        if [(s['address'],s['sha256_of_the_saved_file'],s['what']) for s in S if s['address']==r['address']]!=[(r['address'],r['sha256_of_the_file'],f"{r['super_pac']}, report to the FEC, {r['from']} to {r['to']}")]: bad('source of report '+r['report'])
    for c in PACS:                                   # the reports of one super PAC follow each other without a gap in the time
        d=sorted((r['from'],r['to']) for r in P if r['committee_id']==c); from datetime import date,timedelta
        if any(date.fromisoformat(b[0])-date.fromisoformat(a[1])!=timedelta(1) for a,b in zip(d,d[1:])) or d[-1][1]!='2026-11-23': bad('a gap between the reports of '+c)
    for r in L:
        v=N(r['dollars']); p=ids.get(r['report'])
        if not p or (p['group'],p['super_pac'])!=(r['group'],r['super_pac']) or not p['from']<=r['day']<=p['to'] and r['line'][:4]!='SA15': bad('a line outside its report: '+r['giver']+' '+r['day'])
        if kind(r['group'],r['line'],r['giver'])!=r['kind']: bad('the kind of '+r['giver'])
        T[r['group'],r['kind']]+=v; per[r['report'],r['line'][:4]]+=v
        if r['kind'] in (NAMED,OWN): by[r['group'],r['kind'],r['giver'] if r['kind']==NAMED else MOTHER[r['group']]]+=v
    for r in P:                                      # the lines of every report against the report's own summary page
        i=r['report']; got=(per[i,'SA11']+N(r['small_gifts_without_a_name']),per[i,'SA12'],per[i,'SA15'],per[i,'SA17'])
        if got!=tuple(N(r[k]) for k in ('contributions','transfers','refunds','other_receipts')): bad(f'report {i} adds up to something else')
    if [(g['group'],g['kind'],g['giver'],N(g['dollars'])) for g in G]!=[(*k,v) for g_ in (LT,PF) for k_ in (NAMED,OWN) for k,v in sorted(((k,v) for k,v in by.items() if k[:2]==(g_,k_)),key=lambda x:(-x[1],x[0][2]))]: bad('the givers')
    a,b,c,d=(T[k] for k in ((LT,NAMED),(LT,OWN),(PF,NAMED),(PF,OWN))); small=sum(N(r['small_gifts_without_a_name']) for r in P)
    if (a,b,c,d,small)!=(N('75850000'),N('4000000'),N('4431600'),N('24334052.67'),N('665')) or round(100*a/(a+b))!=95 or round(100*c/(c+d))!=15: bad('the two shares')
    for w in (f"| From givers with a name | {us(a)} | {us(c)} |",f"| From the side's own nonprofit | {us(b)} | {us(d)} |",f"| Together, from outside these super PACs | {us(a+b)} | {us(c+d)} |",f"| **With a name, of every dollar** | **{100*a/(a+b):.2f} cents** | **{100*c/(c+d):.2f} cents** |",f"super PACs, {us(a+b)} from outside**",f"super PACs, {us(c+d)} from outside**",f"These are 16 people and two small PACs, {us(c)} together.",f"The super PACs did. {round(100*d/(c+d))} cents of every dollar",f"({us(T[LT,IN])} and {us(T[PF,IN])})",f"{us(T[LT,REF])} and {us(T[PF,REF])}. They're no gifts.",f"**Small gifts without a name,** {us(small)} in all",f"- **{us(d)} from Public First Action** is $50,000 more",f"Its {us(b)} went to one super PAC, Building the Future, on October 9 and 14, 2026."): need(w)
    for g in G: need(f"| {g['giver']}{'' if g['kind']==NAMED else ' (the side'+chr(39)+'s own nonprofit)'} | {us(N(g['dollars']))} |")
    if [sum(1 for g in G if g['group']==x and g['kind']==NAMED) for x in (LT,PF)]!=[6,18] or sum(', ' in g['giver'] for g in G if g['group']==PF and g['kind']==NAMED)!=16: bad('six, and 16 with two')
    if [(r['super_pac'],r['day'],r['dollars']) for r in L if r['group']==LT and r['kind']==OWN]!=[('Building the Future','2026-10-09','2000000.00'),('Building the Future','2026-10-14','2000000.00')]: bad('October 9 and 14')
    if [r['dollars'] for r in L if r['kind']==OWN and r['group']==PF and r['day']<'2026']!=['50000.00']: bad('the $50,000 of 2025')
    if [(w['super_pac'],w['committee_id'],w['its_nonprofit']) for w in W]!=[('Congressional Leadership Fund','C00504530','American Action Network'),('Senate Leadership Fund','C00571703','One Nation'),('House Majority PAC','C00495028','House Majority Forward'),('Senate Majority PAC','C00484642','Majority Forward')]: bad('the four networks')
    for w in W:
        n=w['super_pac']; g=[x for x in X_ if x['super_pac']==n]; r=sorted((x for x in B if x['super_pac']==n),key=lambda x:x['from']); v=sum(N(x['dollars']) for x in g); t=N(w['all_receipts'])-N(w['transfers_from_affiliates'])-N(w['refunds'])-N(w['bank_interest'])
        if v!=N(w['from_the_nonprofit']) or t!=N(w['from_outside']) or sum(N(x['receipts']) for x in r)!=N(w['all_receipts']): bad('the sums of '+n)
        if {x['its_nonprofit'] for x in g}!={w['its_nonprofit']} or {x['committee_id'] for x in r}!={w['committee_id']}: bad('names in the tables of '+n)
        if r[0]['from']!='2025-01-01' or r[-1]['to']!='2026-11-23' or any(date.fromisoformat(b['from'])-date.fromisoformat(a['to'])!=timedelta(1) for a,b in zip(r,r[1:])): bad('a gap between the reports of '+n)
        for x in g:
            p=[y for y in r if y['report']==x['report']]
            if len(p)!=1 or not p[0]['from']<=x['day']<=p[0]['to'] or x['line'] not in ('SA11AI','SA17'): bad('a gift outside its report: '+n+' '+x['day'])
        need(f"| {n} | {w['its_nonprofit']} | {us(v)} | {us(t)} | {100*v/t:.0f} percent |")
    if sorted(round(100*N(w['from_the_nonprofit'])/N(w['from_outside'])) for w in W)!=[25,27,35,40] or len(X_)!=36 or len(B)!=36 or len({(x['super_pac'],x['transaction']) for x in X_})!=36: bad('25 to 40 percent')
    for x in B+E2:
        if x['address']!=f"https://docquery.fec.gov/dcdev/posted/{x['report']}.fec" or not re.fullmatch('[0-9a-f]{64}',x['sha256_of_the_file']): bad('address or hash of report '+x['report'])
    e={}
    for x in E2: e.setdefault((x['super_pac'],x['its_nonprofit'],x['all_receipts_of_the_super_pac']),[]).append(N(x['dollars']))
    if {k:sum(v) for k,v in e.items()}!={('NRDC Action Votes','NRDC Action Fund','6914535'):N('6014256.63'),('A Stronger Michigan','Center Forward','18093962'):N('17810000')} or len({x['transaction'] for x in E2})!=len(E2): bad('the two examples')
    for (n,o,t),v in e.items(): need(f"{n} got at least {int(100*sum(v)/N(t))} percent of its money from the {o}" if n[0]=='N' else f"{n} at least {int(100*sum(v)/N(t))} percent from {o}")
except (KeyError,ValueError,ArithmeticError,IndexError,TypeError) as x: bad('a cell: '+repr(x)[:80])
if [(q['id'],q['source_id']) for q in Q]!=[(f'Q{i+1}',x) for i,x in enumerate('S1 S2 S2 S3 S4 S4 S4 S5 S6 S8 S9 S9 S12 S13'.split())] or [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,14)]+[f'R{i:02d}' for i in range(1,51)]: bad('ids of the quotations or sources')
for q in Q:
    if q['words'] not in R: bad(q['id']+' does not stand on the page')
SAY="Anthropic announced $20 million for Public First Action on "
for w in ("# Of every dollar that came in from outside, Leading the Future's super PACs show who gave 95 cents. Public First Action's super PACs show who gave 15 cents\n","adds up all 50 reports of both sides up to November 23, 2026","mostly doesn't have to say who gave to it","The nonprofit stands on top of them.","**It does not show that a rule was broken, and it does not show why the group is built this way.**","Claude, which is made by Anthropic, read the reports and wrote this page.","A16Z Capital Management is the venture firm Andreessen Horowitz. Greg Brockman is OpenAI's president, Anna Brockman is his wife.","Before that day it was 100 cents of every dollar.",SAY+"[Feb. 12, 2026](","), and another $20 million on [July 21](","Its money can't be used to influence elections, by its own word:","No filing says whose money the group passed on to its super PACs. This page doesn't say that it was Anthropic's.","That a nonprofit gives to its own super PAC is usual, the share isn't. At the four big party networks the super PAC's own nonprofit gave 25 to 40 percent:","It's not unique.","What the four took in agrees to the cent with [the FEC's summary file](","in a case about Crossroads GPS](","That would explain why there is a nonprofit. It wouldn't explain why the nonprofit pays the super PACs.","If the money of Anthropic can't go to elections, the $24,334,052.67 came from somebody else.","Nothing here shows anybody of the group giving a reason.","**The nonprofit has work of its own.**","16 people gave straight to the super PACs, under their names.","The words before the inner quotation marks are the reporter's, not Cohen's.","Build American AI got $25,500,000 in 2025","Leading the Future gave it $500,000 on October 9, 2025, by [its own report](https://docquery.fec.gov/dcdev/posted/1939734.fec).","This page counts only what went to super PACs.","without what the super PACs of one side gave each other","New here are the two sides added up by the same rule to November 23, 2026."): need(w)
for w in ('**That a rule was broken.**','**That it was built this way so that givers aren\'t named.** The reports show the sums, not why it was built this way.','**Whose money Public First Action passed on.** '+SAY+"Feb. 12, 2026, and another $20 million on July 21, and says that its money can't be used to influence elections.",'**All money in this fight.**','**That one side is better than the other.**','it got $25,500,000 in 2025','**That 15 cents is the lowest of all.** It isn\'t.','**That a name says everything.**','**To whom Building the Future belongs.** It has the same treasurer','Without it the first number would be 100 cents and not 95.','**Everything after November 23, 2026.**'): need(w,LI)
for s in S:
    if s['source_id'][0]=='S' and '('+s['address']+')' not in Y: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for u in re.findall(r'\]\(([^)\s]+)\)',Y):
    if u.startswith('http'):
        if u not in {s['address'] for s in S}: bad('address '+u)
    elif u.startswith('../'):
        if u not in ('../public_first_action_43_million_without_names/','../how_much_of_public_first_actions_money_went_to_politics/','../one_donate_button_for_public_first_action_and_three_super_pacs/'): bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
norm=lambda t:re.sub(r'[\s-]+','',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"').replace('\u2010','-').replace('\u00a0',' ')).lower()
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; Z={}
    for i,s in A.items():
        if i[0]!='S' or i=='S10': continue
        p=have.get(s['sha256_of_the_saved_file'])
        if not p: bad('no copy of '+i); continue
        x=subprocess.run(['pdftotext',str(p),'-'],capture_output=True,text=True).stdout if p.suffix=='.pdf' else p.read_text(encoding='utf-8',errors='replace'); Z[i]=x if p.suffix in ('.xml','.pdf') else html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',x)))
    n=0
    for q in Q:
        if norm(q['words']) in norm(Z.get(q['source_id'],'')): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    print(n,'of',len(Q),'quotations found in the papers'); un=lambda s:s.strip().strip('"').strip(); m=0
    for r in P:                                      # every report read again, line by line and its summary page
        p=have.get(r['sha256_of_the_file'])
        if not p: bad('no copy of report '+r['report']); continue
        f=[[un(x) for x in l.split('\x1c')] for l in p.read_text(errors='replace').split('\n')]; h=f[1]; iso=lambda d:f'{d[:4]}-{d[4:6]}-{d[6:]}'; got=[]
        for l in f:
            if l[0][:2]!='SA' or len(l)<21 or len(l)>42 and l[42].upper()=='X': continue
            got.append((l[0],(l[6].rstrip('.') or f'{l[7]}, {l[8]}').upper(),iso(l[19]),N(l[20])))
        own=[(x['line'],x['giver'],x['day'],N(x['dollars'])) for x in L if x['report']==r['report']]
        if sorted(got)!=sorted(own) or (h[0][:3],h[1],iso(h[13]),iso(h[14]))!=('F3X',r['committee_id'],r['from'],r['to']) or [N(h[k] or 0) for k in (34,35,38,40,30)]!=[N(r[k]) for k in ('contributions','transfers','refunds','other_receipts','small_gifts_without_a_name')]: bad('report '+r['report']+' differs from the page')
        else: m+=1
        if r['report']=='1939734' and [(l[6].upper(),l[19],N(l[20])) for l in f if l[0][:2]=='SB' and len(l)>20 and 'BUILD AMERICAN AI' in l[6].upper()]!=[('BUILD AMERICAN AI','20251009',N('500000'))]: bad('the $500,000 to Build American AI')
    print(m,'of',len(P),'reports as in the FEC\'s files')
    for i,w in (('S1','April 02, 2026, 9:05 AM'),('S3','Andreessen Horowitz'),('S3','president and co-founder, Greg Brockman'),('S4','Public First Action has donated to all three super PACs'),('S6','bringing our total support to $40 million'),('S7','Published Feb 12, 2026'),('S9','who gave $500,000 and is'),('S11','<CYContributionsGrantsAmt>25500000<'),('S11','<ContributorNum>RESTRICTED<'),('S11','Build American AI'),('S12','Crossroads GPS is one such entity'),('S12','Filed: 08/21/2020'),('S11','<TaxPeriodEndDt>2025-12-31<')):
        if norm(w) not in norm(Z.get(i,'')): bad(i+' does not have '+w)
if '--party' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--party')+1]).rglob('*') if p.is_file()}; un=lambda s:s.strip().strip('"').strip(); m=0; T2=defaultdict(N); zf=have.get(A['S10']['sha256_of_the_saved_file']) if 'S10' in A else None; year={}
    if zf:
        import zipfile
        z=zipfile.ZipFile(zf); year={l.split('|')[0]:N(l.split('|')[5] or 0) for l in z.read(z.namelist()[0]).decode('latin1').split('\n') if l.count('|')>10}
    else: bad('no copy of S10')
    for r in B:
        p=have.get(r['sha256_of_the_file'])
        if not p: bad('no copy of report '+r['report']); continue
        f=[[un(x) for x in l.split('\x1c')] for l in p.read_text(encoding='latin1').split('\n')]; h=f[1]; iso=lambda d:f'{d[:4]}-{d[4:6]}-{d[6:]}'; own=next((w['its_nonprofit'].upper() for w in W if w['super_pac']==r['super_pac']),'?'); got=[]
        for l in f:
            if l[0][:2]!='SA' or len(l)<21 or len(l)>42 and l[42].upper()=='X': continue
            if l[6].upper().replace(',','').startswith(own): got.append((iso(l[19]),N(l[20]),l[0],l[2]))
            elif l[0][:4]=='SA17' and re.search(r'\b(BANK|INTEREST|DIVIDENDS?)\b',(l[6]+' '+l[22]).upper()): T2[r['super_pac'],'bank_interest']+=N(l[20])
        for k_,i_ in (('all_receipts',(44,)),('transfers_from_affiliates',(35,)),('refunds',(38,39))): T2[r['super_pac'],k_]+=sum(N(h[i] or 0) for i in i_)
        if (h[0][:2],h[1],iso(h[13]),iso(h[14]),N(h[44]))!=('F3',r['committee_id'],r['from'],r['to'],N(r['receipts'])) or sorted(got)!=sorted((x['day'],N(x['dollars']),x['line'],x['transaction']) for x in X_ if x['report']==r['report']) or N(h[36] or 0) or N(h[37] or 0): bad('report '+r['report']+' differs from the page')
        else: m+=1
    for w in W:
        if any(T2[w['super_pac'],k_]!=N(w[k_]) for k_ in ('all_receipts','transfers_from_affiliates','refunds','bank_interest')): bad('the reports of '+w['super_pac']+' add up to something else')
        if year.get(w['committee_id'])!=N(w['all_receipts']): bad('the summary file differs for '+w['super_pac'])
    q=0
    for x in E2:
        p=have.get(x['sha256_of_the_file']); f=[[un(y) for y in l.split('\x1c')] for l in p.read_text(encoding='latin1').split('\n')] if p else []
        if any(len(l)>20 and l[2]==x['transaction'] and l[1]==x['committee_id'] and x['its_nonprofit'].upper() in l[6].upper() and N(l[20])==N(x['dollars']) and l[19]==x['day'].replace('-','') for l in f): q+=1
        else: bad('example '+x['transaction']+' is not in its report')
        if year.get(x['committee_id'])!=N(x['all_receipts_of_the_super_pac']): bad('the summary file differs for '+x['super_pac'])
    print(m,'of',len(B),'reports of the party networks and',q,'of',len(E2),'gifts of the two examples as in the FEC\'s files')
print(len(P),'reports,',len(L),'lines,',len(G),'givers,',len(Q),'quotations,',len(S),'sources')
for f in F[:40]: print('FAULT',f)
print('count: '+('FAIL' if F else 'PASS')); sys.exit(bool(F))
