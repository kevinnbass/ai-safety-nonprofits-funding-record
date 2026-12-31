"""Holds this page against its tables.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,subprocess,sys
from datetime import datetime
from pathlib import Path
O=Path(__file__).resolve().parents[1]; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,T,C,D,S=(rows(n) for n in ('tables/quotations.tsv','tables/the_two_ads.tsv','tables/the_counts.tsv','tables/the_days.tsv','sources.tsv')); R,X=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); A=R+X; adr={s['source_id']:s['address'] for s in S}; H={s['source_id']:s['sha256_of_the_saved_file'] for s in S}
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,23)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,37)]: bad('ids of the sources or quotations')
if [q['source_id'] for q in Q]!='S1 S1 S1 S6 S1 S1 S4 S4 S3 S3 S3 S3 S3 S5 S1 S1 S7 S8 S9 S13 S1 S4 S14 S19 S18 S1 S21 S22 S20 S1 S20 S4 S1 S1 S21 S10'.split(): bad('a quotation with another source')
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
for q in Q:
    if q['id'] in ('Q1','Q10','Q32'): continue      # these three stand behind the tables, not in the text
    need(q['words'],A)
lk=lambda x:', '.join(f'[{s}]({adr.get(s)})' for s in x.split())
for r in T: need(f"| {r['what']} | {r['Freedom Path, 2012']} | {r['Public First Action, 2026']} | {lk(r['source_ids'])} |")
for r in C: need(f"| {r['who']} | {r['when']} | {r['politics']} | {r['out_of']} | {r['percent']} | {lk(r['source_id'])}, page {r['page']} |")
for r in D: need(f"| {r['day']} | {r['what']} | {lk(r['source_id'])} |")
num=lambda x:float(re.sub(r'[^\d.]','',x)); day=lambda x:datetime.strptime(x,'%B %d, %Y')
got=[100*num(r['politics'])/num(r['out_of']) for r in C]
if [round(got[0]),round(got[1],2),round(got[2]),round(got[3])]!=[60,51.80,78,31] or [r['percent'] for r in C]!=['about 60','51.80','about 78','about 31']: bad('the percentages')
t={r['what']:(r['Freedom Path, 2012'],r['Public First Action, 2026']) for r in T}; first,vote=t['first day on TV'],t['the next vote inside the party']; gap=[str((day(','.join(v.split(',')[:2]))-day(f)).days) for f,v in zip(first,vote)]
if gap!=['31','8'] or list(t['days in between'])!=gap: bad('the days between the ad and the vote')
if day(first[1]).year-day(first[0]).year!=14: bad('14 years')
if (day('February 20, 2020')-day('January 21, 2011')).days//365!=9: bad('nine years')
key=[datetime.strptime(r['day'],'%B %d, %Y' if ',' in r['day'] else '%B %Y') for r in D]
if key!=sorted(key) or len(D)!=16: bad('the days are not in order')
for w in ('**Nothing here says that Public First Action broke a rule, or that the IRS is looking into it.**','We don\'t know if the IRS asked it anything.','And the no to Freedom Path isn\'t settled','read by Claude, which is made by Anthropic, and Anthropic funds Public First Action','On the second one nobody has ruled.','heard twice by an AI model','Freedom Path didn\'t give them.','But the judge gave no status:','a new group has to send the IRS','is not known here','$30.9 million in 25 payments','Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.','No filing says whose money paid for the ad.','Freedom Path answered "No."','who ran against Senator Hatch','## Two ads, 14 years apart','That is an argument of one side. No court has said so.','## 54 percent, and a yes','two groups that were against it','no reason was given in public','in the part that Republican staff wrote for its chairman, Orrin Hatch','The judge chose none of them.','Most asked anyway:'): need(w)
for w in ("hasn't ruled on its ads","isn't public before its tax return",'the words of Reuters for what a spokesman said',"**52 percent isn't a line.**",'rests on its first count of 2013','That was a remark and no rule.','The two ads on the health care law are out.','were openly against a candidate','**The two ads are alike, not the same.**','The first was 31 days before the vote, the second 8.','the IRS disputes that it discriminated','From 2014 to 2019 the IRS had stopped its review','was never made public','last updated on December 10, 2026','A letter of the IRS to a group isn\'t public.','is not a party in the case','the two super PACs next to the group had $23,284,052.67 from it','would be 31 percent of it','Money raised after August would make that less.','What it really spent isn\'t known.','and no paper says so','the lowest of three shares','and not a ruling','from a letter of its opponents','that was written for Senator Hatch','The IRS gave no public reason for its yes','**A notice is only the start.**','$159,400 by Freedom Path\'s own','The words of the second are from the film on YouTube.','almost the same title','What the TV version says isn\'t known here.'): need(w,X)
if round(100*30859052.67/100e6)!=31 or round(360748.91+193001.90,2)!=553750.81: bad('the sums in the limits')
for s in S:
    if '('+s['address']+')' not in A: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for u in re.findall(r'\]\(([^)]+)\)',A):
    if u.startswith('http'):
        if u not in adr.values(): bad('address '+u)
    elif u not in ('CARD.png','../how_much_of_public_first_actions_money_went_to_politics/') and not (O/u).exists(): bad('no file '+u)
if '--papers' in sys.argv:
    P=Path(sys.argv[sys.argv.index('--papers')+1]); file={hashlib.sha256(p.read_bytes()).hexdigest():p for p in P.rglob('*') if p.is_file()}; norm=lambda t:re.sub(r'[\s"\u201c\u201d\u2018\u2019\'\u200b\u00ad\u2060]+','',t).lower(); pages={}
    def words(p):
        b=p.read_bytes()
        if b[:4]==b'%PDF': return [norm(x) for x in subprocess.run(['pdftotext',str(p),'-'],capture_output=True,text=True).stdout.replace('-\n','').split('\f')]
        if p.suffix=='.fec': return [norm(b.decode('utf-8','replace'))]
        return [norm(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style)\b.*?</\1>','',b.decode('utf-8','replace')))))]
    def look(name,s,w,where=None):
        p=file.get(H[s])
        if not p: bad(name+' no copy of its paper'); return
        if p not in pages: pages[p]=words(p)
        t=pages[p] if where is None else pages[p][where-1:where]
        if norm(w) not in ''.join(t): bad(f'{name} is not in {p.name} {where or ""}')
        else: print(name,'found in',p.name,where or '')
    for q in Q:
        m=re.fullmatch(r'page (\d+)',q['place']); look(q['id'],q['source_id'],q['words'],int(m[1]) if m else None)
    for n,s,w,g in (('ad 1','S3','Tell them to keep fighting for the Balanced Budget Amendment.',8),('ad 1','S2','Tell SENATORS HATCH',23),('ad 1','S4','Call Senators Hatch and Lee: Tell them to keep fighting for the',11),('on TV','S3','Beginning on March 21, 2012',7),('vote','S3','Republican State Convention on April 21, 2012',7),('vote','S16','Illinois Primary',None),('vote','S16','03/17/2026',None),('ad 2','S10','20260309',None),('ad 2','S10','104964.75',None),('ad 2','S10','Budzinski Fight for Central IL',None),('count 1','S3','about $550,000 (that is 60% of $917,435)',11),('count 3','S5','78 percent of its total program expenses',26),('count 4','S15','$360,748.91',17),('count 4','S15','Approx. 31%',17),('first no','S1','September 30, 2013',15),('last no','S1','February 20, 2020',18),('stopped','S1','paused its review',16),('Lerner','S1','Four days prior to the TIGTA Report',13),('sued','S3','May 20, 2020',None),('No','S4','Freedom Path answered No.',2),('never public','S6','no one has publicly determined why the pending applications were mailed',None),('first gift','S12','$20 million',None),('60 days','S17','not later than 60 days after the organization is established',None),('docket','S7','Dec. 10, 2026',None),('disputes','S1','intentionally discriminated against any group',14),('51.5','S21','(51.5%)',3),('2.5','S21','an additional 2.5 percent',3),('Nov. 4','S21','dated November 4, 2015',1),('no reason','S21','without public explanation',1),('three shares','S15','Approx. 34%',17),('others','S15','$193,001.90',17),('$159,400','S3','$159,400',None),('Hatch part','S20','ADDITIONAL VIEWS OF SENATOR HATCH PREPARED BY REPUBLICAN STAFF',None),('chose none','S1','neither Party has yet given the Court a satisfying way to do so',60),('$100 million','S9','raised $100 million so far',None)): look(n,s,w,g)
print(f'{len(T)} lines on two ads, {len(C)} counts, {len(D)} days, {len(Q)} quotations, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
