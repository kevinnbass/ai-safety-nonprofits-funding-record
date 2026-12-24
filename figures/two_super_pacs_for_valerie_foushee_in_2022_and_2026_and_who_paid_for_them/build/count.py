"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER"""
import datetime as dt,hashlib,html,json,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q=rows('tables/quotations.tsv'); S=rows('sources.tsv'); A={s['source_id']:s for s in S}; R,LI=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); Y=R+LI
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
AD=rows('tables/ads.tsv'); G=rows('tables/givers.tsv'); FO=rows('tables/the_forms.tsv'); DA=rows('tables/the_days.tsv'); JD=rows('tables/justice_democrats.tsv'); f=lambda s:float(s['dollars']); usd=lambda x:f'${x:,.2f}'; big=lambda x:f'${x:,.0f}'
if [q['source_id'] for q in Q]!=['S9','S15','S13','S16','S19','S28','S32','S34','S35','S35'] or [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,36)]: bad('ids of the quotations or sources')
need('It says that its money can\'t be used to influence elections',R,2)
for q in Q:
    if q['words'] not in R: bad(q['id']+' does not stand on the page')
P1,P2='Protect Our Future PAC','Jobs and Democracy PAC'; a1=sum(f(x) for x in AD if x['super_pac']==P1); a2=sum(f(x) for x in AD if x['super_pac']==P2); sb=[x for x in G if x['giver']=='Samuel Bankman-Fried']; own=sum(f(x) for x in G if x['what_the_reader_learns']=="the network's own nonprofit"); nam=sum(f(x) for x in G if x['super_pac']==P2 and x['what_the_reader_learns']=='a name'); ins=sum(f(x) for x in G if x['what_the_reader_learns']=='a super PAC of the same network')
if len(AD)!=19 or any(x['for_or_against']!='support' for x in AD) or len(sb)!=4 or any(x['day']>'2026-03-03' for x in G): bad('tables: number of lines, a side or a day')
jd={k:sum(f(x) for x in JD if x['for_or_against']==k) for k in ('for','against')}
PR={P1:dt.date(2022,5,17),P2:dt.date(2026,3,3)}
for x in DA:
    if (dt.date.fromisoformat(x['day_of_the_report'])-PR[x['super_pac']]).days!=int(x['days_after_the_primary']): bad('the days: '+x['fec_report'])
who=lambda r:sorted((x['giver_as_printed'],f(x)) for x in DA if x['fec_report']==r)
if who('1586623')!=[('Prime Trust LLC',1e6),('Prime Trust LLC',4e6),('Prime Trust LLC',9e6)] or who('1588354')!=[('Nishad Singh',1e6),('Samuel Bankman-Fried',4e6),('Samuel Bankman-Fried',9e6)] or sum(a for g,a in who('1966728'))!=own or len(DA)!=10 or len(JD)!=8 or {x['signed_by'] for x in JD}!={'Jorge Badillo'}: bad('the days or the reports of Justice Democrats')
if (dt.date(2022,4,14)-dt.date(2022,2,22)).days//7!=7 or min(x['day_of_the_payment'] for x in AD if x['super_pac']==P1)!='2022-04-14': bad('seven weeks before the first ad')
if 40806-32731<=0 or 61776-60605!=1171: bad('the votes')
cents=round(100*own/(own+nam)); withit=round(100*own/(own+nam+ins))
for w in (f'| {usd(a1)}, April 14 to May 6 (',f'| {usd(a2)}, February 19 to 23 (',f'Sam Bankman-Fried gave {big(sum(map(f,sb)))} of the $28,530,613.38',f'{withit} cents of every dollar came from Public First Action, {big(own)} of {big(own+nam+ins)} |',f'| {big(own)} |',f'| {big(nam)} |',f'| {big(ins)} |',f"So {withit} cents of every dollar came from the nonprofit. Without the money that another super PAC of the network passed over, it's {cents} cents.",'Nishad Singh, also of FTX, gave $1,000,000.','No filing says whose money the group passed on.','Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21','**It does not show that the two super PACs have anything to do with each other,','Claude, which is made by Anthropic, read the reports and wrote this page.','85 committees have this accountant (29) or the firm\'s other treasurer (56) as treasurer.','**One of them is Justice Democrats PAC, and it was on the other side of the same race.**',f'It reported {big(jd["against"])} against Foushee and {big(jd["for"])} for Allam','| April 19, 2022, four weeks before the primary of May 17 | April 15, 2026, six weeks after the primary of March 3 |','| $13,000,000 from Sam Bankman-Fried and $1,000,000 from Nishad Singh of FTX |','That was 28 days before the primary.','three days after the primary.','is of April 15, 43 days after the primary.','40,806 votes and Allam 32,731','61,776 to 60,605, a difference of 1,171','A nonprofit of this kind mostly doesn\'t.','and Singh, who pleaded guilty.**','**The first report had another name.**','| February 22, 2022, seven weeks before the first ad for Foushee |','Anthropic announced on [February 12, 2026](','), seven days before the first ad, that it gives $20 million to Public First Action.','Everybody could know whose super PAC this was before it had filed a report on who gave.','**In 2026 the papers had a name, too.**','In 2022 a report named him four weeks before the primary. In 2026 the report came six weeks after it, and most of the money was from a group that doesn\'t disclose its donors','Anthropic says that its money can\'t be used to influence elections. So whose money it was stands in no report, and nobody can look up who else gave.','| he didn\'t answer The Assembly | Anthropic announced on [February 12, 2026](','six days before the primary The American Prospect called','**The name in the report wasn\'t the whole truth in 2022.**','**He had a hidden side as well.**','**Foushee doesn\'t pick who runs ads.**','**It\'s legal.**','**Others paid, too.**'): need(w)
for x in sb: need(big(f(x)),R,{4000000:3,9000000:2,10000000:2}.get(f(x),99))
for w in ('**That Anthropic\'s money paid for these ads.**','**That the name came out through the report.**','**That voters could see everything in 2022.**','**Why the first report had another name,**','**That the two super PACs are connected.**','**That the accountant or the firm did anything wrong.**','**That Foushee asked for the ads,**','**Whose money it was in the end.**','**The whole year 2026.** The '+str(withit)+' and the '+str(cents)+' cents','the '+str(cents)+' are 98 cents.','is '+str(withit)+' cents of every dollar up to that day.'): need(w,LI)
if sorted(k['telephone'] for k in FO).count('480-375-5363')!=3 or [k['as_what'] for k in FO if k['who']=='Jorge Badillo']!=['Designated Agent','Treasurer','keeps the records, The Money Wheel, Accountant'] or len(FO)!=5: bad('the forms')
need('telephone 480-375-5363',R,1)
for s in S:
    if '('+s['address']+')' not in Y: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for u in re.findall(r'\]\(([^)\s]+)\)',Y):
    if u.startswith('http'):
        if u not in {s['address'] for s in S}: bad('address '+u)
    elif u.startswith('../'):
        bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
norm=lambda t:re.sub(r'[\s-]+','',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"').replace('\u2010','-').replace('\u00a0',' ')).lower()
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; Z={}
    for i,s in A.items():
        p=have.get(s['sha256_of_the_saved_file'])
        if not p: bad('no copy of '+i); continue
        Z[i]=p
    fec=lambda i:[l.rstrip('\r\n').split('\x1c') for l in Z[i].read_text(encoding='latin1').split('\n')] if i in Z else []
    text=lambda i:html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',Z[i].read_text(encoding='utf-8',errors='replace')))) if i in Z else ''
    n=0
    for q in Q:
        if norm(q['words']) in norm(text(q['source_id'])): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    print(n,'of',len(Q),'quotations found in the papers'); day=lambda s:f'{s[:4]}-{s[4:6]}-{s[6:8]}'
    for pac,ii in ((P1,('S1','S2')),(P2,('S6',))):
        seen=sorted((day(p[21] or p[19]),f'{float(p[20]):.2f}') for i in ii for p in fec(i) if p[0]=='SE' and 'FOUSHEE' in p[28].upper() and p[26]=='S')
        if seen!=sorted((x['day_of_the_payment'],x['dollars']) for x in AD if x['super_pac']==pac): bad('ads: not the lines of the reports of '+pac)
    seen=sorted((day(p[19]),f'{float(p[20]):.2f}') for i in ('S3','S1','S4') for p in fec(i) if p[0]=='SA17' and p[7].upper() in ('BANKMAN-FRIED','SINGH'))
    if seen!=sorted((x['day'],x['dollars']) for x in G if x['super_pac']==P1): bad('givers: not the lines of the reports of '+P1)
    seen=sorted((day(p[19]),f'{float(p[20]):.2f}') for p in fec('S6') if p[0][:2]=='SA' and p[19] and p[19]<='20260303')
    if seen!=sorted((x['day'],x['dollars']) for x in G if x['super_pac']==P2): bad('givers: not the lines of the report of '+P2)
    for i,role,tel in (('S5','Designated Agent','4803755363'),('S7','Treasurer','4803755363')):
        l=(fec(i)+[[],[]])[1]
        if not any(l[k:k+2]==['Badillo','Jorge'] for k in range(len(l))) or role not in l or tel not in l: bad('the forms: '+i)
    l=(fec('S8')+[[],[]])[1]
    if 'The Money Wheel' not in l or 'Accountant' not in l or 'Badillo' not in l: bad('the forms: S8')
    x=Z['S11'].read_text() if 'S11' in Z else ''
    if 'THE MONEY WHEEL' not in x or '4803755363' not in x: bad('the forms: S11')
    for i,r in (('S20','1586623'),('S21','1588354'),('S22','1597065'),('S23','1966728')):
        L=fec(i); h=(L+[[],[]])[1]; hit=sorted((day(p[19]),f'{float(p[20]):.2f}',(p[6] or p[8]+' '+p[7]).upper()) for p in L if p[0]=='SA17' and (p[6].upper() in ('PRIME TRUST LLC','PUBLIC FIRST ACTION') or p[7].upper() in ('BANKMAN-FRIED','SINGH')))
        if hit!=sorted((x['day_of_the_gift'],x['dollars'],x['giver_as_printed'].upper()) for x in DA if x['fec_report']==r) or {x['day_of_the_report'] for x in DA if x['fec_report']==r}!={day(h[21]) if len(h)>21 else ''}: bad('the days: not the lines of report '+r)
    hit=sorted((f'{float(p[20]):.2f}',{'S':'for','O':'against'}[p[26]],p[28].upper()) for i in ('S24','S25','S26') for p in fec(i) if p[0]=='SE')
    if hit!=sorted((x['dollars'],x['for_or_against'],x['candidate'].split()[-1].upper()) for x in JD) or not all(l[10:12]==['Badillo','Jorge'] for i in ('S24','S25','S26') for l in [(fec(i)+[[],[]])[1]]): bad('Justice Democrats: not the lines of the reports')
    for i,a,b in (('S29','40806','32731'),('S30','61776','60605')):
        if i in Z:
            v={r['bnm']:r['vct'] for r in json.loads(Z[i].read_text(encoding='utf-8-sig')) if r['cnm'].startswith('US HOUSE OF REPRESENTATIVES DISTRICT 04 - DEM')}
            if v.get('Valerie P. Foushee')!=a or v.get('Nida Allam')!=b: bad('the votes: not the state\'s file '+i)
    import zipfile
    if 'S27' in Z:
        z=zipfile.ZipFile(Z['S27']); tr=[l.split('|')[2].upper() for l in z.read(z.namelist()[0]).decode('latin1').split('\n') if l.count('|')>3]
        if (tr.count('BADILLO, JORGE'),tr.count('MONTOYA, DACEY'))!=(29,56): bad('the committees: '+str((tr.count('BADILLO, JORGE'),tr.count('MONTOYA, DACEY'))))
    if 'S12' in Z and not any(l.startswith('C00801514|') and '|28530613.38|' in l for z in [zipfile.ZipFile(Z['S12'])] for l in z.read(z.namelist()[0]).decode('latin1').split('\n')): bad('the summary file')
print(len(Q),'quotations,',len(S),'sources,',len(AD),'payments,',len(G),'gifts')
for f in F[:40]: print('FAULT',f)
print('count: '+('FAIL' if F else 'PASS')); sys.exit(bool(F))
