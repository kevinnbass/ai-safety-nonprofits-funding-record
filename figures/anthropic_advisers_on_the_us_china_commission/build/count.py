"""python3 -IB build/count.py --check   counts this page again from its tables."""
import csv,re
from pathlib import Path
P=Path(__file__).resolve().parents[1];rd=lambda n:list(csv.DictReader(open(P/n,encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));T,W,S=rd('tables/the_twelve.tsv'),rd('tables/words.tsv'),{r['source_id']:r for r in rd('sources.tsv')};R=(P/'README.md').read_text(encoding='utf-8');L=(P/'LIMITS.md').read_text(encoding='utf-8')
def ok(c,w):
    if not c:raise SystemExit('count: FAIL '+w)
A=[t for t in T if t['bio_names_anthropic']=='yes'];C=[t for t in T if t['bio_names_coefficient_giving']=='yes'];V=[t for t in T if t['voted_for_the_report_of_2026']=='yes'];ok((len(T),len({t['member'] for t in T}),len(A),len(C),len(V))==(12,12,2,1,10),'twelve, two, one, ten');ok([t['member'] for t in A]==['Mike Kuiken','Joshua Hodges'] and C[0]['member']=='Lorand Laskai','the names');ok(all(t in V for t in A) and C[0] not in V,'who voted')
ok(R.startswith('# Two of the twelve members of the U.S.-China Commission also advise Anthropic, and a third works at Coefficient Giving\n') and 'The other nine bios name neither.' in R and 'had ten members then' in R,'the title')
for t in A+C:ok(f"[{t['member']}]({t['address']})" in R and f"| {t['appointed_by']} | \"{t['words']}\" |" in R,'row of '+t['member'])
for t in T:ok(bool(t['words'])==(t in A+C),'words of '+t['member'])
ok(all('Chuck Schumer' in t['appointed_by'] for t in (A[0],C[0])) and 'Mike Johnson' in A[1]['appointed_by'],'who appointed')
have={w['words'] for w in W};ok(all(w['source_id'] in S for w in W),'sources')
for q in re.findall(r'"([^"]{25,})"',R):ok(any(q in w or w in q for w in have) or q=='advised Ranking Member Elizabeth Warren (D-MA)','a quotation that no table has: '+q[:60])
pl={w['words']:w['place'] for w in W};ok([re.search(r'\d+',pl[t['words']])[0] for t in A]==['670','672'] and 'on pages 670 and 672' in R,'the pages');ok('did not vote on this report' in L and 'all ten members' in L,'limits')
print(len(T),'members,',len(A),'on the council,',len(C),'at the charity,',len(V),'votes');print('count: PASS')
