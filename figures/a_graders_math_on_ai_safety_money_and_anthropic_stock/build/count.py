"""Holds this page against its tables.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,subprocess,sys
from fractions import Fraction as Fr
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,M,C,G,S=(rows(n) for n in ('tables/quotations.tsv','tables/the_math.tsv','tables/the_scores.tsv','tables/the_grants.tsv','sources.tsv')); R,L=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); A=R+L; K={s['source_id']:s for s in S}
flat=lambda x:x.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"'); us=lambda x:f'${int(x):,}'
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
def table(first,want):
    if [l for l in R.split('\n') if re.match(first,l)]!=want: bad('the table that begins with '+want[0][:40])
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,11)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,19)]: bad('ids of the sources or quotations')
if ' '.join(q['source_id'] for q in Q)!='S1 S1 S1 S1 S2 S3 S4 S7 S8 S8 S8 S8 S9 S5 S10 S2 S2 S1': bad('a quotation with another source')
for q in Q: need('"'+q['words']+'"',L if q['id'] in ('Q14','Q15','Q18') else R)
# the math
m={r['what']:r for r in M}; two=['outside of Anthropic',"out of Anthropic's stock"]; own=['founders','staff','other investors']
if list(m)!=two+own or [m[x]['result'] for x in two]!=['40000000000','100000000000'] or {r['source_id'] for r in M}!={'S1'}: bad('the two sums')
else:
    tot=sum(int(m[x]['result']) for x in two); table(r"\| (outside of|out of) Anthropic",[f"| {x} | {us(m[x]['result'])} | {100*int(m[x]['result'])/tot:.0f} percent |" for x in two])
    p={x:Fr(int(m[x]['of_the_company_percent'])*int(m[x]['first_part_percent'])*int(m[x]['second_part_percent']),10000) for x in own}; f=lambda x:f'{float(x):.3f}'.rstrip('0').rstrip('.')
    if any(Fr(m[x]['result'])!=p[x] for x in own) or sum(int(m[x]['of_the_company_percent']) for x in own)!=100 or sum(p.values())!=Fr('7.475'): bad('the 7 percent')
    table(r'\| (founders|staff|other investors|\*\*together)',[f"| {x} | {m[x]['of_the_company_percent']} percent | {m[x]['first_part_percent']} percent{'' if m[x]['second_part_percent']=='100' else ', and '+m[x]['second_part_percent']+' percent of that'} | {f(p[x])} percent |" for x in own]+[f'| **together** | | | **{f(sum(p.values()))} percent**, in the post 7.5 and then "fudge down to 7%" |'])
    need(f"By the footnote about {float(100*(p['founders']+p['staff'])/sum(p.values())):.0f} percent of the $100 billion would come from founders and staff",L)
    e=Q[3]['words']
    for x,w in (('founders','10%*17%'),('staff','25%*14%'),('other investors','65%*5%*70%')):
        r=m[x]; v='*'.join(r[k]+'%' for k in ('of_the_company_percent','first_part_percent','second_part_percent') if r[k]!='100')
        if v!=w or w not in e: bad('the footnote and the table: '+x)
    if Fr(7,100)*Fr('1.5')*1000<100: bad('7 percent of $1.5 trillion')
# the scores and the grants
if [c['company'] for c in C]!=['Anthropic','DeepMind','OpenAI','Meta','xAI','Microsoft','DeepSeek'] or [int(c['overall_score_percent']) for c in C]!=[28,20,18,5,4,3,1] or {(c['as_of'],c['source_id']) for c in C}!={('September 2025','S3')}: bad('the scores')
table(r'\| (Anthropic|DeepMind|OpenAI|Meta|xAI|Microsoft|DeepSeek) \|',[f"| {c['company']} | {c['overall_score_percent']} percent |" for c in C]); need(f"nobody got more than {max(int(c['overall_score_percent']) for c in C)} percent")
if [(g['list'],g['giver_in_the_row'],g['group'],g['dollars_recommended'],g['of_it_given_ahead'],g['of_it_matching_pledge'],g['source_id']) for g in G]!=[('2025','Jaan Tallinn','AI Lab Watch','371000','170000','0','S5'),('2025','Jaan Tallinn','Model Evaluation & Threat Research (METR)','548000','120000','428000','S5'),('2026','Jaan Tallinn','Model Evaluation & Threat Research (METR)','2201000','165000','1426000','S6')]: bad('the grants')
if any(int(g['of_it_given_ahead'])+int(g['of_it_matching_pledge'])>int(g['dollars_recommended']) for g in G) or [g['receiving_charity'] for g in G]!=['Lightcone Infrastructure, Inc.']+['Model Evaluation and Threat Research, Inc.']*2: bad('parts of the grants')
table(r'\| \[20\d\d\]',[f"| [{g['list']}]({K[g['source_id']]['address']}) | {g['giver_in_the_row']} | {g['group']} | {us(g['dollars_recommended'])} | {us(g['of_it_given_ahead'])} | {us(g['of_it_matching_pledge'])} |" for g in G])
for w in ("# Somebody who used to grade AI companies on safety did the math on the movement's money. Its donors have $40 billion elsewhere, and $100 billion comes out of Anthropic's stock, by a guess that says it's a guess",'**No page that we found says that a score was changed for money, or that Anthropic paid for one.**','New donors would come on top, the post has no number for them.','Until September 2025 Stein-Perlman ran','which is made by Anthropic, the company in this story','In neither post does a word like "conflict", "independent" or "bias" come up.',"The part on gifts doesn't mention people who have invested in an AI company.","Tallinn led Anthropic's first funding round:",'In July 2026 Zach Stein-Perlman wrote'): need(w)
for w in ('**No finding.** Nothing here says',"**It's one person's guess.**","The $40 billion are what today's donors have outside of Anthropic.",'were at $1.5 trillion for the whole company, in July 2026','less dependent on Anthropic,** not more','METR takes nothing from the companies or their staff, and it has turned down founders.','largely judgment calls','**Recommended is not paid.**','the list for 2026 has the same sentence with two givers','A matching pledge is only paid when others give, too.',"In METR's row stands Tallinn alone.",'Nothing here says that these gifts came out of shares of Anthropic','version 1.1, as it stood on December 23, 2026','Guidelight and Midas, are not part of this page'): need(w,L)
for x in S:
    if '('+x['address']+')' not in A: bad('source without a link: '+x['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',x['sha256_of_the_saved_file']): bad('hash of '+x['source_id'])
for u in re.findall(r'\]\(([^)]+)\)',A):
    if u.startswith('http'):
        if u not in {x['address'] for x in S}: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
body='\n'.join(l for l in A.split('\n') if not l.startswith('![')); pool=[q['words'] for q in Q]+['conflict','independent','bias','About','First round',"Doesn't mention"]
for x in re.findall(r'"([^"\n]+)"',body):
    if not any(x.strip('., ') in w for w in pool): bad('words that are in no table: '+x[:80])
for x in re.findall(r'(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, 20\d\d',body):
    if x not in {'May 28, 2021','December 23, 2026'}: bad('date '+x)
if '--papers' in sys.argv:
    P=Path(sys.argv[sys.argv.index('--papers')+1]); by={hashlib.sha256(p.read_bytes()).hexdigest():p for p in P.rglob('*') if p.is_file()}; norm=lambda t:re.sub(r'[\s\u200b\u2060\u00ad]+','',flat(t)); n=0
    def text(i):
        p=by.get(K[i]['sha256_of_the_saved_file'])
        if not p: bad('no copy of '+i); return ''
        if p.suffix=='.pdf': return re.sub(r'(?<=[a-z.])(1[678])(,1[678])?(?=\s)','',subprocess.run(['pdftotext',str(p),'-'],capture_output=True,text=True).stdout)
        t=re.sub(r'(?s)<(script|style)\b.*?</\1>','',p.read_bytes().decode('utf-8','replace')); return html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<sup\b.*?</sup>','',t)))
    T={i:text(i) for i in K}
    for q in Q:
        if norm(q['words']) in norm(T[q['source_id']]): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    print(n,'of',len(Q),'quotations found in the papers')
    for i in ('S1','S2'):
        own_=T[i].split('sorted by')[0]
        if len(own_)<3000 or 'Anthropic' not in own_: bad('the post itself was not found in '+i)
        for w in ('conflict','independen','bias','evaluator','oversight'):
            if re.search(w,own_,re.I): bad(f'"{w}" comes up in {i}')
    j=T['S8']; a=j.find('We decline donations'); b=j.find("eligible to serve on METR's board".replace("'",'\u2019')); b=b if b>0 else j.find("eligible to serve on METR's board")
    if a<0 or b<a or re.search('invest',j[a:j.find('operations lead',a)]): bad('the part on gifts speaks of investors')
    for g in G:
        p=by[K[g['source_id']]['sha256_of_the_saved_file']]; c=[re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',x))).strip() for x in re.findall(r'(?s)<div class="in-grid"><div>(.*?)</div></div>',p.read_text(encoding='utf-8'))]
        k=[i for i in range(1,len(c)-2) if c[i]==g['group'] and c[i+1].startswith('Main: ')]
        if len(k)!=1 or c[k[0]-1]!=g['giver_in_the_row'] or not c[k[0]+2].startswith(us(g['dollars_recommended'])+' '): bad('the row of the fund: '+g['group']+' '+g['list'])
print(f'{len(M)} lines of math, {len(C)} scores, {len(G)} grants, {len(Q)} quotations, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
