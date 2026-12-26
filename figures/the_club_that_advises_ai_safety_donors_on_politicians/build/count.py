"""Holds this page against its tables.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import csv,hashlib,html,json,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,C,M,S=rows('tables/quotations.tsv'),rows('tables/checks_to_jennings.tsv'),rows('tables/bay_area_checks_by_month.tsv'),rows('sources.tsv'); R,X=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); A=R+X; K={s['source_id']:s for s in S}
flat=lambda x:x.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,14)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,21)]: bad('ids of the sources or quotations')
if ' '.join(q['source_id'] for q in Q)!='S1 S1 S2 S2 S3 S3 S3 S1 S6 S5 S7 S8 S8 S1 S9 S4 S1 S1 S7 S3': bad('a quotation with another source')
for q in Q: need(q['words'].replace('"',"'") if q['id'] not in ('Q5','Q6','Q7') else q['words'])
MON='January February March April May June July August September October November December'.split(); dd=lambda x:f'{MON[int(x[5:7])-1]} {int(x[8:10])}'
W=[c for c in C if c['in_the_13']=='yes']; Z=[c for c in C if c['in_the_13']!='yes']
if len(C)!=14 or len(W)!=13 or [(c['day'],c['giver_as_the_state_prints_it'],c['dollars'],c['source_id']) for c in Z]!=[('2026-02-25','Jay Shooster','1200.00','S10')]: bad('14 checks, 13 of them of March')
if any(c['dollars']!='1200.00' for c in C) or [c['day'] for c in C]!=sorted(c['day'] for c in C) or (W[0]['day'],W[-1]['day'])!=('2026-03-01','2026-03-12'): bad('the sums or days')
if {c['city'] for c in W}!={'Berkeley','Oakland','San Francisco','Burlingame'} or any(c['source_id']!='S11' or c['zip'][:2]!='94' or c['state']!='CA' for c in W): bad('the four cities')
f2=lambda x:f"{x[11:]} ({dd(x)}{', '+x[:4] if x[:4]!='2026' else ''})" if x else 'none'
T=[f"| {dd(c['day'])} | {c['giver_as_the_state_prints_it']} | {c['city']} | ${float(c['dollars']):,.0f} |" for c in C]
if [l for l in R.split('\n') if re.match(r'\| (January|February|March) ',l)]!=T: bad('the table of the checks')
H=rows('tables/three_givers_in_the_federal_record.tsv'); E={c['giver']:c['before'][11:]+'/'+c['after'][11:] for c in H}
if [l for l in R.split('\n') if re.match(r'\| (Peter Lofgren|Zachary Perlman|Claire Zabel) \|',l)]!=[f"| {c['giver']} | {f2(c['before'])} | {f2(c['after'])} |" for c in H] or len(H)!=3: bad('the table of the three')
for c in H:
    w=[x for x in W if x['giver_as_the_state_prints_it']==c['giver'] and x['zip']==c['zip']]
    if len(w)!=1 or not c['before'][:10]<=w[0]['day']<c['after'][:10]: bad('before and after: '+c['giver'])
if E.get('Peter Lofgren')!='Anthropic/Anthropic' or E.get('Claire Zabel')!='Open Philanthropy/Coefficient Giving' or E.get('Zachary Perlman')!='AI Lab Watch/AI Lab Watch': bad('the three with a role')
B=rows('tables/bay_area_checks_of_1200.tsv'); BAY=('940','941','943','944','945','946','947','948','949','950','951')
if any(x['zip'][:3] not in BAY or x['dollars']!='1200.00' for x in B) or [x['day'] for x in B]!=sorted(x['day'] for x in B): bad('a check that is not of 1,200 dollars or not from the Bay Area')
for m in M:
    if sum(x['day'][:7]==m['month'] for x in B)!=int(m['checks_of_1200_from_the_bay_area']): bad('the checks of the month '+m['month'])
if sorted((x['day'],x['giver_as_the_state_prints_it'],x['city'],x['zip']) for x in B if '2026-03-01'<=x['day']<='2026-03-12')!=sorted((x['day'],x['giver_as_the_state_prints_it'],x['city'],x['zip']) for x in W): bad('the 13 in the two tables')
if len(M)!=70 or (M[0]['month'],M[-1]['month'])!=('2021-01','2026-10') or sum(int(m['all_gifts']) for m in M)!=2825: bad('the months')
b={m['month']:int(m['checks_of_1200_from_the_bay_area']) for m in M}
if b['2025-12']!=4 or b['2026-03']!=len(W) or max(v for k,v in b.items() if k!='2026-03')!=4: bad('13 in March 2026 and never more than four')
need('In none of the other 69 months since January 2021 are there more than four'); need('From March 1 to March 12 there are [13 checks of $1,200]('); need('On February 25, 2026 [Jay Shooster gave $1,200]('); need('The 13 checks are $15,600 together.')
if sum(float(c['dollars']) for c in W)!=15600: bad('the sum')
for w in ('On December 23, 2026 Eric Neyman wrote on','**No paper that we found says who asked the 13 to give, or that the club had a hand in it.**','one of its founders gave' if False else "One of its founders gave Delaware's attorney general the legal maximum, and four days later 13 more such checks began","The paper doesn't name her, and it doesn't say that she belongs to the club.","$352 million to AI safety in August 2026 alone","The club's start is of September 2026, the checks are of March.",'Alex Bores lost, and so did Michael A. Smith.','lost the primary on September 15','under March 30, 2026','which is made by Anthropic, one of the companies in this story',"and not a proof that one brought the others.",'So somebody without a friend in the movement can ask, too.','people without a reference can ask, too','has seven questions, and every one has to be answered'): need(w)
for w in ('**No finding.** Nothing here says that anybody broke a rule.','**"Club" is our word.**',"**The joke isn't the club's.**","The state's file has 2,840 lines of gifts to Jennings since 2021",'940, 941 and 943 to 951','They are not in the 13.','The four of December 2025 are of three people and a law firm.','Its page asks search engines not to list it','After the primary it starts anew.','three of them from people who list Open Philanthropy or Coefficient Giving','five more checks of $1,200 came from Washington, Princeton, New York and Lexington','About the other ten the page says nothing, so the card says that at least one of the 13 worked at Anthropic.',"an app for private messages","in the copy that Yahoo printed"): need(w,X)
for s in S:
    if '('+s['address']+')' not in A and s['source_id'] not in ('S12','S13'): bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
ok={s['address'] for s in S}|{'https://github.com/kevinnbass/anthropic-political-money-and-network/tree/main/figures/both_attorneys_general_who_watch_openai'}
for u in re.findall(r'\]\(([^)]+)\)',A):
    if u.startswith('http'):
        if u not in ok: bad('address '+u)
    elif u!='CARD.png' and not u.startswith('../') and not (O/u).exists(): bad('no file '+u)
pool=[q['words'].replace('"',"'") for q in Q]+['Good on AI policy','Perlman, Zachary Stein','Stein-Perlman, Zach','Club','a donor advisory','an advocacy organization','Signal','donor expression of interest','Friends of Kathy Jennings','noindex, nofollow, noarchive']
body='\n'.join(l for l in A.split('\n') if not l.startswith('!['))
for x in re.findall(r'"([^"\n]+)"',body)+[l[2:] for l in A.split('\n') if l.startswith('> ') and not l.startswith('> **')]:
    if not any(x.strip('., ') in w for w in pool): bad('words that are in no table: '+x[:80])
days={'March 12, 2026','December 23, 2026','December 24, 2026','February 25, 2026','March 30, 2026','October 26, 2026'}
for x in re.findall(r'(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, 20\d\d',body):
    if x not in days: bad('date '+x)
if '--papers' in sys.argv:
    P=Path(sys.argv[sys.argv.index('--papers')+1]); by={hashlib.sha256(p.read_bytes()).hexdigest():p for p in P.rglob('*') if p.is_file()}; norm=lambda t:re.sub(r'[\s\u200b\u2060\u00ad]+','',flat(t)).replace('"',"'"); n=0
    for q in Q:
        p=by.get(K[q['source_id']]['sha256_of_the_saved_file'])
        if not p: bad(q['id']+' no copy of '+q['source_id']); continue
        b_=p.read_bytes().decode('utf-8','replace'); t=json.loads(b_)['tweet']['text'] if p.suffix=='.json' else html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style)\b.*?</\1>','',b_)))
        if norm(q['words']) in norm(t): n+=1
        else: bad(q['id']+' is not in '+p.name)
    print(n,'of',len(Q),'quotations found in the papers')
print(f'{len(C)} checks, {len(M)} months, {len(Q)} quotations, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
