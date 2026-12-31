"""Adds up the page again out of its own table of gifts.  python3 -IB build/count.py --check      With the states' files: python3 -IB build/count.py --papers FOLDER"""
import collections,csv,datetime,hashlib,html,io,json,re,subprocess,sys,zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.dont_write_bytecode=True; O=Path(__file__).resolve().parent.parent; sys.path.insert(0,str(O/'build')); import lib
F=[]; bad=F.append
def rows(f):
    L=[l.split('\t') for l in (O/f).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(f+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
flat=lambda x:x.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"'); m=lambda v:f'{v:.2f}'; usd=lambda v:f'${float(v):,.2f}'
def tot(q): return round(sum(float(x['dollars']) for x in q),2)
def text(p): return flat(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style)\b.*?</\1>','',Path(p).read_text('utf-8','replace')))))
def forms(v,d):
    a=abs(float(v)); y,k,x=d.split('-')
    return [f'{a:.2f}',f'{a:,.2f}',f'{a:.0f}' if a==int(a) else f'{a:.1f}'],[d,y+k+x,f'{int(k)}/{int(x)}/{y}',f'{k}/{x}/{y}']
def look(p,member,W):
    """the lines of the table in the state's own file: last name, dollars, day and employer have to stand there.  Returns the lines that fail"""
    p=Path(p); md=p.name.startswith('md_')
    if p.suffix=='.json':
        d=json.load(open(p)); d=d.get('data') or d.get('Data'); T=[]
        for w in W:
            t=dict(d[w[0]]); s=str(t.get('TransactionDate') or ''); k=re.fullmatch(r'/Date\((\d+)\)/',s); t['day']=str((datetime.datetime(1970,1,1)+datetime.timedelta(milliseconds=int(k[1]))).date()) if k else s; T.append(json.dumps(t))
    else:
        pad=9 if md else 0; fh=zipfile.ZipFile(p).open(member) if member!='-' else open(p,'rb'); L={}; need={i for w in W for i in range(w[0]-pad,w[1]+pad+1)}; hi=max(need)
        for i,l in enumerate(fh,1):
            if i in need: L[i]=l
            if i>=hi: break
        T=[b''.join(L.get(i,b'') for i in range(w[0]-pad,w[1]+pad+1)).decode('latin-1') for w in W]
    X=[]
    for (a,b,last,v,d,e),t in zip(W,T):
        n=' '.join(t.split()).lower(); A,D=forms(v,d); e=' '.join(e.lower().split()[:2] if md else e.lower().split())
        if not (last.lower() in n and any(re.search(r'(?<![\d.])'+re.escape(z)+r'0*(?![\d,]|\.\d*[1-9])',n) for z in A) and any(re.search(r'(?<!\d)'+re.escape(z)+r'(?!\d)',n) for z in D) and (e=='-' or float(v)<0 or e in n)): X.append((p.name,a,last,v,d))
    return X
def main():
    G,E,C,FF,E8,LM,FC,V,X,Y,Q,U,S=[rows(f'tables/{n}.tsv') for n in ('the_gifts','the_governors','the_companies','the_fund','the_eight_files','the_limits','the_full_limit_in_california','the_twelve','the_states','the_receivers','quotations','the_people')]+[rows('sources.tsv')]
    R,Z=((O/f).read_text(encoding='utf-8') for f in ('README.md','LIMITS.md')); A={s['source_id']:s for s in S}
    def need(w,t=R,k=1):
        if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:100]}')
    M='January February March April May June July August September October November December'.split(); day=lambda d:f"{M[int(d[5:7])-1]} {int(d[8:])}, {d[:4]}"
    # the gifts
    if len(G)!=338 or tot(G)!=2266380.14 or any(not re.fullmatch(r'202[56]-\d\d-\d\d',g['day']) or g['day']<'2025-01-01' or not re.fullmatch(r'-?\d+\.\d\d',g['dollars']) or g['state'] not in lib.NAME or g['source_id'] not in A or not re.fullmatch(r'\d+(-\d+)?',g['line']) for g in G): bad('the gifts')
    if any(g['person'].split()[-1].lower() not in g['name_as_filed'].lower() or g['person'].split()[0][:3].lower() not in g['name_as_filed'].lower() for g in G): bad('a name as filed does not fit the person')
    if sum(lib.company(g['employer_as_filed'])!='Anthropic' for g in G)!=2 or any(not re.search(r'(?i)\ban?thr?opic',g['employer_as_filed']+' '+g['job_as_filed']) for g in G): bad('a gift without Anthropic in the box for the employer or the job')
    P={g['person'] for g in G}; by=lambda p,s=None:[g for g in G if g['person']==p and s in (None,g['state'])]
    if len(P)!=12 or any(len({g['state'] for g in by(p) if tot(by(p,g['state']))>0})<6 for p in P): bad('twelve people with six states or more')
    # the governors
    gov=lambda s:[g for g in G if g['state']==s and lib.WORDS[s] in g['to'].lower()]; IN={}
    if [(e['state'],e['governor'],e['party'],e['in_office_on_december_24']) for e in E]!=lib.GOV: bad('the ten governors')
    for e in E:
        s=e['state']; q=gov(s); IN[s]={p:round(sum(float(g['dollars']) for g in q if g['person']==p),2) for p in {g['person'] for g in q}}; f=(str(len(IN[s])),m(tot(q)),min(g['day'] for g in q),max(g['day'] for g in q),lib.STARTS.get(s,('-',))[0])
        if f!=(e['people_of_the_twelve'],e['dollars_of_the_twelve'],e['first_gift'],e['last_gift'],e['starts']) or (e['starts']=='-')!=(e['in_office_on_december_24']=='yes'): bad('sums of '+e['governor'])
        need(f"| {lib.NAME[s]} | {e['governor']} | {e['party']} | {'yes' if e['starts']=='-' else 'from '+day(e['starts'])} | {e['people_of_the_twelve']} | {usd(e['dollars_of_the_twelve'])} | {day(e['first_gift'])} | {day(e['last_gift'])} | {day(e['primary'])} |")
    n10={p:sum(p in v for v in IN.values()) for p in P}; all10=round(sum(sum(v.values()) for v in IN.values()),2)
    if (all10,min(n10.values()),max(n10.values()),any(v<=0 for w in IN.values() for v in w.values()))!=(1045075.0,2,7,False): bad('$1,045,075, two to seven of the ten')
    # the twelve, the states, the receivers
    if {v['person'] for v in V}!=P or len(V)!=12: bad('the twelve')
    for v in V:
        p=v['person']; f=(str(len({g['state'] for g in by(p) if float(g['dollars'])>0})),str(n10.get(p)),m(sum(w.get(p,0) for w in IN.values())),m(tot(by(p))))
        if f!=(v['states'],v['governors'],v['dollars_to_governors'],v['dollars_to_all']): bad('the line of '+p)
        if any(j not in {g['job_as_filed'] for g in by(p)} for j in v['jobs_as_filed'].split('; ') if j) or any(z not in {g['zip'] for g in by(p)} for z in v['zip_codes'].split()) or not v['zip_codes']: bad('job or ZIP code of '+p)
    T={s:[g for g in G if g['state']==s] for s in {g['state'] for g in G}}; key=lambda g:(g['state'],g['to'].upper())
    if [x['state'] for x in X]!=sorted(T,key=lambda s:-tot(T[s])) or len(X)!=18: bad('the 18 states')
    for x in X:
        q=T.get(x['state'],[]); f=(str(len({g['person'] for g in q})),str(len({g['to'].upper() for g in q})),m(tot(q)))
        if f!=(x['people_of_the_twelve'],x['campaigns_and_groups'],x['dollars']): bad('the state '+x['state'])
        need(f"| {lib.NAME[x['state']]} | {x['people_of_the_twelve']} | {x['campaigns_and_groups']} | {usd(x['dollars'])} |")
    K=collections.defaultdict(list)
    for g in G: K[key(g)].append(g)
    if len(Y)!=len(K) or len(K)!=94 or [(y['state'],y['to'].upper()) for y in Y]!=sorted(K): bad('the 94 receivers')
    for y in Y:
        q=K.get((y['state'],y['to'].upper()),[]); f=('yes' if lib.WORDS.get(y['state'],'?') in y['to'].lower() else 'no',str(len({g['person'] for g in q})),m(tot(q)),min((g['day'] for g in q),default=''),max((g['day'] for g in q),default=''))
        if f!=(y['governor'],y['people_of_the_twelve'],y['dollars'],y['first_gift'],y['last_gift']): bad('receiver '+y['to'])
    if sum(y['governor']=='yes' for y in Y)!=10: bad('ten of the receivers are the governors')
    # the companies and the eight files
    if [c['company'] for c in C]!=lib.COMPANIES+['the eight others together'] or [e['state'] for e in E8]!=lib.EIGHT: bad('the companies')
    o=[c for c in C if c['company'] not in ('Anthropic','the eight others together')]
    if C and ((C[-1]['people'],C[-1]['dollars'])!=(str(sum(int(c['people']) for c in o)),m(tot(o))) or m(sum(float(e['dollars_of_people_who_list_anthropic']) for e in E8))!=C[0]['dollars'] or tuple(C[0].values())!=('Anthropic','33','1481075.00') or tuple(C[-1].values())[1:]!=('364','360378.19')): bad('the sums of the companies')
    for c in C: need(f"| {'**'+c['company']+'**' if c['company'].startswith('the') else c['company'].replace('Musk','Tesla, SpaceX, xAI and Neuralink')} | {c['people']} | {usd(c['dollars'])} |")
    for e in E8:
        if float(e['dollars_of_people_who_list_anthropic'])<sum(IN[e['state']].values())-.005: bad('less from Anthropic than from the twelve: '+e['state'])
        need(f"| {lib.NAME[e['state']]} | {usd(e['dollars_of_people_who_list_anthropic'])} | {usd(e['dollars_of_all_people'])} |")
    if C: need(f"gave {float(C[0]['dollars'])/float(C[-1]['dollars']):.1f} times as much as the people of all these others together")
    need(f"All people together gave the eight governors {usd(sum(float(e['dollars_of_all_people']) for e in E8))}.")
    # the limits
    if [(l['state'],int(l['the_most_for_one_person'])) for l in LM]!=list(lib.LIMIT.items()): bad('the limits')
    for l in LM:
        w=IN[l['state']].values(); L=int(l['the_most_for_one_person'])
        if (l['people_of_the_twelve'],l['exactly_the_whole_limit'])!=(str(len(w)),str(sum(abs(v-L)<.005 for v in w))) or max(w)>L: bad('limit of '+l['state'])
        need(f"| {lib.NAME[l['state']]} | ${L:,}{' in a year' if l['state']=='MA' else ''} | {l['people_of_the_twelve']} | {l['exactly_the_whole_limit']} |")
    need(f"gave to the governor {sum(int(l['people_of_the_twelve']) for l in LM)} times, by person and state. {sum(int(l['exactly_the_whole_limit']) for l in LM)} times it was exactly the whole limit, and nobody was over it."); need('to the governor 43 times, by person and state. 32 times')
    fc=[(f['employer_as_filed'],int(f['people'])) for f in FC]
    if len(fc)<3 or [a for a,_ in fc[-2:]]!=['all who gave the whole limit','all who gave $500 or more'] or sum(b for _,b in fc[:-2])!=fc[-2][1] or dict(fc).get('Anthropic')!=6 or (fc[-2][1],fc[-1][1])!=(27,4160): bad('the whole limit in California')
    need(f"{fc[-1][1]:,} people gave the committee $500 or more. {fc[-2][1]} gave $78,400 or more, and six of them list Anthropic.**"); need('By employer, as they wrote it: '+', '.join(f'{a} {b}' for a,b in fc[:-2])+'.')
    ak=[g for g in gov('AK')]; 
    if (tot(ak),min(g['day'] for g in ak),max(g['day'] for g in ak),len({g['person'] for g in ak}))!=(272000.0,'2026-02-03','2026-03-27',5): bad('Alaska')
    # the fund
    tw={(p.split()[-1],p.split()[0]) for p in P}
    if len(FF)!=6 or tot(FF)!=950000 or any((f['one_of_the_twelve']=='yes')!=((f['last_name'],f['first_name'].split()[0]) in tw) or not '2026-09-01'<=f['day']<='2026-09-30' for f in FF): bad('the fund')
    for f in FF: need(f"| {f['first_name']} {f['last_name']} | {day(f['day'])} | {usd(f['dollars'])} | {f['one_of_the_twelve']} |")
    need(f"six people who list Anthropic gave {usd(tot(FF))} to the DGA Victory Fund, by Minnesota's file. Three of them are among the twelve, with {usd(tot([f for f in FF if f['one_of_the_twelve']=='yes']))}."); need('with $450,000.00.')
    # the people in the ten states
    pp={u['state']:int(u['people_july_1_2025']) for u in U}; pop=sum(pp.get(s,0) for s,*_ in lib.GOV)
    if list(pp)!=[s for s,*_ in lib.GOV]+['USA']: bad('the people in the states')
    need(f"The ten states have {pop:,} of {pp.get('USA',0):,} Americans"); need(f"That's {100*pop/max(pp.get('USA',1),1):.1f} percent."); need('107,160,116 of 341,784,857')
    # the words
    if [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,12)] or [q['source_id'] for q in Q]!='S35 S36 S33 S34 S40'.split()+['S58']*6: bad('ids of the quotations')
    for q in Q:
        if q['id'] not in ('Q3','Q4','Q5') and '"'+q['words']+'"' not in R and '> '+q['words']+'\n' not in R: bad(q['id']+' is not on the page')
    if Q and (Q[2]['words'].replace('we had ','') not in R or '204,757' not in Q[3]['words'] or '36 states' not in Q[4]['words']): bad('employees or 36 states')
    il=[g for g in G if g['state']=='IL' and re.search('(?i)welch|harmon',g['to'])]
    if (tot(il),len({g['person'] for g in il}),{g['day'][:7] for g in il})!=(148123.0,2,{'2026-10'}): bad('the two in Illinois')
    if len({g['person'] for g in G if g['state']=='MA' and re.search('(?i)mariano|spilka',g['to'])})!=8: bad('eight and the two leaders in Massachusetts')
    if round(sum(float(g['dollars']) for g in G if 'porter' in g['to'].lower()),2)!=39200: bad('Porter')
    late={e['state'] for e in E if e['first_gift']>e['primary']}
    if not {'MI','GA','MD','CO'}<=late: bad('after the primary')
    for w in ('# Twelve people who list Anthropic as their employer gave money to the governors of ten states. Almost one in three Americans lives in those ten states\n','Ten of [the winners]','Not every one of them gave to all ten. Each of the twelve gave to at least two of the ten, and one gave to seven. Together it\'s $1,045,075.00','On December 25, 2026 four of the ten were in office','that Pennsylvania, Maryland and Massachusetts elected again','Six start in January 2027: Michigan\'s on','made by Anthropic','The givers here work at the company that makes Claude.','since January 1, 2025 and has one of these companies','[had 204,757]','**Others gave a lot, too.** Chris Larsen, the executive chair of Ripple, gave the governor of Pennsylvania $1,800,000.00 in four gifts','$100,000.00 on June 26, 2025, $100,000.00 on December 3, 2025, $1,000,000.00 on March 24, 2026, as Christian Larsen, and $600,000.00 on October 22, 2026.','Eight of the ten states have a limit','primary and general together.',"That's five of the twelve and one more person.",'the committee\'s own reports to October 17, 2026','A married couple counts as two.','In Alaska a court [struck the limit]','there was none for this election','Five of the twelve gave $272,000.00 to Jonathan Kreiss-Tomkins between February 3 and March 27, 2026.','[vetoed it]','with 117,962 votes to 45,418','by our own count of 90 days, no page of the state prints the day','has no limit for people.','six states or more since January 2025','None of the seven founders is among them.','Eleven of the twelve have given an address around San Francisco, and one gave an address in North Carolina.','In all they gave $2,266,380.14 to 94 campaigns and groups in 18 states:','$148,123.00 in October 2026','Eight gave to the speaker and to the Senate president in Massachusetts','A governor signs a law or vetoes it.',"A full answer of another one of the ten isn't on record here.",'The same six gifts stand in the reports of the Democratic Governors Association [to the IRS]','[says](','Somebody may have put the ten governors together before.','on August 31, 2026','on December 11','each of the 338 lines'): need(w)
    for w in ('**That Anthropic had anything to do with it.**','Nothing here says that Anthropic asked for them or knew of them before.','that isn\'t their own word','**That the twelve agreed on anything.**','**That a gift changed what a governor does.**','**That they picked the winners early.**','all their gifts came after the primary','$39,200.00 to Katie Porter, who lost','[have 30 governors and Republicans 20]','**What a grey state on the map means.**','gave $20,000 to the new governor on August 12, 2026','**All gifts in Maryland and Tennessee.**',"That's why the companies are compared in eight states.",'**That everybody typed the employer.**','"Anthopic", and it\'s a gift of $50,000 in Pennsylvania','The first word of the box decides.','**One exact number for the others.**','**A gift that stands on a quick notice only.**','**That it\'s one person in each case.**','If they were six people, it would be 24.','**Where they live.**','**That anybody gave too much.**','**Gifts after the last report.**',"California's reports end on October 17, 2026."): need(w,Z)
    if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,66)]: bad('ids of the sources')
    for s in S:
        if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']) or not s['address'].startswith('https://'): bad('hash or address of '+s['source_id'])
        if int(s['source_id'][1:])>29 and s['source_id']!='S57' and s['source_id'] not in ('S55','S56') and '('+s['address']+')' not in R+Z: bad('source without a link: '+s['source_id'])
    for u in re.findall(r'\]\(([^)]+)\)',R+Z):
        if u.startswith('http'):
            if u not in {s['address'] for s in S} and u not in ('https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/eight_people_decide_on_massachusetts_ai_bill_and_a_list_with_16_names','https://github.com/kevinnbass/anthropic-political-money-and-network/tree/main/figures/anthropic_gave_to_both_sides_of_the_state_elections'): bad('address '+u)
        elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
    if '--papers' in sys.argv and not F:
        D=Path(sys.argv[sys.argv.index('--papers')+1]); H=json.loads((D/'../hashes.json').read_text()) if (D/'../hashes.json').exists() else {}
        by={}
        for p in sorted(D.rglob('*')):
            if p.is_file(): by[p.name]=p
        P={i:None for i in A}; W={s['sha256_of_the_saved_file']:s['source_id'] for s in S}
        with ProcessPoolExecutor(6) as pool:
            for p,h in zip(by.values(),pool.map(sha,map(str,by.values()))):
                if h in W: P[W[h]]=p
            for i,p in P.items():
                if not p: bad('no copy of '+i)
            if not F:
                J=collections.defaultdict(list)
                for g in G: a=g['line'].split('-'); J[(g['source_id'],g['file_in_the_archive'])].append((int(a[0]),int(a[-1]),g['person'].split()[-1],g['dollars'],g['day'],g['employer_as_filed']))
                L=[pool.submit(look,str(P[a]),b,w) for (a,b),w in J.items()]; CP={s:pool.submit(lib.compare,s,[str(P[i]) for i in lib.FILES[s]]) for s in lib.EIGHT}; FU=pool.submit(lib.full,str(P['S2'])); FD=pool.submit(lib.fund,str(P['S12'])); RP=pool.submit(ripple,[str(P[i]) for i in lib.FILES['PA']])
                for x in L:
                    for z in x.result(): bad('not in the state\'s file: '+' '.join(map(str,z)))
                CP={s:x.result() for s,x in CP.items()}
                for c in C[:-1]:
                    k=c['company']; f=(str(len(set().union(*[CP[s][0][k][1] for s in CP]))),m(sum(CP[s][0][k][0] for s in CP)))
                    if f!=(c['people'],c['dollars']): bad(f'{k} in the states\' files: {f}')
                for e in E8:
                    f=(m(CP[e['state']][0]['Anthropic'][0]),m(CP[e['state']][1]))
                    if f!=(e['dollars_of_people_who_list_anthropic'],e['dollars_of_all_people']): bad('the file of '+e['state']+': '+str(f))
                a,b=FU.result(); f=collections.Counter(lib.company(x) or x for x in a.values())
                if dict(fc)!={**f,'all who gave the whole limit':len(a),'all who gave $500 or more':b}: bad('the whole limit in California\'s file')
                if [(f['last_name'],f['first_name'],f['day'],f['dollars']) for f in FF]!=[tuple(x) for x in FD.result()]: bad('the fund in Minnesota\'s file')
                if RP.result()!=RIPPLE: bad(f'Ripple in Pennsylvania\'s file: {RP.result()}')
        if not F:
            pdf=lambda i:flat(subprocess.run(['pdftotext','-layout',str(P[i]),'-'],capture_output=True,text=True).stdout); norm=lambda t:re.sub(r'\s+','',flat(t)); T={i:norm(pdf(i) if P[i].suffix=='.pdf' else text(P[i])) for i in A if int(i[1:])>=30 and i not in ('S55','S56','S57','S32')}
            for q in Q:
                if norm(q['words']) not in T[q['source_id']]: bad(q['id']+' is not in the copy of '+q['source_id'])
            for s,(d,i,w) in lib.STARTS.items():
                if norm(w) not in T[i]: bad('the day of the new governor of '+lib.NAME[s])
            for e in E:
                k=re.search(re.escape(norm(lib.NAME[e['state']]))+r'\W*PrimaryDate:(\w+?)(\d+),2026Incumbent.*?(?=PrimaryDate:|$)',T['S30'])
                if not k or k[1]+' '+k[2]!=day(e['primary']).split(',')[0] or not re.search(re.escape(norm(e['governor']))+r'\('+e['party'][0]+r'\)\*',k[0]): bad('the winner or the primary of '+e['state'])
            c={r['NAME']:r['POPESTIMATE2025'] for r in csv.DictReader(open(P['S32'],encoding='latin-1'))}
            if any(c['United States' if u['state']=='USA' else lib.NAME[u['state']]]!=u['people_july_1_2025'] for u in U): bad('the Census Bureau\'s file')
            for i,w in (('S41','$39,200'),('S42','$6,000'),('S43','$1,000'),('S44','$4,000'),('S45','$8,325'),('S46','$8,400'),('S47','$725'),('S52','$5,300'),('S53','YES – 117,962'),('S53','NO – 45,418'),('S54','not more than $2,000 each election cycle'),('S54','not more than $4,000 each election cycle'),('S54','does not apply to contributions made to influence the outcome of any election that occurred on or before the effective date'),('S40','Democrats will hold 30 governorships in 2027 to Republicans\' 20'),('S31','Kreiss-Tomkins')):
                if norm(w) not in T[i]: bad(i+' does not have '+w)
            t=P['S65'].read_text('latin-1')
            for f in FF:
                if not re.search(r'Democratic Governors Association\|521304889\|[^|]*'+f['last_name']+r'\|[^\n]*\|Anthropic\|'+str(int(float(f['dollars'])))+r'\|',t): bad('not at the IRS: '+f['last_name'])
    print(len(G),'gifts,',len(P) if isinstance(P,set) else 12,'people,',usd(all10),'to the ten governors,',len(Q),'quotations,',len(S),'sources')
    for f in F: print('  WRONG:',f)
    print('count: '+('PASS' if not F else 'FAIL')); sys.exit(bool(F))
RIPPLE=[(100000.0,'Larsen','Chris','Ripple'),(100000.0,'Larsen','Chris','Ripple'),(600000.0,'Larsen','Chris','Ripple'),(1000000.0,'Larsen','Christian','Ripple, Inc.')]
def ripple(p):
    return sorted((float(a),l,x,e) for a,l,x,e in lib.rows('PA',p) if re.match(r'(?i)\W*ripple',e or ''))
def sha(p):
    x=hashlib.sha256()
    with open(p,'rb') as f:
        while b:=f.read(1<<22): x.update(b)
    return x.hexdigest()
if __name__=='__main__': main()
