"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q=rows('tables/quotations.tsv'); S=rows('sources.tsv'); A={s['source_id']:s for s in S}; R,LI=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); Y=R+LI
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
if [(q['id'],q['source_id']) for q in Q]!=[(f'Q{i+1}',x) for i,x in enumerate('S1 S1 S2 S5 S5'.split())] or [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,8)]: bad('ids of the quotations or sources')
for q in Q:
    if q['words'] not in R: bad(q['id']+' does not stand on the page')
SAY='Anthropic announced $20 million for Public First Action on '
for w in ('# Asked what red flags voters should look for in candidates on AI safety, Brad Carson names the donors first. Public First Action, the group that Carson runs, doesn\'t disclose its own\n','He runs Public First Action, a political nonprofit with three super PACs under it.','**It does not show that a rule was broken, or that Carson hid Anthropic\'s money.**','Claude, which is made by Anthropic, read the papers and wrote this page.','A machine wrote the text of the talk.',SAY+'[Feb. 12, 2026](','and another $20 million on [July 21](','It says that its money can\'t be used to influence elections.','**Others, without a name.**','85 cents of every dollar that came into them from outside came from Public First Action itself.','No filing says whose money the group passed on.','| A candidate for Congress or the White House | yes, everybody who gives more than $200 in an election cycle ([the law](','| A super PAC | yes, everybody who gives more than $200 in a year ([the same law](','| A nonprofit of Public First Action\'s kind | mostly not.','**He didn\'t duck in that talk.**','**He said that none of his points decides it alone.**','"none of which alone are dispositive, but, in combination, might be revelatory"','"not a disqualifier"','**He spoke of candidates and not of groups.**','**Sirota had named the donors in the question.**','**The group says openly that it doesn\'t name its donors,** and it\'s legal.','**The other side does it, too.**','His second point is "a bit of humility", the third is "hiring the right people around you".'): need(w)
for w in ('**That a rule was broken.**','**That Carson kept quiet about Anthropic.**','**That he meant his own group.**','**Who the other donors are,**','**Every word by ear.** A machine wrote the text, twice.','**When the talk was recorded.**','**Whose money Public First Action passed on.** '+SAY+"Feb. 12, 2026, and another $20 million on July 21, and says that its money can't be used to influence elections.",'**Small gifts.**'): need(w,LI)
for s in S:
    if '('+s['address']+')' not in Y: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for u in re.findall(r'\]\(([^)\s]+)\)',Y):
    if u.startswith('http'):
        if u not in {s['address'] for s in S}: bad('address '+u)
    elif u.startswith('../'):
        if u not in ('../who_gave_to_the_two_ai_super_pac_networks_95_cents_and_15_cents/',): bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
norm=lambda t:re.sub(r'[\s-]+','',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"').replace('\u2010','-').replace('\u00a0',' ')).lower()
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; Z={}
    for i,s in A.items():
        p=have.get(s['sha256_of_the_saved_file'])
        if not p: bad('no copy of '+i); continue
        t=p.read_text(encoding='utf-8',errors='replace')
        Z[i]=' '.join(re.sub(r'^([A-Z]: |\[Speaker \d+\] )','',l.split('\t')[-1].strip('"').replace('""','"')) for l in t.split('\n')) if p.suffix=='.tsv' else html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',t)))
    n=0
    for q in Q:
        if norm(q['words']) in norm(Z.get(q['source_id'],'')): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    print(n,'of',len(Q),'quotations found in the papers')
    for i,w in (('S1','What do you say to those who are a little bit suspicious of that?'),('S1','none of which alone are dispositive, but, in combination, might be revelatory'),('S1','a bit of humility'),('S1','hiring the right people around you'),('S1','that is the group that Anthropic contributed to'),('S2','April 02, 2026, 9:05 AM'),('S3','Published Feb 12, 2026'),('S4','bringing our total support to $40 million'),('S6','Exceeds $200'),('S7','aggregate amount or value in excess of $200 within the calendar year (or election cycle, in the case of an authorized committee of a candidate for Federal office)')):
        if norm(w) not in norm(Z.get(i,'')) and not (i=='S1' and norm(w) in norm(re.sub(r'\bB: ','',Z.get(i,'')))): bad(i+' does not have '+w)
print(len(Q),'quotations,',len(S),'sources')
for f in F[:40]: print('FAULT',f)
print('count: '+('FAIL' if F else 'PASS')); sys.exit(bool(F))
