"""Counts the tables of this page again and looks whether README and LIMITS say the same. Last line: count: PASS"""
import csv,re,sys
from pathlib import Path
H=Path(__file__).resolve().parent.parent;L=lambda n:list(csv.DictReader(open(H/'tables'/(n+'.tsv'),encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));e=[]
C,F,G,O,N,S,W=map(L,('citations','fellows','grants','left_out','numbers','steps','words'));V={x['number']:int(x['value']) for x in N};t=(H/'README.md').read_text(encoding='utf-8');l=(H/'LIMITS.md').read_text(encoding='utf-8')
usd=sum(int(g['usd']) for g in G);docs={c['document'] for c in C};who={c['fellow'] for c in C};rooms={f['newsroom'] for f in F}-{''};placed=[f for f in F if f['newsroom']];home={f['fellow']:f['newsroom'] for f in F}
want={'first_round':2021,'fellows':len(F),'fellows_with_a_newsroom':len(placed),'newsrooms':len(rooms),'documents':len(docs),'documents_during_the_fellowship':len({c['document'] for c in C if c['written_during_or_after_the_fellowship']=='during'}),'citations':len(C),'fellows_cited':len(who),'committed_usd':usd}
for k,v in want.items():
    if V.get(k)!=v:e.append(f'{k} is {v}')
if len({f['fellow'] for f in F})!=len(F):e.append('a fellow twice')
if len({g['grant_page_address'] for g in G})!=4 or any(g['grantee']!='Tarbell Center for AI Journalism' for g in G):e.append('the four grants')
for c in C:
    if home.get(c['fellow'])!=c['placed_at']:e.append('newsroom of '+c['fellow'])
    if not c['article_date']<c['document_date']+'-99':e.append('a story younger than the document')
    if c['document_address'] not in t:e.append('README lacks '+c['document'][:40])
if [c['document_date'] for c in C]!=sorted(c['document_date'] for c in C):e.append('order')
if [s['number'] for s in S]!=['2021','main funders',f'${usd:,}',f'{len(F)} fellows',f'{len(docs)} documents']:e.append('steps')
of=lambda k:len({c['document'] for c in C if c['of']==k})
if (of('Commission'),of('House'),of('Senate'))!=(2,4,1) or len(docs)!=7:e.append('two, four and one')
for w in(f'${usd:,} committed in four grants',f'{len(F)} fellows since 2023, in {len(rooms)} newsrooms',f'{len(docs)} documents with {len(C)} citations of {len(who)} fellows',f"{V['documents_searched']:,} saved pages",f'{len(O)} finds were left out','cite stories by Tarbell fellows'):
    if w not in t:e.append('README lacks '+w)
for w in(f'{len(F)-len(placed)} of the {len(F)} have no newsroom',f'hosted {len(placed)}','Six of the seven documents cite a story written during'):
    if w not in l:e.append('LIMITS lacks '+w)
q=[w['words'] for w in W]+[x['title'] for x in L('earlier_grant')]
for x in (t+'\n'+l).split('\n'):
    for k in ([x[2:]] if x.startswith('> ') else [y for i,y in enumerate(x.split('"')) if i%2]):
        k=k.strip(' .,')
        if k and not any(k in w for w in q):e.append('no source for the words '+k[:60])
print('count: PASS' if not e else 'count: FAIL '+'; '.join(e));sys.exit(bool(e))
