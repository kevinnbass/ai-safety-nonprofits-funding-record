"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,K,C=(rows('tables/'+n+'.tsv') for n in ('quotations','the_talks','what_we_searched')); S=rows('sources.tsv'); A={s['source_id']:s for s in S}; R,LI=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); Y=R+LI
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
M='x January February March April May June July August September October November December'.split(); day=lambda d:f'{M[int(d[5:7])]} {int(d[8:])}, {d[:4]}'
try:
    if len(K)!=12 or [k['day'] for k in K]!=sorted(k['day'] for k in K) or K[0]['day']<'2025-11-25' or sum(k['super_pac_comes_up']=='yes' for k in K)!=6 or {k['super_pac_comes_up'] for k in K}!={'yes','no'} or sorted(k['guest'] for k in K)!=['Brad Carson']*11+['Chris Stewart'] or len({k['address'] for k in K})!=12 or any(int(k['words_in_the_text'])<1000 for k in K): bad('the twelve talks')
    need('| Day | Show | With | The super PACs come up |\n|---|---|---|---|\n'+''.join(f"| {day(k['day'])} | [{k['show']}]({k['address']}) | {k['guest']} | {k['super_pac_comes_up']} |\n" for k in K))
    if len(C)!=7: bad('what we searched')
    need('| What we searched | How much | What we found |\n|---|---|---|\n'+''.join(f"| {c['what'][0].upper()+c['what'][1:]} | {c['how_many']} | {c['answer']} |\n" for c in C))
except (KeyError,ValueError,IndexError) as x: bad('a cell: '+repr(x)[:80])
if [(q['id'],q['source_id']) for q in Q]!=[(f'Q{i+1}',x) for i,x in enumerate('S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S2 S3 S4 S9 S10 S11 S11 S12'.split())] or [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,13)]: bad('ids of the quotations or sources')
for q in Q: need('> '+q['words']+'\n')
SAY='Anthropic announced $20 million for Public First Action on '
for w in ('# In 2010 a reporter asked why there was a nonprofit next to a super PAC. The answer: "some donors didn\'t want to be disclosed, and therefore, a (c)(4) was created". In 2026 Public First Action has the same two parts, and nothing here shows that anybody asks\n','This is the exchange on that question, out of [the transcript](',', pages 21 and 22.','Ken Vogel, then a reporter of Politico, asked about it.','So Forti gave the donors\' names as the reason twice. Asked if that was all, he said no and named the group\'s other work.','"The 527" is American Crossroads, the super PAC. The (c)(4) is Crossroads GPS.','**It does not show that Public First Action has the same reason.**','Claude, which is made by Anthropic, read the papers and wrote this page.',SAY+'[Feb. 12, 2026](','), and another $20 million on [July 21](','Its spokesperson [told The Intercept](https://theintercept.com/2026/05/18/super-pac-election-spending-midterms-aipac-ai-crypto/) that the three super PACs are independent of it.','No filing says whose money the group passed on to its super PACs.','85 cents of every dollar that came into the three super PACs from outside came from Public First Action.','That\'s what the group does. It isn\'t why.','So that\'s why there are super PACs. Why a nonprofit stands on top of them isn\'t in it.','The nonprofit isn\'t in this answer, and Sirota doesn\'t ask about it. (Machines wrote both texts, nobody has checked them by ear.)','Since it was announced on November 25, 2025 we have twelve talks with one of them. A machine wrote the texts, and we searched them by words. In six of them the super PACs come up. We read those six places whole.','One of the twelve is only a part of the talk, the free one.','**It\'s legal.**','**There can be other reasons.**','**The group isn\'t silent about it.** Reporters did ask about the donors, and it says openly that it doesn\'t name them.','**It was another group and another time.** American Crossroads and Crossroads GPS were for Republicans. Public First Action has one super PAC for Democrats and one for Republicans.','**It wasn\'t only that at Crossroads, either.** The reporter\'s last question was whether it was "just" that, and Forti\'s answer begins with "Well, no."'): need(w)
for w in ('**That Public First Action has the same reason as Crossroads in 2010.**','**That nobody ever asked.** Reporters asked about the donors. Somebody may have asked why there\'s a nonprofit, in private or in an interview that isn\'t on this page.','Six interviews with Brad Carson aren\'t among the twelve talks: five films of Forbes Newsroom on YouTube (February 21, two of February 22, February 23 and September 24, 2026) and C-SPAN\'s Washington Journal of September 21, 2026, where callers ask, too. There were public panels and lectures, too, that aren\'t on this page.','**That the group won\'t say why.**','**That a rule was broken.**','**Every word of the twelve talks.**','**Whose money Public First Action passed on.** '+SAY+"Feb. 12, 2026, and another $20 million on July 21, and says that its money can't be used to influence elections."): need(w,LI)
for s in S:
    if '('+s['address']+')' not in Y: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for u in re.findall(r'\]\(([^)\s]+)\)',Y):
    if u.startswith('http'):
        if u not in {s['address'] for s in S}|{k['address'] for k in K}: bad('address '+u)
    elif u.startswith('../'):
        if u not in ('../who_gave_to_the_two_ai_super_pac_networks_95_cents_and_15_cents/','../how_much_of_public_first_actions_money_went_to_politics/'): bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
norm=lambda t:re.sub(r'[\s-]+','',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"').replace('\u2010','-').replace('\u00a0',' ')).lower()
cell=lambda c:c[1:-1].replace('""','"') if len(c)>1 and c[0]=='"' and c[-1]=='"' else c
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; Z={}
    for i,s in A.items():
        p=have.get(s['sha256_of_the_saved_file'])
        if not p: bad('no copy of '+i); continue
        Z[i]=subprocess.run(['pdftotext',str(p),'-'],capture_output=True,text=True).stdout if p.suffix=='.pdf' else ' '.join(re.sub(r'^[A-Z]: ','',cell(l.split('\t')[-1])) for l in p.read_text(encoding='utf-8').split('\n')) if p.suffix=='.tsv' else html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',p.read_text(encoding='utf-8',errors='replace'))))
    pages=Z.get('S1','').split('\f'); n=0
    for q in Q:
        t=Z.get(q['source_id'],''); m=re.search(r'page (\d+)$',q['who'])
        if m: t=pages[int(m[1])-1] if len(pages)>=int(m[1]) else ''
        if norm(q['words']) in norm(t): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    print(n,'of',len(Q),'quotations found in the papers')
    for i,w in (('S1','MONDAY, DECEMBER 13, 2010'),('S1','Ken Vogel, POLITICO again'),('S1','POLITICAL DIRECTOR,'),('S1','Transcript by Federal News Service'),('S1','Our sister group, Crossroads GPS, is a 501(c)(4)'),('S1','help elect GOP candidates'),('S3','April 02, 2026, 9:05 AM'),('S5','Published Feb 12, 2026'),('S6','bringing our total support to $40 million'),('S7','federal contractors'),('S8','Crossroads GPS is one such entity')):
        if norm(w) not in norm(Z.get(i,'')): bad(i+' does not have '+w)
print(len(K),'talks,',len(C),'searches,',len(Q),'quotations,',len(S),'sources')
for f in F[:40]: print('FAULT',f)
print('count: '+('FAIL' if F else 'PASS')); sys.exit(bool(F))
