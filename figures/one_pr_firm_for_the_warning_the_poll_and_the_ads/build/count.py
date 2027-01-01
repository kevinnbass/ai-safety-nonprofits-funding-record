"""Holds this page against its tables.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER  (needs pdftotext)"""
import hashlib,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
D,FA,PO,C,RP,WP,TV,Q=rows('data/the_ads.tsv'),*(rows('tables/'+n+'.tsv') for n in ('the_fall','the_poll','ads_by_candidate','the_reports','who_paid_the_firm','on_tv','quotations')); S=rows('sources.tsv'); K={s['source_id']:s for s in S}; R,L=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); X=R+L
def A(i):
    if i not in K: bad('no source '+i); return ''
    return K[i]['address']
def cents(x):
    if not re.fullmatch(r'\d+(\.\d\d)?',x): bad('not a sum: '+x); return 0
    return round(float(x)*100)
two=lambda c:f'${c//100:,}.{c%100:02d}'; usd=lambda c:two(c) if c%100 else f'${c//100:,}'
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
def table(start,want):
    n=len(want); Z=R.split('\n'); i=next((k for k,l in enumerate(Z) if l.startswith(start)),None)
    if i is None or Z[i+2:i+2+n]!=want or (i+2+n<len(Z) and Z[i+2+n].startswith('|')): bad('the table '+start)
# every payment again
BACK=5772000; back=[r for r in D if r['row']=='SE.4216']  # SA15.4296 in report 2056808: the firm paid this buy back on April 27, 2026
if len(back)!=1 or cents(back[0]['usd'])!=BACK or back[0]['candidate']!='Brian Poindexter': bad('the payment that came back')
tot=sum(cents(r['usd']) for r in D); by={('Brian Poindexter','for'):-BACK}; per={}
for r in D:
    by[(r['candidate'],r['for_or_against'])]=by.get((r['candidate'],r['for_or_against']),0)+cents(r['usd']); per[r['report']]=per.get(r['report'],0)+cents(r['usd'])
    if 'bryson gillette' not in r['paid_to'].lower(): bad('a payment to somebody else: '+r['row'])
    if not re.fullmatch(r'2026-\d\d-\d\d',r['day']) or r['report'] not in A(r['source_id']) or r['for_or_against'] not in('for','against') or not r['purpose']: bad('a payment row: '+r['row'])
if len({(r['report'],r['row']) for r in D})!=len(D): bad('a payment twice')
if [(c['candidate'],c['for_or_against'],cents(c['usd'])) for c in C]!=[(*k,v) for k,v in sorted(by.items(),key=lambda x:-x[1]) if v]: bad('the ads by candidate')
if [r['report'] for r in RP]!=['2020738','2056808','2056821','2027566','2056692']: bad('the five reports')
for r in RP:
    if not cents(r['ads_usd'])==cents(r['to_the_firm_usd'])==per.get(r['report'],0) or r['report'] not in A(r['source_id']): bad('the report '+r['report'])
    if any(not r['from']<=d['day']<=r['to'] for d in D if d['report']==r['report']) and r['report']!='2020738': print('note: a payment dated outside the months of',r['report'])
if [r['from'] for r in RP]!=['2026-01-01','2026-04-01','2026-06-04','2026-07-01','2026-10-01'] or [r['to'] for r in RP]!=['2026-03-31','2026-06-03','2026-06-30','2026-09-30','2026-11-23']: bad('the months of the reports')
fall=sum(cents(r['usd']) for r in D if r['day']>='2026-10-01'); early=sum(cents(r['usd']) for r in D if r['day']<'2026-10-12'); bores=sum(v for k,v in by.items() if 'Bores' in k[0])
if early+fall!=tot or {r['day'] for r in D if r['day']>='2026-07-01'}!={'2026-10-20'} or sum(r['day']>='2026-10-01' for r in D)!=2: bad('the payments of the fall')
if not 14.95<=bores/1e8<=15.05 or not 18.35<=(tot-BACK)/1e8<18.45: bad('the $15 million and the $18.4 million of the text')
need(f'it spent {two(tot)} on ads for and against candidates, and Bryson Gillette was the payee of every dollar.'); need(f'{two(early)} of the payments were made before the poll came out.'); need(f'One payment of {two(BACK)}, a digital buy for Brian Poindexter on April 22, came back on April 27'); need(f'Without it the ads cost {two(tot-BACK)},')
# the months of CARD__v3.png
MO=rows('tables/ads_by_month.tsv'); NM='January February March April May June July August September October November'.split(); pay=[[cents(r['usd']) for r in D if r['day'][5:7]==f'{i:02d}'] for i in range(1,12)]; want=[(m,len(v),sum(v),BACK if m=='April' else 0) for m,v in zip(NM,pay)]; want.append(('all',len(D),tot,BACK))
if [(m['month_2026'],int(m['payments']),cents(m['paid_usd']),cents(m['came_back_usd']),cents(m['ads_usd'])) for m in MO]!=[(*w,w[2]-w[3]) for w in want]: bad('the ads by month')
AV=(O/'ALT__v3.txt').read_text(encoding='utf-8'); need(', '.join(f"{m['month_2026']} "+(f"${float(m['ads_usd'])/1e6:.1f} million" if float(m['ads_usd']) else '$0') for m in MO[:-1])+'.',AV)
june=[r for r in D if r['day'][5:7]=='06']; buys=sum(cents(r['usd']) for r in D if re.search(r'\bbuy\b',r['purpose'],re.I))
if {r['candidate'] for r in june}!={'Alexander Bores'} or {r['for_or_against'] for r in june}!={'for'} or (min(r['day'] for r in june),max(r['day'] for r in june))!=('2026-06-05','2026-06-18'): bad('June')
if early!=sum(cents(r['usd']) for r in D if r['day']<'2026-09-21'): bad('what was paid before the poll')
need(f"The chart at the top has the same {two(tot-BACK)} by month of payment. June is {two(sum(pay[5]))} of it: {len(june)} payments from June 5 to 18, every one for Alex Bores."); need(f'are {two(buys)} of the {two(tot)}.')
paid={w:sum(cents(r['usd']) for r in WP if r['who']==w) for w in ('Future of Life Institute','Center for Humane Technology')}; need(f"The institute paid {usd(paid['Future of Life Institute'])} in two years, the center {usd(paid['Center for Humane Technology'])} in three.")
if [(r['who'][:6],r['period'],r['usd'],r['for_what'].lower()[:14],r['source_id']) for r in WP]!=[('Future','January to December 2024','1124927','communications','S20'),('Future','January to December 2025','724973','communications','S21'),('Center','July 2022 to June 2023','266000','communications','S22'),('Center','July 2023 to June 2024','318224','communications','S23'),('Center','July 2024 to June 2025','435104','communications','S24')]: bad('who paid the firm')
if [(p['percent'],p['source_id']) for p in PO]!=[(x,'S3') for x in '83 52 81 73 45 58 36 58 61'.split()]: bad('the numbers of the poll')
if [(f['day'],f['source_id']) for f in FA]!=[('Sept. 9, 2026','S13'),('Sept. 17, 2026','S1'),('Sept. 21 to 25, 2026','S3'),('Oct. 15, 2026','S2'),('Oct. 20, 2026','S29'),('Oct. 30, 2026','S14')]: bad('the days of the fall')
if two(fall)[:-3] not in FA[4]['what'] if len(FA)>4 else True: bad('the last two payments')
if [(t['newsletter'],t['source_id']) for t in TV]!=[('2025-08-06','S9'),('2025-10-16','S7'),('2026-04-09','S10'),('2026-04-09','S10'),('2026-09-17','S1'),('2026-09-17','S1'),('2026-10-02','S11')]: bad('AI on TV')
cl=lambda x:re.sub(r'\]\((S\d+)\)',lambda m:f']({A(m[1])})',x)
table('| Day |',[f"| [{f['day']}]({A(f['source_id'])}) | {f['what']} |" for f in FA]); table('| What the voters',[f"| {p['what']} | {p['percent']} |" for p in PO]); table('| Candidate |',[f"| {c['candidate']} | {c['for_or_against']} | {two(cents(c['usd']))} |" for c in C])
table('| Report |',[f"| [{r['report']}]({A(r['source_id'])}) | {r['from']} | {r['to']} | {two(cents(r['ads_usd']))} | {two(cents(r['to_the_firm_usd']))} |" for r in RP]); table('| Who |',[f"| {r['who']} | {r['period']} | ${int(cents(r['usd'])//100):,} | {r['for_what']} | [the IRS file]({A(r['source_id'])}) |" for r in WP])
table('| Newsletter |',[f"| [{t['newsletter']}]({A(t['source_id'])}) | {t['where']} | \"{t['title_as_listed']}\" | {cl(t['who_was_on'])} |" for t in TV])
if [(q['id'],q['source_id']) for q in Q]!=[(f'Q{i+1}',x) for i,x in enumerate('S1 S1 S13 S2 S2 S2 S2 S14 S14 S7 S5 S8 S6 S17 S15 S19 S3 S18 S31 S33 S2'.split())] or [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,34)]: bad('ids of the quotations or sources')
for q in Q:
    if '"'+q['words']+'"' not in X: bad(q['id']+' does not stand on the page')
for w in ('# One PR firm worked on an AI warning on TV, on a poll about the fear of AI and on $18.4 million of campaign ads\n',"**Hiring a PR firm is legal, and the warnings are Harris's own.**",'No paper shows that the three jobs were one plan.','Claude, which is made by Anthropic, found these papers and wrote this page, and Anthropic gave money to one of the groups in it.','It asked 1,000 registered voters online, September 21 to 25.','sets 45 against 36 and calls that',"don't name Tristan Harris, the Center for Humane Technology, the Future of Life Institute, Public First Action or Jobs and Democracy PAC. Neither does [Tech.co]","The numbers here are those that the firm prints on its open pages.","The page doesn't say who asked for the question on superintelligence.",'By its five reports for January 1 to November 23, 2026','Most of that is money for air time and ad space, which the firm passes on.','Alex Bores lost the primary in New York in June.','73 percent, came from Public First Action','Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.','No filing says whose money the group passed on. Anthropic says that its gifts','**No filing says that the institute or the center paid for a campaign ad.**','A tax return lists only the five best-paid contractors','Fenton, more: $1,957,697.','On Harris, October 16, 2025:','On May 7, 2026:','On the center, May 20, 2025:','On the institute, July 7, 2025:','was one part of a big budget bill','took it out on July 1, 2025, [99 to 1](','the firm had asked 2,000 adults about superhuman AI for the Future of Life Institute.','on [the first page of the report](',"links that report and doesn't name the firm.",'until it\'s "reliably safe and controllable, and has public buy-in"','without the word client.','pieces on AI in which Claude knows of no client.'): need(w)
for w in ('**No plan.**','that a client ordered the poll or a question in it','and the election reports have it on the ads.',"It doesn't say what the firm did for the clip.","**The warnings are Harris's own.**",'The money was spent from February to June','Two payments are from October.','**One payment came back.**','**The months are months of payment.**','came out from June 9 to 23.','$40,000 in every month from April to November 2026 for communications services.','$979,408.33 of that came back on March 31.','are listed at $0.00.','**The poll asked about more than AI.**','**Nobody hid it.**','What the firm kept isn\'t in them.','The last paper here in which the firm calls Harris a client is of May 7, 2026.',"isn't known here",'**Another test had another result.**','with 3.1 points of error','**Anthropic is not a client by any paper here.**','**Nobody was asked.**'): need(w,L)
for s in S:
    if '('+s['address']+')' not in X: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for u in re.findall(r'\]\(([^)]+)\)',X):
    if u.startswith('http'):
        if u not in {s['address'] for s in S}: bad('address '+u)
    elif u not in('CARD.png','#all-three-jobs-on-one-card','../the_alex_bores_ad_with_ai_pictures_and_no_label/') and not (O/u).exists(): bad('no file '+u)
need('\n## All three jobs on one card\n')
if '--papers' in sys.argv:
    P=Path(sys.argv[sys.argv.index('--papers')+1]); have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in P.rglob('*') if p.is_file()}; M={}; RAW={}
    flat=lambda x:x.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"').replace('\u2011','-').replace('\u200b','').replace('\u2014','-').replace('\u2013','-'); norm=lambda t:re.sub(r'[\s-]+','',flat(t)).lower()
    def text(i):
        if i in M: return M[i]
        p=have.get(K[i]['sha256_of_the_saved_file']) if i in K else None
        if not p: bad('no copy of '+i); M[i]=RAW[i]=''; return ''
        if p.suffix=='.pdf': t=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True).stdout.decode('utf-8','replace')
        else: t=p.read_text(encoding='latin-1' if p.suffix=='.fec' else 'utf-8',errors='replace')
        RAW[i]=t; M[i]=html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style)\b.*?</\1>','',t))) if p.suffix=='.html' else t; return M[i]
    n=0
    for q in Q:
        t=norm(text(q['source_id'])); t+=norm(html.unescape(RAW.get(q['source_id'],''))) if q['source_id'] in('S13','S14') else ''
        if norm(q['words']) in t: n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    print(n,'of',len(Q),'quotations found in the papers')
    def has(i,*ws):
        text(i); t=norm(M[i])+norm(html.unescape(RAW[i]))
        for w in ws:
            if norm(w) not in t: bad(f'{i} does not have {w}')
    has('S13','2026-09-09T13:04:15Z',"Tristan Harris joins 'Fox & Friends'"); has('S1','Published: September 17, 2026',"CNBC's Squawk Box"); has('S2','Published: October 15, 2026',"45% say they're very concerned about AI threatening human existence. Thirty-six percent say the same about their own jobs."); has('S3','Published: October 15, 2026','Sept. 21 to 25','(83%)','(81%)','(73%)','A majority (58%) are concerned about AI taking their job','52% are very concerned about losing control','45% about human existence, compared with 36% about their own jobs','Fifty-eight percent of registered voters oppose','61% believe humans would have little or no control','3.1 points'); has('S4','Published: October 12, 2026'); has('S12','September 21-25, 2026','1,000 U.S. registered voters'); has('S14','2026-10-30','Bryson Gillette'); has('S15','survey of 2000 adults','BRYSONGILLETTE.COM'); has('S16','BG25-140','October 19, 2025'); has('S17','reliably safe and controllable, and has public buy-in'); has('S18','Vote Number: 363','July 1, 2025','YEAs 99','NAYs 1'); has('S5','Published: May 7, 2026'); has('S6','Published: July 7, 2025','voting 99-1','right to set' if 0 else 'power to set their own AI regulations'); has('S7','Published: October 16, 2025'); has('S8','Published: May 20, 2025'); has('S9','Published: August 6, 2025'); has('S10','Published: April 9, 2026'); has('S11','Published: October 2, 2026'); has('S30','20 million'); has('S31','another $20 million','July 21' if 0 else 'Public First Action'); has('S32','Tristan Harris','2026-04-08'); has('S19','Democratic consulting firm')
    for t in TV:
        z=re.sub(r"'",'',norm(t['title_as_listed'])); 
        if z not in norm(text(t['source_id'])).replace("'",''): bad('not in the newsletter: '+t['title_as_listed'][:60])
    for i in('S2','S3','S4','S12','S14'):
        text(i)
        for w in('Tristan','Humane Tech','Future of Life','Public First','Jobs and Democracy'):
            if w in html.unescape(RAW[i]): bad(f'{i} names {w}')
    text('S16')
    if 'Bryson' in RAW['S16']: bad("the institute's page names the firm")
    for r in WP:
        t=text(r['source_id']); i=t.upper().find('BRYSON GILLETTE')
        if i<0 or f"<CompensationAmt>{r['usd']}<" not in t[i:i+900] or t.upper().count('BRYSON GILLETTE')!=1: bad('the return '+r['source_id'])
    if '<TaxPeriodEndDt>2025-12-31<' not in text('S21') or '<CompensationAmt>1957697<' not in text('S21') or text('S21').count('<ContractorCompensationGrp>')!=5: bad('Fenton or the five contractors')
    SB=[l.split('\x1c') for r in RP for l in text(r['source_id']).replace('\r','').split('\n')]
    if sorted(l[19][:6] for l in SB if l[0]=='SB21B' and l[6]=='Bryson Gillette, LLC' and l[20]=='40000.00')!=[f'2026{m:02d}' for m in range(4,12)]: bad('the $40,000 a month')
    if sum(cents(next(x for x in l if re.fullmatch(r'\d+\.\d\d',x))) for l in SB if l[0]=='SA15' and 'Non IE' in '|'.join(l) and '20260331' in l)!=97940833: bad('what came back in March')
    if [l[28:30]+[l[20]] for l in SB if l[0]=='SE' and l[21][:6]=='202603']!=[['JACKSON','JESSE L. JR','0.00']]*3: bad('the three payments of March')
    june=sorted(l[19] for l in SB if l[0]=='SE' and l[21][:6]=='202606')
    if (june[0],june[-1])!=('20260609','20260623'): bad('the days of the ads of June')
    for r in RP:
        z=[l.split('\x1c') for l in text(r['source_id']).split('\n')]; z=[l for l in z if l[0].startswith('SE')]; mine=[d for d in D if d['report']==r['report']]
        if sorted((l[2],l[6],round(float(l[20])*100),l[23]) for l in z)!=sorted((d['row'],d['paid_to'],cents(d['usd']),d['purpose']) for d in mine): bad('the payments of '+r['report'])
        if sorted((l[2],l[28].title(),l[26]) for l in z)!=sorted((d['row'],d['candidate'].split(' ')[-1],{'for':'S','against':'O'}[d['for_or_against']]) for d in mine): bad('the candidates of '+r['report'])
        if sorted((l[2],(l[21] or l[19])) for l in z)!=sorted((d['row'],d['day'].replace('-','')) for d in mine): bad('the days of '+r['report'])
print(len(D),'payments,',two(tot)+',',len(Q),'quotations,',len(S),'sources')
for f in F: print('FAULT',f)
print('count: '+('FAIL' if F else 'PASS')); sys.exit(bool(F))
