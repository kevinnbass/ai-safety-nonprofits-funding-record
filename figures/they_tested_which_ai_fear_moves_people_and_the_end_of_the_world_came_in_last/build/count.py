"""Holds the tables against each other and against this page.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(f):
    L=[l.split('\t') for l in (O/f).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(f+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
A,B,M,G,Y,U,Q,S=(rows(f) for f in ('tables/the_fears.tsv','tables/all_scores.tsv','tables/the_messages.tsv','tables/by_group.tsv','tables/the_tax_return.tsv','tables/the_two_lists.tsv','tables/quotations.tsv','sources.tsv')); R,L=((O/f).read_text(encoding='utf-8') for f in ('README.md','LIMITS.md')); K={s['source_id']:s for s in S}
flat=lambda x:x.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
T=['Jobs','Children','Weapons of mass destruction','Inequality','Mental health','Existential risk']
if [r['theme'] for r in A]!=T or [r['theme'] for r in B]!=T: bad('the six themes')
if [r['score'] for r in A]!=['0.1257','0.0461','0.0075','-0.0481','-0.0484','-0.0812']: bad('the averages')
if [float(r['score']) for r in A]!=sorted((float(r['score']) for r in A),reverse=True): bad('the order of the themes')
P=[]
for a,b in zip(A,B):
    v=[float(b[k]) for k in ('risk','social_proof','story_or_emotive')]; P+=[(x,b['theme'],k) for x,k in zip(v,('risk','social proof','story or emotive'))]
    if abs(sum(v)/3-float(a['score']))>0.0051: bad(f"the three scores of {a['theme']} don't fit its average")
    need(f"| {a['theme']} | {a['score']} | {b['risk']} | {b['social_proof']} | {b['story_or_emotive']} |")
P.sort(reverse=True)
if len(P)!=18 or len(M)!=3: bad('18 scores, three messages')
for m in M:
    i=int(m['place'])-1; s=float(m['score'])
    if not 0<=i<18 or P[i]!=(s,m['theme'],m['kind']) or sum(p[0]==s for p in P)!=1: bad('the place of: '+m['words'][:40])
    need(f"| {m['place']} of 18 | {m['theme']} | \"{m['words']}\" | {m['score']} |")
if [m['place'] for m in M]!=['1','17','18']: bad('the places')
if [m['words'][:22] for m in M]!=['AI could disrupt or el','Superintelligent AI co','AI was a good therapis']: bad('the three messages')
H=['jobs','children','weapons','inequality','mental_health','existential_risk']
for g in G:
    if sorted(g[k] for k in H)!=list('123456'): bad('the order of '+g['who'])
    need('| '+' | '.join([g['who']]+[g[k] for k in H])+' |')
if len(G)!=21 or [G[0][k] for k in H]!=list('123456'): bad('21 rows, everybody first')
c=lambda k,v:sum(g[k]==v for g in G[1:])
if (c('jobs','1'),c('existential_risk','6'),c('existential_risk','5'),c('existential_risk','4'))!=(18,10,9,1) or next(g for g in G if g['who']=='18 to 24')['existential_risk']!='4': bad('the count of the groups')
need('Jobs are first in 18 of the 20 groups. The end of the world is last in 10 of them, fifth in 9, and fourth among people of 18 to 24.')
if [int(y['usd']) for y in Y]!=[5248744,2781299,986944,150000,87500]: bad('the tax return')
for y in Y: need(f"| {y['what']} | ${int(y['usd']):,} |")
cell=lambda v:'not on it' if v=='-' else f'"{v}"'
if [(u['paper_november_2025']!='-',u['release_december_2026']!='-') for u in U]!=[(True,True)]*3+[(True,False)]+[(False,True)]*2: bad('the two lists')
need("| The rule | On the paper's list, November 2025 | In the release, December 2026 |")
for u in U: need(f"| {u['rule']} | {cell(u['paper_november_2025'])} | {cell(u['release_december_2026']).replace('on it','in it')} |")
if [q['source_id'] for q in Q]!='S1 S1 S1 S1 S1 S1 S1 S1 S1 S6 S6 S7 S8 S10 S12 S13 S1 S1 S1 S1 S1 S15 S15 S16 S1 S15 S15 S18'.split() or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,29)]: bad('ids of the quotations')
for q in Q:
    if '"'+q['words'] not in R+L and q['id']!='Q14': bad(q['id']+' is not on the page')
if Q and Q[13]['words'].lower().rstrip('.')!=Q[1]['words'].lower(): bad("Alexander's words in the post and in the paper")
for w in ('# They tested 18 warnings about AI on 1,063 Americans to see which one makes people act. Jobs came first, the end of the world last\n','On October 20 and 21, 2025 they asked 1,063 people','with four of the 18 messages at a time','**The paper is public and has its authors\' names on it.** Every campaign tests its messages.','made by Anthropic','They shut out thoughts of death','is about Russians who took a joke on television for true','its first year, is filed under the name Seismic Catalyst Foundation','leaves out all the others','with $87,500. The public copy',"The return doesn't say what the research was for.",'who also sits on its board','Both can be true.',"there's nothing in it about the end of the world.**","It doesn't name the paper, either.",'On December 10, 2026 the Child First',"Alan Shimel wrote about the foundation's money first","The test isn't in that piece.",'Step one of the paper\'s plan has the same two words, "emotionally resonant".',"The list in the release is the center's, "): need(w)
for w in ('**No paper says that this test is behind the ads.**','**The ads are for rules for children.**','make sense for children alone',"**The parents' group has an aim of its own.**","**What the ads cost isn't known here.**",'Nothing here says that they were for these ads.',"**They don't make the other harms up.**",'prints three of the 18','The others stand in the paper.','Its plainest message is 17th.',"The scores aren't percent.",'by eye','**A preprint.**','Nothing says that they were for this paper.','nothing says that Anthropic has a part in the foundation','**Nobody was asked.**'): need(w,L)
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,19)]: bad('ids of the sources')
for x in S:
    if '('+x['address']+')' not in R+L: bad('source without a link: '+x['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',x['sha256_of_the_saved_file']): bad('hash of '+x['source_id'])
for u in re.findall(r'\]\(([^)]+)\)',R+L):
    if u.startswith('http'):
        if u not in {x['address'] for x in S}: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
if '--papers' in sys.argv:
    D=Path(sys.argv[sys.argv.index('--papers')+1]); by={hashlib.sha256(p.read_bytes()).hexdigest():p for p in D.rglob('*') if p.is_file()}; norm=lambda t:re.sub(r'\s+','',flat(t)); m=0
    def raw(i):
        p=by.get(K[i]['sha256_of_the_saved_file'])
        if not p: bad('no copy of '+i); return ''
        return p.read_bytes().decode('utf-8','replace')
    page=lambda i:norm(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style)\b.*?</\1>','',raw(i)))))
    for q in Q:
        if norm(q['words']) in page(q['source_id']): m+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    t=page('S1')
    for w in ('There were 1063 respondents','October 20th and 21st, 2025','Each respondent answered 15 questions','Seismic Foundation','Blue State','Centre for Future Generations','in the words of Scott Alexander'):
        if norm(w) not in t: bad('the paper does not have: '+w)
    e=page('S15'); e=e[e.find('SALTLAKECITY,Dec.10,2026'):e.find('CisionView')]
    for u in U:
        for v,z,n in ((u['paper_november_2025'],t,'the paper'),(u['release_december_2026'],e,'the release')):
            if v!='-' and norm(v) not in z: bad(n+' does not have: '+v)
    if len(e)<5000 or 'children' not in e or re.search('(?i)existential|extinct|superintel|catastroph|endoftheworld|transparen|whistle|CatastrophictoConcrete',e): bad('the release has something about the end of the world, or it is cut')
    if norm('Alan Shimel') not in page('S17') or norm('5.25 million') not in page('S17') or re.search('(?i)messagetest|1,?063|MaxDiff',page('S17')): bad('Techstrong')
    x=raw('S7')
    for w in ('<CYContributionsGrantsAmt>5248744<','<CYTotalExpensesAmt>2781299<','<FormationYr>2025<','BLUE STATE UK LIMITED','<PersonNm>MICHAEL MCCORMICK<','<ContributorNum>RESTRICTED<','<InvolvedAmt>87500<','<EIN>333325360<'):
        if w not in x: bad('the tax return does not have '+w)
    if norm('EIN 33-3325360') not in page('S6'): bad('the tax number on the website')
    if norm('Scott Alexander') not in page('S11'): bad('AI 2027')
    if norm('backexceptionalfoundersbuildinginAIsafety') not in page('S9'): bad('Halcyon')
    if norm('71 Central Street') not in page('S14'): bad('the office in London')
    for i in ('S2','S3','S4','S5'): raw(i)
    print(m,'of',len(Q),'quotations found in the papers')
print(f'{len(A)} themes, {len(P)} scores, {len(G)-1} groups, {len(Q)} quotations, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
