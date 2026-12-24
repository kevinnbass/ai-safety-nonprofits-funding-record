"""Counts this page again out of its tables.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import csv,hashlib,html,json,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append; AUTUMN='2026-09-23'
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
P,G,L,V,FI,Q=(rows('tables/'+n+'.tsv') for n in ('the_givers','the_gifts_to_fiefia','the_two_federal_lists','where_from','the_five','quotations')); S=rows('sources.tsv'); K={s['source_id']:s for s in S}; R,LI=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); X=R+LI
def num(x):
    try: return float(x)
    except ValueError: bad('not a number: '+x[:40]); return 0.0
usd=lambda v:f'${v:,.2f}'.replace('.00',''); W=lambda s:re.sub(r'[^A-Z ]',' ',s.upper()).split()
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
# one person: the same last name, the same first three letters of the first name, the same ZIP code
def words(p): return W(re.sub(r'(?<=[a-z])(?=[A-Z])',' ',p)) if p=='Patrick BrinichLanglois' else W(p)
def same(p,z,l): w=words(p); return l['zip']==z and bool(w) and w[-1] in W(l['last_name']) and any(f[:3]==w[0][:3] for f in W(l['first_name']))
def one(p,z,c,k,late): return [l for l in L if l['campaign']==c and l['kind']==k and (l['day']>'2025-12-31')==late and same(p,z,l)]
s=lambda A,k='dollars':sum(num(a[k]) for a in A); cell=lambda v:'' if not v else f'{v:.0f}'
for p in P:
    n,z=p['person'],p['zip']; want={}
    for c,k in (('Bores','bores'),('Wiener','wiener')):
        g,b,r=one(n,z,c,'gift',False),one(n,z,c,'sent back',False),one(n,z,c,'sent back',True)
        want.update({k+'_first_gift':min((l['day'] for l in g),default=''),k:cell(s(g)-s(b)),k+'_back_day':','.join(sorted({l['day'] for l in r})),k+'_back':cell(s(r))})
    u=[g for g in G if g['name']==n and g['zip']==z and g['day']>=AUTUMN]; want.update(utah_day=','.join(g['day'] for g in u),fiefia=cell(s(u)),city=u[0]['city'] if u else '?')
    want['counted']='' if not(want['bores'] and want['wiener'] and want['fiefia']) else 'no' if n=='Brian Chen' else 'yes'; want['anthropic']='yes' if any(f['person']==n and f['zip']==z and 'anthropic' in f['employer_as_printed'].lower() for f in FI) else ''
    for k,v in want.items():
        if p.get(k)!=v: bad(f'{n}: {k} is {p.get(k)} and not {v}')
if len(P)!=29 or len({p['person'] for p in P})!=29: bad('29 people')
T=[p for p in P if p.get('counted')=='yes']; t=lambda k:s([{'dollars':p[k] or '0'} for p in T])
if len(T)!=18 or any(p['bores']!='7000' or p['bores_back']!='3500' or p['bores_back_day']!='2026-08-06' or p['wiener_back'] for p in T): bad('the 18')
if any(sum(num(l['dollars']) for l in one(p['person'],p['zip'],'Bores','gift',False) if l['election']==e)!=3500 for p in T for e in ('P2026','G2026')): bad('$3,500 for each election')
need(f"| **What the 18 gave** | {usd(t('bores'))} | {usd(t('wiener'))} | {usd(t('fiefia'))} |"); need(f"| **Sent back** | {usd(t('bores_back'))} on August 6, 2026 | nothing more by the reports read here | nothing on the state's list |")
first=[sum(p[k]==d for p in T) for k,d in (('bores_first_gift','2025-10-20'),('wiener_first_gift','2025-10-22'))]; need(f'| {first[0]} of the 18 on October 20, 2025, the first day of the campaign | {first[1]} of the 18 on October 22, 2025, the first day | September 23 to October 23, 2026, by the state\'s list |')
if (min(p['utah_day'] for p in T),max(p['utah_day'] for p in T))!=('2026-09-23','2026-10-23') if T else True: bad('the days in Utah')
if max(max(p['bores_first_gift'],p['wiener_first_gift']) for p in T)>'2025-12-31' if T else True: bad('before Utah')
if [sum(p['anthropic']=='yes' for p in Z) for Z in (T,P)]!=[5,5]: bad('the five')
if any(p['zip'][:2]=='84' for p in P): bad('somebody from Utah')
# the list in Utah
z=lambda g:'His own older account' if 'fiefia for state' in g['name'].lower() else 'California' if re.match(r'9[0-5]\d|96[01]',g['zip']) else 'Utah' if re.match(r'84[0-7]',g['zip']) else None
for g in G:
    w=z(g)
    if (w and g['from']!=w) or (not w and g['from'] not in('Elsewhere','Utah')): bad('from where: '+g['name'])
want=[]
for a in ('Utah','California','Elsewhere','His own older account'):
    b=[g for g in G if g['from']==a and g['day']<AUTUMN]; c=[g for g in G if g['from']==a and g['day']>=AUTUMN]; want.append((a,len(b),s(b),len(c),s(c)))
if [tuple(v.values()) for v in V]!=[(a,str(b),f'{c:.2f}',str(d),f'{e:.2f}') for a,b,c,d,e in want]: bad('where_from.tsv')
Z=R.split('\n'); i=next((k for k,l in enumerate(Z) if l.startswith('| From | Gifts before')),-9)
if Z[i+2:i+7]!=[f'| {a} | {b} | {usd(c)} | {d} | {usd(e)} |' for a,b,c,d,e in want]+['']: bad('the table of places')
need(f'have {len(G)} gifts to Fiefia, from October 4, 2023 to October 25, 2026'); ca=[g for g in G if g['from']=='California' and g['day']>=AUTUMN]
if (min(g['day'] for g in G),max(g['day'] for g in G))!=('2023-10-04','2026-10-25') or len({g['state_id'] for g in G})!=len(G): bad('first and last day of the list')
if any('2026-06-25'<g['day']<AUTUMN for g in G) or not any(g['day']=='2026-06-25' for g in G): bad('the quiet summer')
need(f"The 25 gifts from California since then come from 25 people, {sum(g['city'] in('Berkeley','Berkley') for g in ca)} of them with an address in Berkeley. Four more of the new givers live in Texas and Massachusetts.")
if len(ca)!=25 or {g['name'] for g in ca}!={p['person'] for p in P if p['zip'][0]=='9'} or sorted(p['zip'] for p in P if p['zip'][0]!='9')!=['02144','02144','78130','78701']: bad('the 25 from California and the four')
if sum(g['state_as_printed']=='UT' for g in ca)!=3: bad('three with UT'); 
if sum(g['from']=='Utah' and g['day'] in('2026-10-06','2026-10-20','2026-10-23') for g in G)!=46: bad('46 gifts from Utah')
o=[g for g in G if g['day']>=AUTUMN and g['from']=='Elsewhere' and g['name'] not in {p['person'] for p in P}]
if len(o)!=6 or [g['dollars'] for g in o if g['name'].startswith('Gershon')]!=['5000.00']: bad('the six from outside that are not in the table')
if [(g['day'],g['dollars']) for g in G if g['name'].startswith('Encode')]!=[('2026-01-14','10000.00')]: bad('Encode')
a=lambda p:s([g for g in G if g['from']==p]); need(f"Utah gave Fiefia far more: {usd(a('Utah'))} against {usd(a('California'))} from California.")
# the first days
def crowd(c,day=None): return {(''.join(W(l['last_name'])),(W(l['first_name']) or [''])[0],l['zip']) for l in L if l['campaign']==c and l['kind']=='gift' and l['day']<='2025-12-31' and num(l['dollars'])>0 and (day is None or l['day']==day)}
b1,w1=crowd('Bores','2025-10-20'),crowd('Wiener','2025-10-22'); need(f"gifts of {len(b1)} people stand in Bores' report. Two days later {len(w1)} people stand in [Wiener's]"); need(f"By December 31, 2025, {len(crowd('Bores')&crowd('Wiener'))} people had given to both")
need(f"The FEC's own download has {len(w1)-3} there, three people with small gifts are missing in it.")
q=[l for l in L if l['kind']=='sent back' and l['day']=='2026-08-06']; need(f"{len(q)} lines on one day, and {sum(l['election']=='G2026' for l in q)} of them are marked as money for the general election. Every one of the 18 stands there with $3,500.")
w=[l for l in L if l['campaign']=='Wiener' and l['kind']=='sent back' and l['day']=='2025-10-24' and l['dollars']=='7000.00' and any(same(p['person'],p['zip'],l) for p in T)]
if len(w)!=2: bad('two of the 18 paid Wiener twice')
if [(f['person'],f['report'],f['employer_as_printed']) for f in FI]!=[('Peter Lofgren','1941843','Anthropic'),('Daniel Ziegler','1941843','Anthropic PBC'),('Jan Leike','1941843','Anthropic'),('Rebecca Raible','1941843','Anthropic'),('Todor Markov','1941843','OpenAI'),('Todor Markov','2025487','Anthropic PBC')] or any((f['person'],f['zip']) not in {(p['person'],p['zip']) for p in T} for f in FI): bad('the_five.tsv')
if [(x['id'],x['source_id']) for x in Q]!=[(f'Q{i+1}',x) for i,x in enumerate('S11 S11 S11 S12 S14 S19 S18 S13 S13 S11 S18 S11 S14 S18'.split())] or [x['source_id'] for x in S]!=[f'S{i}' for i in range(1,20)]: bad('ids of the quotations or sources')
for x in Q:
    if x['words'] not in X: bad(x['id']+' does not stand on the page')
for w in ("# The same 18 people gave to the lawmakers behind three AI bills: New York's, California's and Utah's\n","Alex Bores carried New York's AI law in the Assembly. Scott Wiener wrote California's.",'the White House called "unfixable"','Bores and Wiener are Democrats, Fiefia is a Republican.','all three ran for a new seat, and 18 people gave money to every one of them','signed December 19, 2025','signed September 29, 2025','struck on March 6, 2026','| **The seat** | U.S. House | U.S. House | Utah Senate |',"It's legal. Utah has no limit",'every one of the 18 gave Bores $3,500 for the primary and $3,500 for November.','Claude, which is made by Anthropic, counted the lists and wrote this page. People who work at Anthropic are among the 18.','Fiefia won the primary on June 23, 2026.',"There's no gift on the list from June 26 to September 22.","Utah doesn't ask for an employer. But next to the name of Jan Leike its list has 500 Howard Street in San Francisco.",'At least five of the 18 stand there with Anthropic. Four of them already did in','The fifth had OpenAI there and has Anthropic in','by name and ZIP code. The San Francisco Standard wrote',"three months after the primary, and they didn't decide that race.","The next race was still open:","are for the same kind of law","Most of the 119 who gave to both Bores and Wiener don't stand on Utah's list.",'and plans for the next session:'): need(w)
for w in ('No paper read here says that these people agreed on anything, that one person asked them all, or that any of the three lawmakers asked them.','No paper says that anybody advised these 18 on Fiefia.','Encode, gave Fiefia $10,000 itself, on January 14, 2026.','The gifts are legal, and all three campaigns reported them.','No paper ties the $3,500 that came back in August to a gift in September.','Nobody was asked, not the givers',"the days on Utah's list are the campaign's.",'carry 46 gifts from Utah, too',"Three more stand on all three by name, but in Utah with another ZIP code, and they aren't counted: Eli Rose, Antony Kellermann and Jesse Gilbert.","Brian Chen stands on all three with the same ZIP code and isn't counted either","So it's at least 18.","may be two more and aren't counted",'not whose money it is','has the 29 people who gave from September 23 on','Five companies and committees from outside Utah and a couple from New York with $5,000','The 18 gave to others as well','got the second $7,000 back on October 24, 2025','saved on December 12, 2026. The next report is due on January 10, 2027.','For three of the givers from California the list has "UT" as the state.','Fiefia had an opponent from the Democrats in November.','This page leaves them out. 500 Howard Street is an office.','The company itself stands on none of the three lists.'): need(w,LI)
for x in S:
    if x['source_id'] not in('S7','S8') and '('+x['address']+')' not in X: bad('source without a link: '+x['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',x['sha256_of_the_saved_file']): bad('hash of '+x['source_id'])
for u in re.findall(r'\]\(([^\s]+?)\)(?=[\s,.:;)"|]|$)',X):
    if u.startswith('http'):
        if u not in {x['address'] for x in S}: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
if any(re.search(r'anthropic',l['last_name']+l['first_name'],re.I) for l in L) or any('anthropic' in g['name'].lower() for g in G): bad('the company on a list')
for n,z in (('ROSE','94710'),('KELLERMANN','02474'),('GILBERT','02420')):
    if any(not any(l['campaign']==c and n in W(l['last_name']) and l['zip']==z for l in L) for c in('Bores','Wiener')) or not any(W(p['person'])[-1:]==[n] and p['zip']!=z for p in P): bad('another ZIP code: '+n)
if '--papers' in sys.argv:
    D=Path(sys.argv[sys.argv.index('--papers')+1]); have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in D.rglob('*') if p.is_file()}; csv.field_size_limit(10**8)
    norm=lambda t:re.sub(r'[\s-]+','',t.replace('\\n',' ').replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"').replace('\u200b','').replace('\u2011','-')).lower(); M={}
    def file(i):
        p=have.get(K[i]['sha256_of_the_saved_file']) if i in K else None
        if not p: bad('no copy of '+i)
        return p
    def text(i):
        if i not in M:
            p=file(i)
            if p is None: M[i]=''
            elif p.suffix=='.pdf': M[i]=norm(subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,text=True).stdout)
            else: x=p.read_text(encoding='utf-8',errors='replace'); M[i]=norm(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style)\b.*?</\1>','',x))))+norm(html.unescape(x))
        return M[i]
    n=0
    for x in Q:
        if norm(x['words']) in text(x['source_id']): n+=1
        else: bad(x['id']+' is not in the copy of '+x['source_id'])
    print(n,'of',len(Q),'quotations found in the papers')
    # the state's own files
    U={}
    for i in ('S1','S2','S3','S4'):
        p=file(i)
        if not p: continue
        for r in csv.DictReader(open(p,encoding='utf-8-sig',errors='replace',newline='')):
            if 'fiefia' not in (r.get('PCC') or '').lower() or r.get('TRAN_TYPE')!='Contribution': continue
            m=re.match(r'\s*(\d+)/(\d+)/(\d+)',r['TRAN_DATE'] or ''); a=float((r['TRAN_AMT'] or '0').replace(',',''))
            if '[DELETED]' in (r['NAME'] or '') or not m or a==0: U.pop(r['TRAN_ID'],None); continue
            U[r['TRAN_ID']]=(f'{int(m[3])}-{int(m[1]):02}-{int(m[2]):02}',' '.join((r['NAME'] or '').split()),(r['CITY'] or '').strip(),re.sub(r'\D','',r['ZIP'] or '')[:5],f'{a:.2f}',r['ADDRESS1'] or '')
    if {g['state_id']:(g['day'],g['name'],g['city'],g['zip'],g['dollars']) for g in G}!={k:v[:5] for k,v in U.items()}: bad("the gifts are not the state's own")
    if [v[5] for v in U.values() if v[1]=='Jan Leike']!=['500 Howard St']: bad("the address next to Jan Leike's name")
    # the federal reports
    N=set(); E=set()
    for i,c in (('S5','Bores'),('S6','Wiener'),('S7','Wiener'),('S8','Wiener'),('S9','Bores'),('S10','')):
        p=file(i); rep=K[i]['address'].split('/')[-1][:-4] if i in K else ''
        for l in (p.read_text(encoding='utf-8',errors='replace').split('\n') if p else ()):
            f=l.rstrip('\r').split('\x1c')
            if f[0] not in('SA11AI','SB20A') or f[5]!='IND' or (f[42] if len(f)>42 else '')=='X': continue
            day=f'{f[19][:4]}-{f[19][4:6]}-{f[19][6:]}'
            if c: N.add((c,rep,f[2],'gift' if f[0]=='SA11AI' else 'sent back',day,f[17],f'{float(f[20]):.2f}',f[7].strip(),f[8].strip(),f[14].strip(),f[15],f[16][:5]))
            if f[0]=='SA11AI': E.add((f[8].strip()+' '+f[7].strip(),day,f[16][:5],f[23],f[1],rep,f[2]))
    if {tuple(l.values()) for l in L}!=N or len(L)!=len(N): bad('the lines are not those of the federal reports')
    for f in FI:
        if tuple(f.values())[:7] not in E or f['address'] not in {K[i]['address'] for i in ('S5','S10')}: bad("the employer isn't in the report: "+f['person'])
    for i,ws in (('S11',("Bores' work to pass New York's RAISE Act",)),('S13',('Fiefia, R-Herriman',)),('S14',("contributor's name and address as well as the contribution's value and date",'Deposit a check','January 10, 2027')),('S15',('Governor Kathy Hochul signed the RAISE Act on December 19, 2025',)),('S16',('Introduced by Senator Wiener',))):
        for w in ws:
            if norm(w) not in text(i): bad(i+' does not have '+w)
    p=file('S17'); d=json.loads(p.read_text()) if p else {}
    if 'Fiefia' not in d.get('primeSponsorName','') or not any(a['actionDate'][:10]=='2026-03-06' and 'strike enacting clause' in a['description'] for a in d.get('actionHistoryList',[])): bad('H.B. 286 in the record')
print(len(T),'of',len(P),'givers counted;',len(G),'gifts to Fiefia;',len(L),'federal lines;',len(Q),'quotations;',len(S),'sources')
for f in F[:40]: print('FAULT',f)
print('count: '+('FAIL' if F else 'PASS')); sys.exit(bool(F))
