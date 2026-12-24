"""Adds up everything on this page again.
python3 -IB build/count.py --check            everything on the page, from this folder alone
python3 -IB build/count.py --papers FOLDER    looks for every quotation in your own copies of the sources, known by their SHA-256"""
import hashlib,html,re,shutil,subprocess,sys
from datetime import date
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sq=lambda t:re.sub(r'[^0-9a-z]','',t.lower().replace('\ufb01','fi').replace('\ufb02','fl'))
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells')
    return [dict(zip(L[0],r+['']*len(L[0]))) for r in L[1:]]
S=rows('sources.tsv'); A={s['source_id']:s['address'] for s in S}; H={s['source_id']:s['sha256_of_the_saved_file'] for s in S}
Q=rows('tables/quotations.tsv'); W={z['id']:z['words'] for z in Q}
G=rows('tables/gifts.tsv'); AD=rows('tables/ads.tsv'); P=rows('tables/entries_of_the_five_stations.tsv'); MK={r['station']:r['market'] for r in rows('tables/markets.tsv')}; IL=rows('tables/the_irs_list.tsv'); TK=rows('tables/what_it_would_take.tsv')
c=lambda x:round(float(x)*100); usd=lambda x:f'${(x+50)//100:,}'; mil=lambda x:f'${x/1e8:.1f}'
MN='Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.'.split(); dd=lambda s:'' if not s else f'{MN[int(s[5:7])-1]} {int(s[8:])}'
def derived():
    m={}
    for r in AD:
        if not r['member_named']: continue
        x=m.setdefault(r['member_named'],[r['seat'],r['party'],r['on_a_2026_ballot'],[],[],0,0,0]); x[7]+=1; x[5]+=c(r['dollars_low']); x[6]+=c(r['dollars_high'])
        if r['first_day']: x[3].append(r['first_day'])
        if r['last_day']: x[4].append(r['last_day'])
    B=[(k,v[0],v[1],v[2],min(v[3]) if v[3] else '',max(v[4]) if v[4] else '',f'{v[5]/100:.2f}',f'{v[6]/100:.2f}',v[7]) for k,v in sorted(m.items(),key=lambda z:(-z[1][6],z[0]))]
    d={}
    for r in AD:
        if r['member_named']=='Byron Donalds' and r['where_the_row_comes_from']=='TV': x=d.setdefault(MK.get(r['station'].split(' ')[0],'?'),[0,0,0]); x[0]+=1; x[1]+=c(r['dollars_low']); x[2]+=c(r['dollars_high'])
    f={}
    for r in P:
        x=f.setdefault((r['station'],r['city']),[0,'9','',0,0]); x[0]+=1; x[1]=min(x[1],r['day_filed']); x[2]=max(x[2],r['day_filed']); t=(r['buyer_or_candidate_in_the_index']+r['folder_at_the_fcc']).lower(); x[3]+='friends of byron donalds' in t and '2026-07-06'<=r['day_filed']<='2026-07-31'; x[4]+='public first' in t
    return {'tables/ads_by_member.tsv':(['member','seat','party','on_a_2026_ballot','first_day','last_day','dollars_low','dollars_high','rows'],B),
        'tables/donalds_by_market.tsv':(['market','orders','dollars_billed','dollars_ordered'],[(k,v[0],f'{v[1]/100:.2f}',f'{v[2]/100:.2f}') for k,v in sorted(d.items(),key=lambda z:-z[1][2])]),
        'tables/five_stations.tsv':(['station','city','entries','first_filed','last_filed','entries_of_donalds_own_committee_july_6_to_31','entries_of_public_first_action'],[k+tuple(v) for k,v in sorted(f.items())])}
def numbers():
    D=derived(); B=D['tables/ads_by_member.tsv'][1]; K=D['tables/donalds_by_market.tsv'][1]; V=D['tables/five_stations.tsv'][1]; g=sum(c(r['dollars']) for r in G); n={}; m={}
    for r in G: x=m.setdefault((r['committee'],r['reports_to'],r['number_of_the_committee']),[0,'9',0]); x[0]+=1; x[1]=min(x[1],r['day']); x[2]+=c(r['dollars'])
    n['com']='\n'.join(f"| {'['+k[0]+'](https://www.fec.gov/data/committee/'+k[2]+'/?cycle=2026)' if k[1]=='FEC' else k[0]} | {'the election commission' if k[1]=='FEC' else 'the IRS'} | {v[0]} | {dd(v[1])} | {usd(v[2])} |" for k,v in sorted(m.items(),key=lambda z:-z[1][2]))
    n.update(g0=usd(g),g1=mil(g),gn=len(G),sg=f'{100*g/(g+3e9):.1f}',se=f'{300e9/(g+3e9):.1f}',lo=f'{100*g/8.3e9:.0f}')
    n.update(mar='\n'.join(f'| {k} | {o} | {usd(c(h))} |' for k,o,l,h in K),mn=sum(x[1] for x in K),md=usd(sum(c(x[3]) for x in K)),pn=f'{sum(v[2] for v in V):,}',pd=sum(v[5] for v in V))
    n['mem']='\n'.join(f"| {k} ({p}) | {s} | {b} | {dd(a)} | {dd(z)} | {usd(c(l)) if c(h) else 'no sum found'} | {usd(c(h)) if c(h) else 'no sum found'} |" for k,s,p,b,a,z,l,h,_ in B)
    s=[x for x in B if x[2]=='R' and '2026-07-01'<=x[4]<='2026-08-31']; z=[r for r in AD if not r['member_named']]
    n.update(al=usd(sum(c(x[6]) for x in B)),ah=usd(sum(c(x[7]) for x in B)),sn=len(s),sb=sum(x[3]!='no' for x in s),nl=usd(sum(c(r['dollars_low']) for r in z)),nh=usd(sum(c(r['dollars_high']) for r in z)))
    n['tak']='\n'.join(f"| {r['politics_is']} | {r['where_the_number_comes_from']} | {mil(g/int(r['percent'])*100)} million | {mil(g/int(r['percent'])*100-g)} million |" for r in TK)
    for s,k in (('education','edu'),('politics','pol')): n[k]='\n'.join(f"| \"{r['words_of_the_irs']}\" ({r['place_in_the_ruling']}) | {r['what_the_papers_show']} |" for r in IL if r['speaks_for']==s)
    return n
def fill(t):
    n=numbers()
    for _ in 1,2: t=re.sub(r'\{#(\w+)\}',lambda m:str(n[m[1]]),t)
    t=re.sub(r'\{(Q\d+)\}',lambda m:W.get(m[1],'?'),t); return re.sub(r'\]\((S\d+)\)',lambda m:f']({A.get(m[1])})',t)
# --- the checks ---
def plain(p):
    if p.suffix=='.pdf': return subprocess.run(['pdftotext',str(p),'-'],capture_output=True,text=True).stdout
    t=p.read_text(errors='replace'); return html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>',' ',t)))
if len(sys.argv)>2 and sys.argv[1]=='--papers':
    if not shutil.which('pdftotext'): print('pdftotext is missing'); print('FAIL'); sys.exit(1)
    mine={sha(p):p for p in Path(sys.argv[2]).rglob('*') if p.is_file() and p.stat().st_size<5e8}; n=0; no=[]; miss=[]; T={}
    L=[(z['id'],z['sha256_of_the_saved_file'],z['where'],z['words']) for z in Q]+[(f'point {i}',H['S6'],r['place_in_the_ruling'],r['words_of_the_irs']) for i,r in enumerate(IL,1)]
    for i,h,w,x in L:
        p=mine.get(h)
        if not p: no.append(i); continue
        m=re.search(r'page (\d+)',w); k=(p,m[1] if m and p.suffix=='.pdf' else '')
        if k not in T: T[k]=sq(subprocess.run(['pdftotext','-f',m[1],'-l',str(int(m[1])+1),str(p),'-'],capture_output=True,text=True).stdout if k[1] else plain(p) if p.suffix!='.txt' or not p.read_text(errors='replace').lstrip().startswith(('{','[')) else ' '.join(re.findall(r'"(?:text|word)": "([^"]*)"',p.read_text(errors='replace'))))
        if sq(x) in T[k]: n+=1
        else: miss.append(i)
    print(f'{n} of {len(L)} passages found. No copy of the paper: {", ".join(no) or "none"}. NOT FOUND: {", ".join(miss) or "none"}'); print('FAIL' if miss or not n else 'PASS'); sys.exit(bool(miss) or not n)
R=(O/'README.md').read_text().split('\n## Draw the card again\n')[0]; X=(O/'LIMITS.md').read_text()
if (O/'SHA256SUMS').exists():
    SUM=dict(reversed(l.split('  ',1)) for l in (O/'SHA256SUMS').read_text().splitlines()); have={p.relative_to(O).as_posix() for p in O.rglob('*') if p.is_file()}-{'SHA256SUMS'}
    if set(SUM)!=have: bad('SHA256SUMS and the files: '+', '.join(sorted(set(SUM)^have)))
    for f in have&set(SUM):
        if sha(O/f)!=SUM[f]: bad('SHA256SUMS: '+f)
for p in O.rglob('*'):
    if p.is_file() and p.suffix not in ('.png','.pdf','.mp4') and re.search('/(home|mnt|tmp)/',p.read_text(errors='ignore')): bad('a path of a computer in '+p.relative_to(O).as_posix())
for z in 'sources.tsv=d9f3f18fe764 tables/quotations.tsv=3b23bf7dd4c8 tables/gifts.tsv=aa6feb8ea33f tables/ads.tsv=d0e7ee8bcfc6 tables/entries_of_the_five_stations.tsv=0d0429928d04 tables/markets.tsv=38e6ccc14c1a tables/the_irs_list.tsv=c07334b12d6a tables/what_it_would_take.tsv=deb6208475dd data/irs_rr_2004_6.pdf=334bf1ea8a43 data/irs_letter_5228.pdf=a9a5c6dda09c'.split():
    f,h=z.split('=')
    if sha(O/f)[:12]!=h: bad('another content than when this page was made: '+f)
for z in Q:
    if (z['address'],z['sha256_of_the_saved_file'])!=(A.get(z['source_id']),H.get(z['source_id'])): bad('address or sha256 of '+z['id'])
if (sha(O/'data/irs_rr_2004_6.pdf'),sha(O/'data/irs_letter_5228.pdf'))!=(H.get('S6'),H.get('S7')): bad('the papers of the IRS and sources.tsv')
for n,(h,w) in derived().items():
    if [list(r.values()) for r in rows(n)]!=[[str(y) for y in r] for r in w]: bad(n+' and what the program counts')
# numbers said in plain words on the page
g=sum(c(r['dollars']) for r in G); fec=[r for r in G if r['reports_to']=='FEC']
def say(ok,t):
    if not ok: bad(t)
say(g==3085905267 and len(G)==25 and len({r['committee'] for r in G})==8 and len({r['committee'] for r in fec})==7,'25 gifts to eight committees, seven at the election commission')
say((min(r['day'] for r in G),max(r['day'] for r in G))==('2026-02-17','2026-10-27'),'the first and the last day of the gifts')
say(usd(sum(c(r['dollars']) for r in G if r['kind']!='money'))=='$84,053','the gifts that were not money')
k={MK.get(r['station'].split(' ')[0],'?') for r in AD if r['member_named']=='Ashley Moody' and r['where_the_row_comes_from']=='TV'}; d=[r for r in AD if r['member_named']=='Byron Donalds' and r['where_the_row_comes_from']=='TV']
say(k==set(MK.values()) and {MK.get(r['station'].split(' ')[0],'?') for r in d}==k and len(k)==4,'the four markets of both ads')
say(min(r['first_day'] for r in d)=='2026-07-11' and {r['last_day'] for r in d}=={'2026-07-24'} and (date(2026,8,18)-date(2026,7,11)).days==38 and (date(2026,8,18)-date(2026,7,24)).days==25,'38 to 25 days before the primary')
say(abs(250000000-sum(c(r['dollars_high']) for r in d)-20000000)<3000000,'$0.2 million more by the tracker')
say(sum('public first' in ' '.join(r.values()).lower() for r in P)==0 and len({r['document_id'] for r in P})==len(P),'no entry of the group at the five stations')
say(all(r['buyer_or_candidate_in_the_index'] for r in P),'an entry without a name')
say([z['source_id'] for z in Q[23:]]==['S22','S22','S22','S22','S23','S24','S25','S26'] and W['Q31']=='los US$43 millones en financiación no revelada proceden de 1.000 personas diferentes' and '$43 million came from 1,000 people' in R and '[16 people by name](../public_first_action_43_million_without_names/tables/people_in_the_super_pacs.tsv), with $4,408,100.' in R and all(z['day']=='2026-03-04' for z in Q[23:28]) and W['Q27'].startswith('The super PAC, which is called Public First Action, is a (c)(4). ') and W['Q25'].endswith('support candidates who believe in reasonable guardrails on AI.'),'the words of Brad Carson on March 4')
say(round(100*50000/131053)==38,'38 percent of the return for 2025')
r=R.split('\n')
if len(r[0])>234: bad('the first line is too long')
if r[2]!='PICTURE_LINE_HERE' and not re.fullmatch(r'!\[[^\]]+\]\(CARD\.png\)',r[2]): bad('the picture line')
r[2]='PICTURE_LINE_HERE'
for n,got,w in (('README',r,fill((O/'build/README.template').read_text()).split('\n')),('LIMITS',X.split('\n'),fill((O/'build/LIMITS.template').read_text()).split('\n'))):
    while got and not got[-1]: got=got[:-1]
    while w and not w[-1]: w=w[:-1]
    if len(got)!=len(w): bad(f'{n}: {len(got)} lines and not {len(w)}')
    for i,(x,y) in enumerate(zip(got,w),1):
        if x!=y: bad(f'{n} line {i}: {x[:160]}')
OWN={'educational','PAC','Educating','The super PAC','The super PAC, which is called Public First Action','has a couple','It has a couple','vote','Congressman','directly','new federal laws','Congressman Byron Donalds agrees','PAID FOR BY PUBLIC FIRST ACTION','Byron Donalds Protecting Kids from AI','Media buy','exempt function','six-figure','beginning shortly before an election in which Senator D is a candidate for re-election'}
whole=list(W.values())+[r['words_of_the_irs'] for r in IL]+[s['what'] for s in S]
for t in (R,X):
    for l in t.split('\n'):
        if l.startswith('> '):
            if l[2:] not in whole: bad('a passage that is in no table: '+l[:80])
        else:
            for w in sorted(whole,key=len,reverse=True): l=l.replace(w,'@')
            for x in re.findall(r'"([^"]+)"',l):
                if x.strip('@.,; ') and x.rstrip('.,') not in OWN and not any(x.rstrip('.,') in w for w in whole): bad('a passage that is in no table: '+x[:80])
    for m in re.findall(r'\]\(([^)]+)\)',t):
        if m.startswith('https:'):
            if m not in A.values() and not m.startswith(('https://www.fec.gov/data/committee/C','https://github.com/kevinnbass/')): bad('an address that is in no table: '+m)
        elif not m.startswith('../') and m!='CARD.png' and not (O/m).exists(): bad('a link to nothing: '+m)
print('\n'.join('WRONG '+f for f in F) if F else f'{len(G)} gifts, {len(AD)} rows of ads, {len(P)} entries of five stations, {len(Q)} quotations, {len(IL)} points of the IRS, {len(S)} sources'); print('FAIL' if F else 'PASS'); sys.exit(bool(F))
