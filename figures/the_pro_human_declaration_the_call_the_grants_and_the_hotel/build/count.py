"""Holds this page against its tables.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,subprocess,sys
from datetime import date
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,G,N,P,S=(rows(n) for n in ('tables/quotations.tsv','tables/grants_to_signers.tsv','tables/organizations_on_the_list.tsv','tables/the_14_projects.tsv','sources.tsv')); R,X=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); A=R+X; adr={s['source_id']:s['address'] for s in S}; H={s['source_id']:s['sha256_of_the_saved_file'] for s in S}
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,21)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,27)]: bad('ids of the sources or quotations')
if [q['source_id'] for q in Q]!='S1 S1 S1 S1 S1 S1 S4 S4 S4 S4 S5 S5 S5 S6 S7 S7 S8 S9 S3 S11 S14 S13 S17 S20 S10 S1'.split(): bad('a quotation with another source')
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
inlim={'Q20','Q21','Q22','Q23','Q24'}
need('The page of the call carries December 19, 2024 as its day, and its first sentence is: "')
for q in Q: need(q['words'],X if q['id'] in inlim else R)
c=lambda g:round(float(g['dollars_recommended'])*100); usd=lambda L:f"${sum(map(c,L))//100:,}"; B=[g for g in G if g['before_or_after_the_hotel']=='before']; Z=[g for g in G if g['before_or_after_the_hotel']=='after']
if len(G)!=12 or len(B)!=10 or len(Z)!=2 or len({g['signer_as_printed'] for g in B})!=10 or len({g['address'] for g in G})!=12 or [g['signer_as_printed'] for g in Z]!=['Faith Matters','New Polity Magazine']: bad('the twelve grants')
if any(not re.fullmatch('[0-9a-f]{64}',g['sha256_of_the_saved_page']) or g['source_id'] not in adr or g['known_by'] not in ('a printed year','the round') for g in G): bad('a grant without a paper')
if [sum(map(c,L)) for L in (B,Z)]!=[493386400,22500000]: bad('the sums of the grants')
Y,U=([g for g in B if g['known_by']==k] for k in ('a printed year','the round'))
need(f"**{len(B)} groups, {usd(B)}, before the meeting.** For {usd(Y)} of it a year stands in the institute's own papers. For {usd(U)} it's the round: decisions were planned for June 2025. After the meeting came {usd(Z)} more: {usd([g for g in Z if g['signer_as_printed']=='Faith Matters'])} to Faith Matters again, and {usd([g for g in Z if g['signer_as_printed']=='New Polity Magazine'])} to New Polity, whose magazine is on the list and not among the {len(B)}.")
T=[f"| [{g['signer_as_printed']}]({g['address']}) | {usd([g])} | {g['round']} | {g['how_we_know'].split('; ')[0]} |" for g in sorted(B,key=lambda g:-c(g))]
if [l for l in R.split('\n') if l.startswith('| [')]!=T: bad('the table of the grants')
M='January February March April May June July August September October November December'.split()
def day(x):
    a,m,y=x.replace(',','').split(); return date(int(y),M.index(m)+1,int(a))
late=[day(g['page_of_the_grant_is_of']) for g in B if day(g['page_of_the_grant_is_of'])>date(2026,3,4)]; W='zero one two three four five six seven eight nine ten'.split()
need(f"For {W[len(late)]} of the {len(B)} it is later than the declaration, {W[late.count(date(2026,5,12))]} times May 12 and {'twice' if late.count(date(2026,7,17))==2 else '?'} July 17, 2026.")
if len(late)!=late.count(date(2026,5,12))+late.count(date(2026,7,17)): bad('another day of a page')
none=[o for o in N if o['grant_page_at_the_institute']!='yes']; st={g['signer_as_printed'] for g in G}
if len({o['organization_as_printed'] for o in N})!=len(N) or {o['organization_as_printed'].replace('’',"'") for o in N if o not in none}!=st or len(st)!=11: bad('the list of the organizations')
need(f"{len(none)} of the {len(N)} organizations on the list have no grant page of their own at the institute."); need(f'It has 315 entries under {len(N)} different names.',X)
if [o['organization_as_printed'] for o in N if o['grant_page_at_the_institute'] not in ('yes','none found')]!=['Organized Intelligence'] or not all('Organized Intelligence' in p for p in ['Organized Intelligence stands' if '**Organized Intelligence** stands on the list, too. Both grants to Faith Matters are for it' in X else '']): bad('Organized Intelligence')
for w in ('American Federation of Teachers','SAG-AFTRA','AFL-CIO Tech Institute'):
    if w not in {o['organization_as_printed'] for o in none}: bad('not among those without a grant: '+w)
if len(P)!=14 or len({p['grant_to'] for p in P})!=14: bad('the 14 projects')
need(f"[14 projects](tables/the_14_projects.tsv), {usd(P)} together"); flat=lambda x:x.replace('’',"'").replace('“','"').replace('”','"')
for a in ('mobilize trade unions in Germany','Building Parent Power for AI Safety',"map the Buddhist landscape's potential for AI safety engagement"):
    if not any(a in flat(p['words_of_the_institute']) for p in P): bad('not among the projects: '+a)
key=lambda x:re.sub('foundation|education|fund|us$|inc|[^a-z]','',flat(x).lower().replace('ō','o'))
for g in B:
    if g['known_by']=='the round':
        m=[p for p in P if key(p['grant_to'])==key(g['grant_to'])]
        if len(m)!=1 or c(m[0])!=c(g) or not m[0]['among_the_signers'].startswith('yes'): bad('a grant that differs from the page of the call: '+g['grant_to'])
need('of the 14 groups that were picked in this call eight are not on the list',X)
if sum(p['among_the_signers'].startswith('yes') for p in P)!=6: bad('the projects of the signers')
if (date(2026,2,9)-date(2026,1,28)).days!=12 or (date(2026,3,7)-date(2026,3,4)).days!=3: bad('the distances between the days')
for w in ('**No page that we found ties a grant to a signature.**','The institute prints its grants itself.','read and the grants counted by Claude, which is made by Anthropic. The institute takes no money from Anthropic, but one of its five directors, Jaan Tallinn, led Anthropic\'s first funding round.','twelve days after the meeting',"Bernie Sanders isn't.","That's meant as a joke.",'three days after the declaration came out, [the page of the call]('+adr.get('S12','')+') named no recipient and no sum.','It went through a foundation in between','in one sum of $21,211,771 with other things','was at the meeting and likes the declaration','were told before by [Effort]','Letters were due on February 4, 2025','What the institute calls "Amount recommended"'.replace('What','what'),'[$150,000]('): need(w)
for w in ('Nothing here says that anybody was paid to sign, was told what to sign, or doesn\'t mean it.','Nothing here says that the ten groups were there.','the day on which the money reached them is not known','Nothing here says that anybody hid a grant, or why the names came later.','was picked for $500,000 in the same round, and that sum is not in ours','Not every grant here was for a movement.','Elon Musk gave it money after 2014.','Many people have it and nobody pays them for it.','names the round and not the group','it is not counted as an eleventh group'): need(w,X)
for s in S:
    if '('+s['address']+')' not in A: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
ok=set(adr.values())|{g['address'] for g in G}
for u in re.findall(r'\]\(([^)]+)\)',A):
    if u.startswith('http'):
        if u not in ok: bad('address '+u)
    elif u!='CARD.png' and not u.startswith('../') and not (O/u).exists(): bad('no file '+u)
pool=[q['words'] for q in Q]+[flat(p['words_of_the_institute']) for p in P]+['Multistakeholder Engagement','Amount recommended',"Protect What's Human",'Completed','At least']; body='\n'.join(l for l in A.split('\n') if not l.startswith('!['))
long=[w for w in pool if '"' in w]
for w in long: body=body.replace(w,'')
for x in re.findall(r'"([^"\n]+)"',body)+[l[2:] for l in body.split('\n') if l.startswith('> ') and not l.startswith('> **')]:
    if not any(x.strip('., ') in w for w in pool): bad('words that are in no table: '+x[:80])
if '--papers' in sys.argv:
    D=Path(sys.argv[sys.argv.index('--papers')+1]); by={hashlib.sha256(p.read_bytes()).hexdigest():p for p in D.rglob('*') if p.is_file()}; norm=lambda t:re.sub(r'\s+','',flat(t).replace('\u200b','').replace('\u00ad','')).lower(); seen={}
    def words(p):
        b=p.read_bytes()
        if b[:4]==b'%PDF': return norm(subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,text=True).stdout)
        return norm(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style)\b.*?</\1>','',b.decode('utf-8','replace')))))
    def look(name,h,w,no=False):
        p=by.get(h)
        if not p: bad(name+' no copy of its paper'); return
        if p not in seen: seen[p]=words(p)
        if (norm(w) in seen[p])==no: bad(f"{name} is {'in' if no else 'not in'} {p.name}")
        else: print(name,'not in' if no else 'found in',p.name)
    for q in Q:
        if q['source_id']=='S10': print(q['id'],'is sound, heard twice')
        else: look(q['id'],H[q['source_id']],q['words'])
    for g in G: look(g['grant_to'],g['sha256_of_the_saved_page'],f"${c(g)//100:,}"); look(g['grant_to'],g['sha256_of_the_saved_page'],'Published by the Future of Life Institute on '+g['page_of_the_grant_is_of'])
    for p in P: look(p['grant_to'],H['S1'],p['words_of_the_institute']); look(p['grant_to']+', March 7',H['S12'],p['words_of_the_institute'],True)
    for o in N:
        h=by.get(H['S2']); seen.setdefault(h,words(h) if h else '')
        if norm(o['organization_as_printed']) not in seen[h]: bad('not on the list: '+o['organization_as_printed'])
    look('Steve Bannon',H['S2'],'Steve Bannon'); look('Susan Rice',H['S2'],'Susan Rice'); look('Bernie Sanders',H['S2'],'Bernie Sanders',True); look('$21,211,771',H['S9'],'21211771'); look('$150,000',H['S18'],'$150,000'); look('Jaan Tallinn',H['S20'],'one of five directors'); look('New Orleans',H['S3'],'New Orleans, Jan 26-28, 2026')
print(f'{len(G)} grants, {len(N)} organizations, {len(P)} projects, {len(Q)} quotations, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
