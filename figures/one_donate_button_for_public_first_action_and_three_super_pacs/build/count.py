"""Reads the 19 reports and the tax return again and holds this page against them and its tables.  python3 -IB build/count.py --check"""
import hashlib,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
WANT="![The spokesperson's sentence as The Intercept prints it, over the donate button of Public First Action with its menu open and what the group gave to each of the three super PACs](CARD.png)"
BASE='https://docquery.fec.gov/dcdev/posted/'
def norm(t): return re.sub(r'\s+',' ',t).strip()
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
def same(name,have,want):
    have=[tuple(r.values()) for r in have]; want=[tuple(r) for r in want]
    if have!=want: bad(f'{name} differs from the papers: '+str(next((h for h in have if h not in want),'')or next((w for w in want if w not in have),'the order'))[:160])
def main():
    # the seals (the finished folder has MANIFEST.sha256 over all files in the place of SHA256SUMS)
    sums={}
    if (O/'SHA256SUMS').exists():
        for l in (O/'SHA256SUMS').read_text().rstrip('\n').split('\n'):
            h,_,f=l.partition('  '); sums[f]=h
        here={p.relative_to(O).as_posix() for p in O.rglob('*') if p.is_file()}-{'SHA256SUMS'}
        if here!=set(sums): bad('SHA256SUMS lists other files: '+' '.join(sorted(here^set(sums))))
        for f in sorted(here&set(sums)):
            if hashlib.sha256((O/f).read_bytes()).hexdigest()!=sums[f]: bad('SHA256SUMS: '+f)
            if any(('/'+w+'/').encode() in (O/f).read_bytes() for w in ('home','mnt','tmp')): bad('a path of our own computer in '+f)
    S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); A={s['source_id']:s['address'] for s in S}; H={s['source_id']:s['sha256_of_the_saved_file'] for s in S}
    R=(O/'README.md').read_text().split('\n## Draw the card again\n')[0]; X=(O/'LIMITS.md').read_text()
    if R.split('\n')[2]!=WANT or R.count(WANT)!=1: bad('the picture line')
    def need(w,t=R):
        if t.count(w)!=1: bad(f'{t.count(w)} times and not once: {w[:110]}')
    # the 19 reports
    CO={'Defending Our Values PAC':('C00928390','1942380 2007298 1975047 1981393 1982724 1997889 2004796 2004797 2027592 2056666'),'Public First PAC':('C00930503','2020829 2020830 2027572 2056871'),'Jobs and Democracy PAC':('C00928374','2020738 2056808 2056821 2027566 2056692')}
    ids={v[0] for v in CO.values()}; LN={'SA11AI':'11(a)(i)','SA11C':'11(c)','SA12':'12','SA15':'15','SA17':'17'}; iso=lambda s:f'{s[:4]}-{s[4:6]}-{s[6:]}'; cents=lambda s:round(float(s)*100)
    gifts=[];among=[];refunds=[];small=[];paid=[]; n=0
    for c,(cid,fs) in CO.items():
        end=''
        for f in fs.split():
            n+=1; L=[l.split('\x1c') for l in (O/f'data/fec/{f}.fec').read_text(encoding='latin-1').replace('\r','').split('\n') if l]; h=L[1]; D=[x for x in h[10:18] if re.fullmatch(r'20\d{6}',x)][-2:]; add=0; adr=f'{BASE}{f}.fec'
            if h[1]!=cid: bad(f'report {f} is of another committee')
            if end and D[0]<=end: bad(f'report {f} overlaps the one before')
            end=D[1]
            for r in L[2:]:
                name=r[6] or ' '.join(x for x in (r[8],r[9],r[7]) if x)
                if r[0][:2]=='SA':
                    add+=cents(r[20]); t=(c,iso(r[19]),name,r[20],LN[r[0]],r[22],'in kind' if 'kind' in r[22].lower() else 'cash',f,adr)
                    if r[25] in ids: among.append(t)
                    elif r[0]=='SA15': refunds.append(t)
                    else: gifts.append((*t[:7],'yes' if name.lower().startswith('public first action') else 'no',f,adr))
                elif r[0]=='SB21B' and (r[7]=='Parets' or 'Squarespace' in name or name.lower().startswith('public first action')): paid.append((c,iso(r[19]),name if r[6] else f'{r[8]} {r[7]}',r[20],r[22],'yes' if r[3] else 'no',f,adr))
            if add+cents(h[30])!=cents(h[23]): bad(f'report {f}: the lines do not add up to the total of its summary page')
            small.append((c,f,iso(D[0]),iso(D[1]),f'{float(h[23]):.2f}',f'{float(h[30]):.2f}',adr))
    same('who_gave_to_the_three',rows('tables/who_gave_to_the_three.tsv'),gifts); same('between_the_three',rows('tables/between_the_three.tsv'),among); same('refunds_of_vendors',rows('tables/refunds_of_vendors.tsv'),refunds); same('small_gifts_and_totals',rows('tables/small_gifts_and_totals.tsv'),small); same('staff_time_and_software',rows('tables/staff_time_and_software.tsv'),paid)
    add=lambda R:sum(cents(r[3]) for r in R); m=lambda c:f'{c/100:,.2f}'; w=lambda c:f'{c/100:,.0f}'
    G=[g for g in gifts if g[7]=='yes']; un=sum(cents(x[5]) for x in small); P=add(G); T=P+add([g for g in gifts if g[7]=='no'])+un; pc=P/T*100
    M=[(c,add([g for g in G if g[0]==c]),add([g for g in gifts if g[0]==c and g[7]=='no'])+sum(cents(x[5]) for x in small if x[0]==c)) for c in ('Public First PAC','Jobs and Democracy PAC','Defending Our Values PAC')]
    same('the_money',rows('tables/the_money.tsv'),[(a,f'{b/100:.2f}',f'{c/100:.2f}') for a,b,c in M])
    if T!=sum(cents(x[4]) for x in small)-add(among)-add(refunds): bad('the sum from the lines is not the sum from the summary pages')
    cash=[g for g in G if g[6]=='cash']; kind=add(G)-add(cash); staff=[g for g in G if 'Staff Time' in g[5]]; may=add([g for g in cash if g[1]<='2026-05-18'])
    for a,b,c in M: need(f'| {a} | ${m(b)} | ${m(c)} |')
    need(f'| Together | ${m(P)} | ${m(T-P)} |'); need(f'the three got ${m(T)} from outside, and ${m(P)} of it came from Public First Action.')
    need(f'''# Public First Action's spokesperson said in May 2026 that three super PACs are "independent" from the group, but today its donate button offers all three, and it gave them {pc:.0f} percent of what they got from outside, ${P/1e8:.1f} million\n''')
    need(f'| ${m(P)} of ${m(T)} from outside came from the group, {pc:.0f} percent ([{n} reports](data/fec), December 24, 2025 to November 23, 2026) |')
    need(f'- ${w(add(cash))} of the group\'s money was cash, from December 24, 2025 to July 16, 2026. ${m(kind)} was in kind, and ${m(add(staff))} of that was staff time.'); need(f'the group had given ${w(may)} in cash.'); need(f"The others' ${m(T-P)} includes ${w(un)} in small gifts without a name.")
    need(f'${m(add(among))}, and [refunds of a vendor](tables/refunds_of_vendors.tsv), ${m(add(refunds))}.')
    if (min(g[1] for g in cash),max(g[1] for g in cash),max(x[3] for x in small))!=('2025-12-24','2026-07-16','2026-11-23'): bad('the first or last day')
    MO='January February March April May June July August September October November December'.split(); day=lambda s:f'{MO[int(s[5:7])-1]} {int(s[8:])}, {s[:4]}'
    def ln(s,t): return f'[{t}]({A.get(s)})'
    st=[(g[0],g[3],g[1],g[8]) for g in staff]
    if len(st)==3: need(f'"In-kind - Staff Time" from the group: ${m(cents(st[0][1]))} on {ln("FEC-"+st[0][3],day(st[0][2]))} and ${m(cents(st[1][1]))} on {ln("FEC-"+st[1][3],day(st[1][2]))} to {st[0][0]}, ${m(cents(st[2][1]))} on {ln("FEC-"+st[2][3],day(st[2][2]))} to {st[2][0]} |')
    else: bad('staff time')
    sq=[p for p in paid if 'Squarespace' in p[2]]; pa=[p for p in paid if p[2]=='Brendan Parets' and p[1]<'2026-03']
    if len(sq)!=3 or [(p[0],p[3],p[6]) for p in sq]!=[(p[0],p[3],p[6]) for p in pa]: bad('the software')
    need('All three paid Brendan Parets back for software from Squarespace, a website builder: '+', '.join(f'${p[3]} on {ln("FEC-"+p[6],day(p[1]))}' for p in pa)+' |')
    # the tax return, who leads
    x=(O/'data/public_first_action_990ez_2025.xml').read_text(); g=lambda t,k:(re.findall(f'<{k}>([^<]*)<',t) or [''])[0]
    OF=[('Public First Action',g(b,'PersonNm'),g(b,'TitleTxt'),g(b,'AverageHrsPerWkDevotedToPosRt'),g(b,'CompensationAmt'),'S9') for b in re.findall(r'<OfficerDirectorTrusteeEmplGrp>.*?</OfficerDirectorTrusteeEmplGrp>',x,re.S)]
    if g(x,'TaxPeriodEndDt')!='2025-12-31' or '<BusinessNameLine1Txt>PUBLIC FIRST ACTION<' not in x or [(o[1],o[2]) for o in OF]!=[('BRAD CARSON','PRESIDENT'),('JULIE CARSON','SECRETARY'),('CHRIS STEWART','TREASURER')]: bad('the tax return')
    same('who_leads',rows('tables/who_leads.tsv'),OF+[('Jobs and Democracy PAC','Brad Carson','leads it','','','S10'),('Defending Our Values PAC','Chris Stewart','leads it','','','S11'),('Public First PAC','Brad Carson','leads it','','','S12'),('Public First PAC','Chris Stewart','leads it','','','S12')])
    need(f'| Who leads them? | Brad Carson is its president and Chris Stewart its treasurer ({ln("S9","tax return for 2025")}, [copy](data/public_first_action_990ez_2025.xml)) | Brad Carson leads {ln("S10","Jobs and Democracy PAC")}, Chris Stewart leads {ln("S11","Defending Our Values PAC")}, and both lead {ln("S12","Public First PAC")} (home pages, December 23, 2026) |')
    # registrations, the button, is it usual
    d,j,p=('DEFENDING OUR VALUES PAC','JOBS AND DEMOCRACY PAC','PUBLIC FIRST')
    same('registrations',rows('tables/registrations.tsv'),[('Jobs and Democracy PAC','C00928374','1926891','2025-11-25','first','NONE','S19'),('Defending Our Values PAC','C00928390','1926893','2025-11-25','first','NONE','S20'),('Public First PAC','C00930503','1928232','2025-12-12','first','NONE','S21'),('Defending Our Values PAC','C00928390','1940852','2026-01-30','amended',j+'; '+p,'S22'),('Jobs and Democracy PAC','C00928374','1940861','2026-01-30','amended',p+'; '+d,'S23'),('Public First PAC','C00930503','1942310','2026-01-31','amended',d+'; '+j,'S24')])
    B=rows('tables/the_button.tsv'); ME=[('Public First Action','https://buy.stripe.com/28E9AU1a26tggU88Lr2cg00'),('Public First PAC','https://secure.anedot.com/public-first/c72646a6-55a4-487f-9164-d9baa24b880b'),('Jobs and Democracy PAC','https://secure.actblue.com/donate/jobsanddemocracy'),('Defending Our Values PAC','https://secure.anedot.com/defending-our-values-pac/31728f5d-9f79-46d9-a25a-05e0f5a565ca')]
    same('the_button',B,[(t,s,'Contribute Now',str(i+1),a,u,A.get(s),H.get(s)) for t,s in (('2026-11-24T05:41:11Z','S4'),('2026-11-25T08:01:05Z','S5'),('2026-11-26T00:03:47Z','S6'),('2026-12-24T05:42:14Z','S3'),('2026-12-24T06:04:19Z','S2')) for i,(a,u) in enumerate(ME)])
    U=rows('tables/is_it_usual.tsv'); an=['yes yes yes yes']+['yes yes yes no']*4+['no,not found,not found,no','not found,yes,not found,no']
    if [u['answer'] for u in U]!=[y for a in an for y in (a.split(',') if ',' in a else a.split())]: bad('is_it_usual: an answer')
    if hashlib.sha256('\n'.join(u['network']+u['question']+u['what_the_paper_says']+u['source_id'] for u in U).encode()).hexdigest()!='140903121b16659c8b3a7cb7e3ec5883451aa1ddfd5b49e0f0569bb33bb5c61b': bad('is_it_usual: a word')
    for u in U:
        if u['source_id'] in A and (u['address'],u['sha256_of_the_saved_file'])!=(A[u['source_id']],H[u['source_id']]): bad('is_it_usual: a source')
        if u['source_id'] not in A and u['source_id'] and not (O/u['source_id']).exists(): bad('is_it_usual: a table that is not here')
    if f'{P/100:.2f} dollars' not in U[1]['what_the_paper_says'] or f'{add(staff)/100:.2f} dollars' not in U[2]['what_the_paper_says']: bad('is_it_usual: a sum')
    # sources
    want=[f'S{i}' for i in range(1,25)]+['FEC-'+f for v in CO.values() for f in v[1].split()]+[f'U{i}' for i in range(1,22)]
    if [s['source_id'] for s in S]!=want: bad('ids of the sources')
    if hashlib.sha256('\n'.join('\t'.join(s.values()) for s in S).encode()).hexdigest()!='836d6387a629e114f28f3cf891b348a1fe5968728d83304be3fd381c1ead2f8d': bad('sources.tsv: a word, a day, an address or a hash')
    for f in (O/'data/fec').iterdir():
        if hashlib.sha256(f.read_bytes()).hexdigest()!=H.get('FEC-'+f.stem): bad('data and sources.tsv: '+f.name)
    if hashlib.sha256((O/'data/public_first_action_990ez_2025.xml').read_bytes()).hexdigest()!=H.get('S9'): bad('data and sources.tsv: the tax return')
    # quotations
    if [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,21)]: bad('ids of the quotations')
    if hashlib.sha256('\n'.join('\t'.join(q.values()) for q in Q).encode()).hexdigest()!='89db0a8bcdaa404e1004ba1817e25b7db7fb7ab1bc074c8e203c073b7b76f363': bad('quotations.tsv: a word, a day or a source')
    for q in Q:
        if (q['address'],q['sha256_of_the_saved_file'])!=(A.get(q['source_id']),H.get(q['source_id'])): bad('the source of '+q['id'])
        if q['source_id'].startswith('FEC-') and q['words'] not in norm((O/f"data/fec/{q['source_id'][4:]}.fec").read_text(encoding='latin-1')): bad(q['id']+' is not in the report')
    W=[q['words'] for q in Q]
    for name,t in (('README',R),('LIMITS',X)):
        for l in t.split('\n'):
            if l.count('"')%2: bad(f'{name}: a quotation mark without its partner: {l[:80]}')
            for y in re.findall(r'"([^"]+)"',l):
                if y!='NONE' and not any(y.rstrip('.,').lower() in z.lower() for z in W): bad(f'{name}: a quotation that is in no table: {y[:90]}')
        for y in re.findall(r'\]\((https?://[^)]+)\)',t):
            if y not in A.values(): bad(f'{name}: an address that is not in sources.tsv: {y}')
        for y in re.findall(r'\]\((?!https?://)([^)]+)\)',t):
            if y!='CARD.png' and not (O/y).exists(): bad(f'{name}: a link to nothing: {y}')
    q=dict((z['id'],z['words']) for z in Q)
    for w_ in (f'{ln("S1","The Intercept, May 18, 2026")}: {q.get("Q1")}\n',f'"{q.get("Q7")}" ({ln("S7","November 25, 2025")}). The third, Public First PAC, registered on {ln("S21","December 12, 2025")}. |',f'at minute 6:33: "{q.get("Q14")}"',f'"{q.get("Q15")}"',f'{ln("S17","December 9, 2025")}: "{q.get("Q16")}"',f'{ln("S18","April 13, 2026")} of "{q.get("Q17")}"'): need(w_)
    two='Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. No filing says whose money paid for them.'
    need(two); need(two,X)
    da=[z for z in rows('tables/who_gave_to_the_three.tsv') if 'Dario Amodei' in z.values()]
    if len(da)!=1 or 'Public First PAC' not in da[0].values() or '2026-05-04' not in da[0].values() or '1000000.00' not in da[0].values(): bad('the gift of Dario Amodei')
    need('among them Dario Amodei, the head of Anthropic, with $1,000,000.00 to Public First PAC on May 4, 2026.'); need('**Whose money Public First Action gave the three super PACs is not known.**',X)
    six=[u for u in U if u['question'].startswith('a donate button') and u['answer']=='no']; four=[u for u in U if u['question'].startswith('one person') and u['answer']=='yes'][1:]; N={4:'four',6:'six'}
    need(f'Mostly yes. In {N.get(len(four))} pairs of a nonprofit and a super PAC, two Republican and two Democratic, one person heads both'); need(f'does not stand on the home pages of {N.get(len(six))} other nonprofits.'); need(f"We read {N.get(len(six))} other nonprofits' home pages, not all there are",X); need(f'In all {N.get(len(four))} party pairs on this page',X)
    need("Whether the menu stood there on May 18 isn't on record here."); need('Mostly yes.'); need('the three super PACs name each other as affiliated on their registrations since January 30 and 31, 2026.'.replace('the three','The three',1),X)
    for w_ in ('"Did not establish" can be literally true.','It is usual in both parties.',"Whether the menu stood there in May 2026 isn't on record here.** Our oldest copy is of November 24, 2026.",'Not all three were announced on November 25, 2025.** Two were.','and it does not say that it did not.','No law or promise is said to be broken here.'): need(w_,X)
    SD={s['source_id']:s['what'] for s in S}
    for z in Q:
        if not z['source_id'].startswith('FEC-') and z['source_id'] not in ('S10','S11','S12') and day(z['day']) not in SD.get(z['source_id'],''): bad('the day of '+z['id'])
    for t in (R,X):
        if hashlib.sha256(t.replace(WANT,'PICTURE').encode()).hexdigest() not in ('9fa1a85365588a2bcdaf7b6ccfe2acaf5ba102548ed7b982c2e9dcaf7c2e2ebb','5de218dc9971f48383078c4163a3a5ba132f8286c25babe6799791e390cda9f1'): bad('README.md or LIMITS.md: a word is not as it was read')
    print('\n'.join('WRONG '+f for f in F) if F else f'{n} reports, {len(gifts)} gifts from outside with ${m(T)}, {len(G)} of them from Public First Action with ${m(P)}, {pc:.2f} percent; {len(Q)} quotations, {len(S)} sources')
try: main()
except Exception as e: print('WRONG a file cannot be read:',type(e).__name__,str(e)[:120]); bad('x')
print('FAIL' if F else 'PASS'); sys.exit(bool(F))
