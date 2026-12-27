"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q=rows('tables/quotations.tsv'); S=rows('sources.tsv'); A={s['source_id']:s for s in S}; R,LI=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); Y=R+LI
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
if [(q['id'],q['source_id']) for q in Q]!=[(f'Q{i+1}',x) for i,x in enumerate('S1 S1 S1 S1 S2 S4 S7 S8'.split())] or [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,14)]: bad('ids of the quotations or sources')
for q in Q:
    if q['words'] not in R: bad(q['id']+' does not stand on the page')
K=rows('tables/members.tsv'); W={g:[k['member'] for k in K if k['list']==g] for g in ('TechNet','NetChoice')}
if {k['list'] for k in K}!=set(W) or any(len(set(v))!=len(v) for v in W.values()): bad('members: a list or a member twice')
for g in W:
    if W[g]!=[x for x in W[g] if x] or [k['page'] for k in K if k['list']==g and k['page'] not in {s['address'] for s in S}]: bad('members of '+g+': a page that is no source')
    need(f'each with its logo, {len(W[g])} on December 24, 2026')
if not {'Google','Meta','Amazon','Anthropic'}<=set(W['TechNet']) or not {'Google','Meta','Amazon'}<=set(W['NetChoice']) or 'Anthropic' in W['NetChoice']: bad('who stands on which list')
SAY='Anthropic announced $20 million for Public First Action on '
for w in ('# Brad Carson named NetChoice and TechNet as examples of groups with "a front door that\'s labeled something differently". Both show their members, and Anthropic is one of TechNet\'s. Carson\'s Public First Action doesn\'t name its donors\n','Brad Carson runs two groups.','had Carson on for the first one.','| an association of technology companies, Carson\'s example | an association of technology companies, Carson\'s other example | a political nonprofit with three super PACs, Carson runs it |','| TechNet announced it as a new member on [June 6, 2024](','). It is on the list on December 24, 2026 | not on the list | named itself: $20 million on [Feb. 12, 2026](','| the list doesn\'t say | the list doesn\'t say | not known, except for what Anthropic announced |','**Google, Meta and Amazon, the three companies that Carson named, stand on both lists.**','**Google, Meta and Amazon, the three that Carson named, do stand on both lists.**','**It does not show that Carson meant Public First Action, or that anybody hid anything in that talk.**','Claude, which is made by Anthropic, read the papers and wrote this page.',SAY+"Feb. 12, 2026, and another $20 million on July 21. It says that its money can't be used to influence elections.",'No filing says whose money the group passed on.','**He was there for the other group, and said who started it:**','**He has said elsewhere that Anthropic gives.**','In the whole talk it doesn\'t come up.','**A member isn\'t a donor.**','**He said "a lot of groups" and "like an example being".**'): need(w)
for w in ('**That Carson hid something in that talk.**','**That TechNet or NetChoice does work for a company with a wrong label.**','**What the members pay.** The two lists show the members, not what each one pays.','**Who was a member before.**','**Every word by ear.**','**When the talk was recorded.**','**Whose money Public First Action passed on.** '+SAY+"Feb. 12, 2026, and another $20 million on July 21, and says that its money can't be used to influence elections."): need(w,LI)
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
        Z[i]=subprocess.run(['pdftotext',str(p),'-'],capture_output=True,text=True).stdout if p.suffix=='.pdf' else ' '.join(re.sub(r'^([A-Z]: |\[Speaker \d+\] )','',l.split('\t')[-1]) for l in p.read_text(encoding='utf-8').split('\n')) if p.suffix=='.tsv' else html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',p.read_text(encoding='utf-8',errors='replace'))))
    n=0
    for q in Q:
        if norm(q['words']) in norm(Z.get(q['source_id'],'')): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    print(n,'of',len(Q),'quotations found in the papers'); raw=have.get(A['S3']['sha256_of_the_saved_file']); raw=raw.read_text(encoding='utf-8',errors='replace') if raw else ''
    if 'https://www.technet.org/membership/anthropic/' not in raw: bad('Anthropic is not on the list of members')
    un=lambda x:html.unescape(html.unescape(x)); read=lambda i:have[A[i]['sha256_of_the_saved_file']].read_text(encoding='utf-8',errors='replace') if A[i]['sha256_of_the_saved_file'] in have else ''
    TN=[(un(x),A[i]['address']) for i in ('S3','S9','S10','S11','S12') for x in re.findall(r'itemid="https://www\.technet\.org/membership/[^"]+" content="([^"]*)"',read(i))]; NC=read('S13'); cut=NC[max(NC.find('<div class="member member-'),0):]
    if TN!=[(k['member'],k['page']) for k in K if k['list']=='TechNet']: bad('members: not the list of TechNet')
    if sum(read(i).count('<div class="member-grid-item"') for i in ('S3','S9','S10','S11','S12'))!=len(W['TechNet']): bad('members: another number of logos at TechNet')
    if [un(x) for x in re.findall(r'<div class="member member-[^>]*>\s*<!--<img[^>]*alt="([^"]*)"',cut)]!=W['NetChoice'] or NC.count('<div class="member member-')!=len(W['NetChoice']): bad('members: not the list of NetChoice')
    for i,w in (('S2','TechNet Welcomes Four New Members: Anthropic, Block, Rover, and SV Angel'),('S2','June 6, 2024'),('S4','April 02, 2026, 9:05 AM'),('S5','Published Feb 12, 2026'),('S6','bringing our total support to $40 million'),('S1','as president of Americans for Responsible Innovation')):
        if norm(w) not in norm(Z.get(i,'')): bad(i+' does not have '+w)
    if 'publicfirst' in norm(Z.get('S1','')) or 'superpac' in norm(Z.get('S1','')): bad('the group does come up in the talk')
print(len(Q),'quotations,',len(S),'sources,',len(W['TechNet']),'and',len(W['NetChoice']),'members')
for f in F[:40]: print('FAULT',f)
print('count: '+('FAIL' if F else 'PASS')); sys.exit(bool(F))
