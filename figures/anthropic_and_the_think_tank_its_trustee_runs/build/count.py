"""python3 -IB build/count.py --check   counts this page again from its tables."""
import csv,re
from pathlib import Path
P=Path(__file__).resolve().parents[1];rd=lambda n:list(csv.DictReader(open(P/n,encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE))
T,W,A,L2,D,G=(rd('tables/'+n+'.tsv') for n in('timeline','words','what_the_articles_say','two_lists','donors_of_the_center_named_here','coefficient_giving_to_the_center'));S={r['source_id']:r for r in rd('sources.tsv')};R=(P/'README.md').read_text(encoding='utf-8');L=(P/'LIMITS.md').read_text(encoding='utf-8')
def ok(c,w):
    if not c:raise SystemExit('count: FAIL '+w)
def one(q):
    r=[w for w in W if q in w['words']];ok(len(r)==1,'one row for '+q);return r[0]
pay,don,since=one('annual cash compensation of $400,000'),one('$450,000 charitable donation'),one('served as a Trustee since April 2025');ok((pay['place'],don['place'],since['place'])==('page 254','page 255','page 254'),'pages of the filing');ok({w['source_id'] for w in(pay,don,since)}=={'S1'},'the filing')
ok(R.startswith('# Anthropic donated $450,000 to a think tank whose head is its own trustee, at $400,000 a year\n'),'title')
ok([(t['date'],t['amount']) for t in T]==[('2025-04','400000'),('2025-06-07',''),('2026-08','450000'),('2026-11-12',''),('2026-11-24',''),('2026-11-30','')],'dates and sums')
for t in T:
    m=t['amount'];ok(not m or f"${int(m):,}" in t['what'],'sum in '+t['date']);ok(t['source_id'] in S,'source of '+t['date'])
for d in('2025-04','2026-08','2026-11-12','2026-11-24'):
    t=[t for t in T if t['date']==d][0];ok(f"| {t['date_words']} |" in R,'row '+d)
    if t['amount']:ok(f"| {t['date_words']} | {t['what']} |" in R,'words of '+d)
ok([(a['source_id'],a['times_the_word_anthropic'],a['names_the_donation'],a['names_the_trustee_seat']) for a in A]==[('S2','0','no','no'),('S3','1','no','no'),('S4','0','no','no')],'what the articles say')
for a in A:ok(re.search(r'\| "'+re.escape(a['article'])+r'" \| [^|]*'+re.escape(a['where_read'].split(',')[0])+r'[^|]*\| '+a['times_the_word_anthropic']+r' times? \| no \| no \|',R),'article row '+a['source_id'])
have=[w['words'] for w in W];ok(all(w['source_id'] in S for w in W),'sources of the words');src={w['words']:w['source_id'] for w in W}
ok(len(L2)==3,'three subjects')
for r in L2:
    ok(f"| {r['subject']} | \"{r['the_center_s_authors_nov_12']}\" | \"{r['dario_amodei_nov_30']}\" |" in R,'list row '+r['subject'])
    for c,s in(('the_center_s_authors_nov_12','S2'),('dario_amodei_nov_30','S8')):ok(any(r[c] in w and src[w]==s for w in have),'list words '+r['subject'])
TT={a['article'] for a in A}
for n,t in(('README',R),('LIMITS',L)):
    for q in re.findall(r'"([^"]{12,})"',t):ok(q in TT or any(q in w for w in have),n+' has a quotation that no table has: '+q[:60])
for q in re.findall(r'"([^"]+)"[^"\n]{0,3}\(page (\d+)\)',R):ok(any(q[0] in w['words'] and w['place']=='page '+q[1] for w in W),'page of '+q[0][:40])
s=sum(int(g['amount_usd']) for g in G);ok(f"committed ${s:,} to the center in {len(G)} grants since August 2017" in R and G[0]['date'][:7]=='2017-08','the eight grants');big=max(G,key=lambda g:int(g['amount_usd']));ok(f"The largest, ${int(big['amount_usd']):,}, is of June 2025" in R and big['date'][:7]=='2025-06','the largest grant')
top=[d['donor'] for d in D if d['group']=='$500,000 and above'];ok(len(top)==4 and 'Four names stand in its top group, $500,000 and above' in R and top[0].startswith('Amazon') and 'Coefficient Giving' in top,'top donors');ok([d['group'] for d in D if d['donor'].startswith('NVIDIA')]==['$50,000 to $99,999'] and 'Nvidia stands on it too, at $50,000 to $99,999' in R,'Nvidia')
ok({d['period'] for d in D}=={'October 1, 2024 to September 30, 2025'} and 'ends on September 30, 2025, so a donation of August 2026 cannot be on it' in R,'the period of the list');ok('18 days before' in L and 'did not write the articles' in L,'limits')
print(len(W),'quotations,',len(G),'grants,',f'${s:,}');print('count: PASS')
