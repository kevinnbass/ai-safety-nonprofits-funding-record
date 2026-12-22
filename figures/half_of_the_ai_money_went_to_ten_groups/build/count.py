"""Counts the ten largest recipients from the list of grants. Writes tables/ten_groups.tsv, all_names.tsv and other_ways.tsv, or compares them with --check, and looks whether the README gives the same numbers."""
import csv,sys
from collections import defaultdict
from pathlib import Path
H=Path(__file__).resolve().parent.parent;T=H/'tables';L=lambda n:list(csv.DictReader(open(T/(n+'.tsv'),encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));e=[]
G=L('ai_grants');W={r['grantee']:r for r in L('their_own_words')}
if len({r['record_id'] for r in G})!=len(G):e.append('a grant stands twice')
def top(q,name=lambda n:n,k=10):
    s=defaultdict(int)
    for r in q:s[name(r['grantee'])]+=int(r['amount_usd'])
    o=sorted(s.items(),key=lambda x:(-x[1],x[0]));return o[:k],sum(v for n,v in o[:k]),sum(s.values()),len(s),o
A,a,t,n,O=top(G);c=0;ten=[]
for i,(g,v) in enumerate(A,1):
    q=[r for r in G if r['grantee']==g];c+=v;ten.append((i,g,len(q),v,f'{100*v/t:.1f}',f'{100*c/t:.1f}',min(r['award_date_utc'] for r in q),max(r['award_date_utc'] for r in q),W[g]['on_governments'] if g in W else ''))
JOIN={'Epoch AI':'Epoch','UC Berkeley':'University of California, Berkeley','FAR.AI':'FAR AI','RAND':'RAND Corporation','Center for Human-Compatible AI':'University of California, Berkeley','Effective Ventures Foundation USA':'Effective Ventures Foundation','Centre for Effective Altruism':'Effective Ventures Foundation'}
ways=[]
def way(w,q,**k):
    _,x,y,m,_=top(q,**k);ways.append((w,x,y,f'{100*x/y:.1f}',m))
way('the ten largest, names as printed',G);way('spellings of one organization joined',G,name=lambda g:JOIN.get(g,g));way('without OpenAI, whose one grant is from 2017',[r for r in G if r['grantee']!='OpenAI'])
way('grants since January 2023',[r for r in G if r['award_year']>='2023']);way('grants since January 2025',[r for r in G if r['award_year']>='2025']);way('grants up to December 2025',[r for r in G if r['award_year']<='2025']);way('the nine largest',G,k=9);way('the five largest',G,k=5)
out={'ten_groups':[('place','grantee','grants','usd','share_pct','running_share_pct','first_award','last_award','on_governments_in_their_own_words')]+ten,'all_names':[('place','grantee','usd')]+[(i,g,v) for i,(g,v) in enumerate(O,1)],'other_ways':[('counted','ten_usd','all_usd','share_pct','names')]+ways}
r=(H/'README.md').read_text(encoding='utf-8') if (H/'README.md').exists() else ''
if r:
    for w in [f'${a/1e6:,.1f} million',f'${t/1e6:,.1f} million',f'{100*a/t:.1f}%',f'{n} names',f'{len(G)} grants']+[f'| {g} | {k} | ${v/1e6:,.1f} million |' for _,g,k,v,*_ in ten]+[f'{x[3]}%' for x in ways[:6]]:
        if w not in r:e.append('README lacks '+w)
if len(W)!=7 or not set(W)<={x[1] for x in ten}:e.append('own words of a group that is not among the ten')
for k,x in out.items():
    s='\n'.join('\t'.join(map(str,q)) for q in x)+'\n';f=T/(k+'.tsv')
    if '--check' in sys.argv:
        if f.read_text(encoding='utf-8')!=s:e.append(k+'.tsv differs')
    else:
        f.write_text(s,encoding='utf-8')
        if k!='all_names':print(s)
print('count: PASS' if not e else 'count: FAIL '+'; '.join(e));sys.exit(bool(e))
