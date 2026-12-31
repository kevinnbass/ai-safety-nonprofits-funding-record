"""Holds this page against its tables.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,subprocess,sys
from datetime import date
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,D,G,S=(rows(n) for n in ('tables/quotations.tsv','tables/the_days.tsv','tables/gifts_to_super_pacs_february_2026.tsv','sources.tsv')); R,X=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); A=R+X; adr={s['source_id']:s['address'] for s in S}
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,16)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,17)]: bad('ids of the sources or quotations')
if [q['source_id'] for q in Q]!='S1 S1 S1 S1 S1 S2 S3 S3 S3 S9 S9 S10 S11 S11 S12 S5'.split(): bad('a quotation with another source')
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
for q in Q: need(q['words'])
M='January February March April May June July August September October November December'.split(); d=lambda x:f'{M[int(x[5:7])-1]} {int(x[8:])}'; cents=lambda g:round(float(g['dollars'])*100); usd=lambda c:f'${c//100:,}'
link=lambda s:re.sub(r'S\d+',lambda m:f'[{m[0]}]({adr.get(m[0])})',s)
T=[f"| {d(r['day'])} | {r['what']} | {link(r['source_id'])}"+(f", {r['place']}" if r['place'] else '')+' |' for r in D]
if [l for l in R.split('\n') if re.match(r'\| (February|March|April|July) \d',l)]!=T or len(T)!=14: bad('the table of the days')
if [r['day'] for r in D]!=sorted(r['day'] for r in D): bad('the order of the days')
if len(G)!=6 or len({g['line'] for g in G})!=6 or {g['to'] for g in G}!={'Jobs and Democracy PAC','Defending Our Values PAC','Public First'} or sum(map(cents,G))!=550000000: bad('the six payments')
need(f"Together the group gave its three super PACs {usd(sum(map(cents,G)))} in {len(G)} payments between {d(min(g['day'] for g in G))} and {d(max(g['day'] for g in G))}")
W={'a super PAC':1,'two super PACs':2,'three super PACs':3}
for r in D:
    m=re.fullmatch(r'Public First Action gives (.+) \$([\d,]+)(?: together)?',r['what'])
    if m and (sum(cents(g) for g in G if g['day']==r['day'])!=int(m[2].replace(',',''))*100 or len({g['to'] for g in G if g['day']==r['day']})!=W.get(m[1]) or {g['source_id'] for g in G if g['day']==r['day']}!=set(re.findall(r'S\d+',r['source_id']))): bad('the payments of '+r['day'])
if sum(r['what'].startswith('Public First Action gives') for r in D)!=3: bad('the days of the payments')
day=lambda k:next((date.fromisoformat(r['day']) for r in D if k in r['what']),date.min); gift,oath,ad,vote,told=day('announces $20 million'),day('signs the declaration'),day('TV ad goes on the air'),day('Primary in Illinois'),day('Transformer prints'); terms=day('new terms'); order=day('signs an order for Claude'); close=day('close to an agreement')
if (gift-terms).days!=3 or (gift-order).days!=1 or (close-gift).days!=3 or oath!=ad or (vote-ad).days!=8 or (told-oath).days!=35 or gift!=date(2026,2,12) or oath!=date(2026,3,9): bad('the distances between the days')
need('three days before the gift was announced'); need('on February 15, three days after it'); need('signed the day before the gift was announced'); need('On April 13, five weeks after the statement')
for w in ('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.','no finding that a law was broken.** Neither the statement nor the emails with the Pentagon say that the gift was for a contract.','If the money was barred from elections from the first day, the gift is probably legal.','The papers were read by Claude, which is made by Anthropic, the company in question.',"The eight pages don't say that the money can't be used for elections.",'No filing says whose money the group used for the super PACs or for the ad.','None of these emails mentions the gift.','that reason is AI safety.','not mentioning one is not a false statement','The announcement doesn\'t give the day on which the limit was agreed.','That February it was negotiating a contract with the Pentagon.','is about federal elections only','$18,960 of Claude for the State Department',"no report shows Anthropic's money in a super PAC","\"Total Donations This Statement: $0.00\""): need(w)
for w in ('Nothing here says that Anthropic broke the law, that it was cleared, or that somebody signed something untrue.',"That the limit isn't in it doesn't show that there was none.",'It answers other questions, so nothing follows from that.','$18,960 for one month','The papers quoted here name no penalty that rests on talks alone.','Whose money it was stands in no report.','by the statement it had been made by March 9',"Whether it praised or attacked its subject isn't in the form."): need(w,X)
if re.search(r'(?i)\b(oath|sworn|swore)\b',re.sub(r'\([^)\s]*\)','',A)): bad('an oath, where the paper is a declaration under penalty of perjury')
for s in S:
    if '('+s['address']+')' not in A: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
own={'S1':'pages/dkt_6_2_declaration_of_sarah_heck_march_9_2026.pdf','S2':'pages/dkt_114_second_declaration_of_sarah_heck_march_20_2026.pdf'}
for i,f in own.items():
    if not (O/f).is_file() or hashlib.sha256((O/f).read_bytes()).hexdigest()!=next((s['sha256_of_the_saved_file'] for s in S if s['source_id']==i),''): bad('the copy of '+i)
for u in re.findall(r'\]\(([^)]+)\)',A):
    if u.startswith('http'):
        if u not in adr.values(): bad('address '+u)
    elif u!='CARD.png' and not u.startswith('../') and not (O/u).exists(): bad('no file '+u)
flat=lambda x:x.replace('’',"'").replace('“','"').replace('”','"'); pool=[q['words'] for q in Q]+['Head of Policy, Anthropic','Strong Relationship With The Federal Government','Total Donations This Statement: $0.00','With these clarifications, I think we in fact could be close to an agreement','Budzinski Fight for Central IL',"Didn't mention",'Over $20 million','Under penalty of perjury']; body='\n'.join(l for l in A.split('\n') if not l.startswith('!['))
for x in re.findall(r'"([^"\n]+)"',body)+[l[2:] for l in A.split('\n') if l.startswith('> ') and not l.startswith('> **')]:
    if not any(x.strip('., ') in w for w in pool): bad('words that are in no table: '+x[:80])
if '--papers' in sys.argv:
    P=Path(sys.argv[sys.argv.index('--papers')+1]); by={hashlib.sha256(p.read_bytes()).hexdigest():p for p in P.rglob('*') if p.is_file()}; norm=lambda t:re.sub(r'\s+','',flat(t).replace('\u200b','').replace('\u00ad','')); seen={}
    def words(p):
        b=p.read_bytes()
        if b[:4]==b'%PDF':
            t=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,text=True).stdout; return norm('\n'.join(re.sub(r'^\s{0,2}\d{1,2}(?=\s|$)','',l) for l in t.split('\n')))
        return norm(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style)\b.*?</\1>','',b.decode('utf-8','replace')))))
    H={s['source_id']:s['sha256_of_the_saved_file'] for s in S}
    for q in Q+[dict(id='F1',source_id='S13',words='Total Donations This Statement: $0.00'),dict(id='F2',source_id='S13',words='Date of Public Distributions(s): 03/09/2026'),dict(id='F3',source_id='S14',words='GENERAL PRIMARY ELECTION (March 17, 2026)'),dict(id='F4',source_id='S3',words='With these clarifications, I think we in fact could be close to an agreement')]:
        p=by.get(H[q['source_id']])
        if not p: bad(q['id']+' no copy of '+q['source_id']); continue
        if p not in seen: seen[p]=words(p)
        if norm(q['words']) in seen[p]: print(q['id'],'found in',p.name)
        else: bad(q['id']+' is not in '+p.name)
    for g in G:
        p=by.get(H[g['source_id']]); L=[l.split('\x1c') for l in p.read_text(encoding='latin-1').split('\n')] if p else []
        if not any(len(c)>20 and c[2]==g['line'] and c[6].startswith('Public First Action') and g['day'].replace('-','') in c and g['dollars'] in c for c in L): bad('a payment that is not in the report: '+g['line'])
        else: print(g['line'],'found in',p.name)
print(f'{len(D)} days, {len(G)} payments, {len(Q)} quotations, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
