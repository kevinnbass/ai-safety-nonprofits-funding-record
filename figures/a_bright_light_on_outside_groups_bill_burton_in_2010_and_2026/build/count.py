"""Adds up the payments and holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,sys
from datetime import date,timedelta
from decimal import Decimal as N
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,G,P,K=(rows('tables/'+n+'.tsv') for n in ('quotations','the_days','the_payments','the_ads_by_kind')); S=rows('sources.tsv'); A={s['source_id']:s for s in S}; R,LI=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); Y=R+LI
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
M='x January February March April May June July August September October November December'.split(); day=lambda d:f'{M[int(d[5:7])]} {int(d[8:])}, {d[:4]}'; us=lambda v:('-' if v<0 else '')+f'${abs(v):,.2f}'; C=('for_ads','for_other_services','given_back')
try:
    if [g['day'] for g in G]!=['2010-10-15','2011-04-29','2012-07-11','2026-02-12','2026-04-02','2026-07-21']: bad('the days')
    need('| Day | What |\n|---|---|\n'+''.join(f"| [{day(g['day'])}]({A[g['source_id']]['address']}) | {g['what']} |\n" for g in G))
    for i,p in enumerate(P):
        s=A.get(f'R{i+1}',{})
        if p['address']!=f"https://docquery.fec.gov/dcdev/posted/{p['report']}.fec" or (s.get('address'),s.get('sha256_of_the_saved_file'),s.get('what'))!=(p['address'],p['sha256_of_the_file'],f"Jobs and Democracy PAC, report to the FEC, {p['from']} to {p['to']}"): bad('report '+p['report'])
    if len(P)!=5 or P[0]['from']!='2026-01-01' or P[-1]['to']!='2026-11-23' or any(date.fromisoformat(b['from'])-date.fromisoformat(a['to'])!=timedelta(1) for a,b in zip(P,P[1:])): bad('a gap between the reports')
    a,b,c=(sum(N(p[k]) for p in P) for k in C)
    need('| Report | For ads | For other services | Given back |\n|---|---:|---:|---:|\n'+''.join(f"| [{day(p['from'])} to {day(p['to'])}]({p['address']}) | {us(N(p[C[0]]))} | {us(N(p[C[1]]))} | {us(N(p[C[2]]))} |\n" for p in P)+f'| **Together** | **{us(a)}** | **{us(b)}** | **{us(c)}** |\n')
    need(f'Jobs and Democracy PAC paid the firm {us(a+b)} and got {us(c)} back. That leaves **{us(a+b-c)}**.')
    ks={}
    for k in K: ks[k['kind']]=ks.get(k['kind'],N(0))+N(k['dollars'])
    if sum(ks.values())!=a or set(ks)!={'digital','TV','newspapers','mailers','production and other'} or len({k['words_of_the_report'] for k in K})!=len(K): bad('the ads by kind')
    need('By the reports the money for ads went to: '+', '.join(f"{k} {us(ks[k])} ({100*ks[k]/a:.0f} percent)" for k in ('digital','TV','newspapers','mailers','production and other'))+'.')
    if (date(2026,2,12)-date(2025,11,25)).days!=79: bad('79 days')
    t=[tuple(x.values()) for x in rows('tables/the_two_other_payments.tsv')]
    if t!=[('Public First PAC','C00930503','2026-02-04','9000.00','Production - Non IE Related','R6'),('Public First Action','C30003586','2026-03-05','104964.75','TV- Ad Budzinski Fight for Central IL','R7')]: bad('the two other payments')
    need(f'[{t[0][0]}]({A["R6"]["address"]}) paid it {us(N(t[0][3]))} on {day(t[0][2])}, for "{t[0][4]}". [{t[1][0]}]({A["R7"]["address"]}) itself paid it {us(N(t[1][3]))} on {day(t[1][2])}, for a TV ad.')
    if (date(2026,2,12)-date.fromisoformat(t[0][2])).days!=8 or (date.fromisoformat(t[0][2])-date(2025,11,25)).days!=71: bad('8 and 71 days')
    if (a,b,c)!=(N('18474781.49'),N('1630458.33'),N('1037128.33')): bad('the sums')
except (KeyError,ValueError,ArithmeticError,IndexError) as x: bad('a cell: '+repr(x)[:80])
if [(q['id'],q['source_id']) for q in Q]!=[(f'Q{i+1}',x) for i,x in enumerate('S1 S1 S1 S1 S2 S2 S3 S4 S5 S5 S5 S6 S7 S8'.split())] or [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,12)]+[f'R{i}' for i in range(1,8)]: bad('ids of the quotations or sources')
for q in Q[:-1]:
    if q['words'] not in R: bad(q['id']+' does not stand on the page')
SAY='Anthropic announced $20 million for Public First Action on '
for w in ('# In 2010 Bill Burton of the White House wanted "a bright light" on political groups without transparency. In 2026 his PR firm is on the political team of Public First Action, which doesn\'t disclose its donors\n','On Air Force One a reporter asked about the groups of the Republican Karl Rove.','**It does not show that Burton had a hand in how Public First Action is set up.**','Claude, which is made by Anthropic, read the papers and wrote this page.','co-founded two groups with Sean Sweeney','Nearly all of it is for ads,','The last payment in the reports is of November 13, 2026, $40,000.00 for "Communications Services".','79 days before the group named his firm and 71 days before the first payment to it that we found.','The one of February 4 is the first that we found, eight days before the group named the firm.','Whether Public First Action paid it more isn\'t in these papers.','Burton is founding partner and chief executive of the PR firm Bryson Gillette (','"additional members of its political and advisory team"',SAY+'[Feb. 12, 2026](','), and another $20 million on [July 21](','No filing says whose money the group passed on.','How much the firm keeps isn\'t in the reports.','**He never kept it quiet.**','**His super PAC named its donors,**','**In 2010 he spoke for the President.**','**It was fifteen and sixteen years ago,**','The two super PACs registered that day, the nonprofit was incorporated a day later.','It says that its money can\'t be used to influence elections.','**Both parties do it,** and it\'s legal.','under the headline "Democrats Blasted Karl Rove\'s Fundraising Group, Now Launch One Like It"'): need(w)
for w in ('**That Burton had a hand in how Public First Action is set up.** We found nothing that says so. The group named his firm in February 2026, and the first payment to it that we found is of February 4, 2026.','**That his reason of 2011 is the group\'s reason today.**','**That he said in 2012 that it was for donors without a name.**','**What the firm earns.**','**That a rule was broken.**','**Whose money Public First Action passed on.** '+SAY+"Feb. 12, 2026, and another $20 million on July 21, and says that its money can't be used to influence elections."): need(w,LI)
for s in S:
    if '('+s['address']+')' not in Y: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for u in re.findall(r'\]\(([^)\s]+)\)',Y):
    if u.startswith('http'):
        if u not in {s['address'] for s in S}: bad('address '+u)
    elif u.startswith('../'):
        if u not in ('../who_gave_to_the_two_ai_super_pac_networks_95_cents_and_15_cents/','../the_question_of_2010_why_is_there_a_nonprofit_next_to_the_super_pac/'): bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
norm=lambda t:re.sub(r'[\s-]+','',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"').replace('\u2010','-').replace('\u00a0',' ')).lower()
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; Z={}
    for i,s in A.items():
        p=have.get(s['sha256_of_the_saved_file'])
        if not p: bad('no copy of '+i); continue
        if i[0]=='S': Z[i]=html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',p.read_text(encoding='utf-8',errors='replace'))))
    n=0
    for q in Q:
        if norm(q['words']) in norm(Z.get(q['source_id'],'')): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    print(n,'of',len(Q),'quotations found in the papers'); un=lambda s:s.strip().strip('"').strip(); m=0; iso=lambda d:f'{d[:4]}-{d[4:6]}-{d[6:]}'
    for p in P:
        f=have.get(p['sha256_of_the_file'])
        if not f: bad('no copy of report '+p['report']); continue
        L=[[un(x) for x in l.split('\x1c')] for l in f.read_text(errors='replace').split('\n')]; g={'SE':N(0),'SB':N(0),'SA':N(0)}
        for l in L:
            if len(l)>20 and l[0][:2] in g and l[6].upper().startswith('BRYSON GILLETTE'): g[l[0][:2]]+=N(l[20])
        if (g['SE'],g['SB'],g['SA'])!=tuple(N(p[k]) for k in C) or (L[1][1],iso(L[1][13]),iso(L[1][14]))!=('C00928374',p['from'],p['to']): bad('report '+p['report']+' differs from the page')
        else: m+=1
    kk={}; nov=False
    for p in P:
        f=have.get(p['sha256_of_the_file'])
        for l in (f.read_text(errors='replace').split('\n') if f else []):
            x=[un(y) for y in l.split('\x1c')]
            if len(x)>23 and x[0].startswith('SE') and x[6].upper().startswith('BRYSON GILLETTE'): kk[x[23]]=kk.get(x[23],N(0))+N(x[20])
            if len(x)>22 and x[0].startswith('SB') and x[6].upper().startswith('BRYSON GILLETTE') and x[19]=='20261113' and N(x[20])==40000 and 'Communications Services' in l: nov=True
    if {k:v for k,v in kk.items() if v}!={k['words_of_the_report']:N(k['dollars']) for k in K} or not nov: bad('the ads by kind or the last payment differ from the reports')
    for x in rows('tables/the_two_other_payments.tsv'):
        f=have.get(A.get(x['source_id'],{}).get('sha256_of_the_saved_file')); L=[[un(y) for y in l.split('\x1c')] for l in f.read_text(errors='replace').split('\n')] if f else []
        z=[l for l in L if len(l)>6 and l[1]==x['fec_number'] and any(y.upper().startswith('BRYSON GILLETTE') for y in l)]
        if len(z)!=1 or L[1][1]!=x['fec_number'] or not {x['day'].replace('-',''),x['words_of_the_paper']}<=set(z[0]) or N(x['dollars']) not in [N(y) for y in z[0] if re.fullmatch(r'\d+\.\d\d',y)]: bad('the payment of '+x['payer']+' differs from its paper')
    print(m,'of',len(P),'reports as in the FEC\'s files')
    for i,w in (('S1','October 15, 2010'),('S2','April 29, 2011'),('S2',"Democrats Blasted Karl Rove's Fundraising Group, Now Launch One Like It"),('S2','Priorities USA'),('S3','Bill Burton and Sean Sweeney'),('S3','must disclose the source of its donations'),('S4','former deputy press secretary'),('S6','announced additional members of its political and advisory team'),('S6','Feb 12'),('S7','April 02, 2026, 9:05 AM'),('S8','deputy press secretary during President Obama'),('S9','Published Feb 12, 2026'),('S10','bringing our total support to $40 million'),('S11','today announced plans to form a new nonpartisan 501(c)4 organization'),('S11','two separate independent expenditure-only political action committees')):
        if norm(w) not in norm(Z.get(i,'')): bad(i+' does not have '+w)
print(len(G),'days,',len(P),'reports,',len(Q),'quotations,',len(S),'sources')
for f in F[:40]: print('FAULT',f)
print('count: '+('FAIL' if F else 'PASS')); sys.exit(bool(F))
