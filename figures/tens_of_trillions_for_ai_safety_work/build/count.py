"""Holds this page against its tables.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,json,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,M,B,S=(rows(n) for n in ('tables/quotations.tsv','tables/the_sums.tsv','tables/the_rules.tsv','sources.tsv')); R,L=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); A=R+L; K={s['source_id']:s for s in S}; V={q['id']:q for q in Q}
flat=lambda x:x.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
def table(first,want):
    if [l for l in R.split('\n') if re.match(first,l)]!=want: bad('the table that begins with '+(want or ['?'])[0][:40])
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,6)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,19)]: bad('ids of the sources or quotations')
if ' '.join(q['source_id']+(':'+q['page'] if q['page'] else '') for q in Q)!='S1:72 S1:72 S1:72 S1:72 S1:72 S1:72 S1:10 S2 S2 S2 S2 S2 S1:17 S1:18 S1:19 S1:2 S3 S2': bad('a quotation with another source or page')
for q in Q:
    need('"'+q['words']+'"',L if q['id'] in ('Q10','Q14','Q16','Q18') else R)
# the sums: every one against its quotation or against the Treasury
sums=[('safety work by the mid-2030s, in the plan','"tens of trillions"',20*10**12,'Q2','tens of trillions'),("taken in by the U.S. government in 2034, in the plan's story",'$180 trillion',180*10**12,'Q13','$180T'),('spent by the U.S. government in fiscal 2026, in fact','$7.4 trillion',None,'',''),("protection against pandemics and new weapons, a year, in the plan's story",'about $1 trillion',10**12,'Q15','on the order of $1T/year'),('5 million safety researchers for a year, by the notes','$0.75 trillion',5*10**6*150000,'Q11','5 million safety researchers with an average salary of $150k per year would only cost $0.75 trillion')]
if [(m['what'],m['as_printed'],m['quotation_id']) for m in M]!=[(a,b,d) for a,b,c,d,e in sums]: bad('the sums')
else:
    for m,(a,b,c,d,e) in zip(M,sums):
        if c is not None and (m['dollars']!=str(c) or e not in V[d]['words']): bad('a sum and its quotation: '+a)
    g=float(M[2]['dollars'])
    if f'${g/1e12:.1f} trillion'!=M[2]['as_printed'] or not 2<20*10**12/g<3: bad('the federal spending')
    table(r'\| (safety work|taken in|spent by|protection|5 million)',[f"| {m['what']} | {m['as_printed']} |" for m in M])
rules=[('Who decides?','Q4'),('And public money?','Q3'),('What gets paid very well?','Q9'),('Do the AI companies have to show their research?','Q7'),('Do the funders have to explain themselves?','Q6')]
if [(b['question'],b['quotation_id']) for b in B]!=rules or any(b['page']!=(V[b['quotation_id']]['page'] or 'the notes') or b['source_id']!=V[b['quotation_id']]['source_id'] for b in B): bad('the rules')
else: table(r'\| [^|]+\? \|',[f"| {b['question']} | {b['page']} | \"{V[b['quotation_id']]['words']}\" |" for b in B])
for w in ('# The plan of the people behind AI 2027 wants "tens of trillions of dollars" for AI safety work, and "very strong compensation" for work that shows more danger. More openness by the funders it doesn\'t want to push',"**In the plan's story there is much more money by then, and the authors see the danger of bad incentives themselves.**",'Nothing here says that anybody has asked for this money.','It came out in July 2026.','Its Appendix Z, on page 72','read by Claude, which is made by Anthropic, an AI company','"Tens of trillions" is at least 20 trillion. That is more than twice what the federal government spent in all of fiscal 2026','the money comes out of a much bigger economy',"The number of researchers in the plan's own chart: 1,200 in 2027 (page 2).",'The notes call themselves rough',"The big donor isn't named there."): need(w)
for w in ('**A plan and a story, not a bill.**','**The sum belongs to that story.**',"Page 72 doesn't say if the tens of trillions are meant for one year or for all of them together",'**Much of the money would buy computers.**','**Good pay is not only for bad news.**','say "could" and "might help". They are ideas and not rules.',"some narrower kinds could be good. It doesn't forbid anything.",'and not about their money','are an example of what could be paid for','have no name on them',"this page doesn't adjust for that"): need(w,L)
for x in S:
    if '('+x['address']+')' not in A: bad('source without a link: '+x['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',x['sha256_of_the_saved_file']): bad('hash of '+x['source_id'])
for u in re.findall(r'\]\(([^)]+)\)',A):
    if u.startswith('http'):
        if u not in {x['address'] for x in S}: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
body='\n'.join(l for l in A.split('\n') if not l.startswith('![')); pool=[q['words'] for q in Q]+['Tens of trillions','could','might help','About']
for x in re.findall(r'"([^"\n]+)"',body):
    if not any(x.strip('., ') in w for w in pool): bad('words that are in no table: '+x[:80])
if '--papers' in sys.argv:
    P=Path(sys.argv[sys.argv.index('--papers')+1]); by={hashlib.sha256(p.read_bytes()).hexdigest():p for p in P.rglob('*') if p.is_file()}; norm=lambda t:re.sub(r'[\s\u200b\u2060\u00ad]+','',re.sub(r'\u2010\s*','',flat(t))); n=0; C={}
    def text(i,page=''):
        if (i,page) in C: return C[i,page]
        p=by.get(K[i]['sha256_of_the_saved_file'])
        if not p: bad('no copy of '+i); return ''
        if p.suffix=='.pdf': t=subprocess.run(['pdftotext','-f',page,'-l',page,str(p),'-'],capture_output=True,text=True).stdout
        elif p.suffix=='.html': t=html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style|sup)\b.*?</\1>','',p.read_bytes().decode('utf-8','replace'))))
        else: t=re.sub(r'(?<=[a-z.])\[\d\]','',p.read_text(encoding='utf-8-sig'))
        C[i,page]=t; return t
    for q in Q:
        if norm(q['words']) in norm(text(q['source_id'],q['page'])): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id']+' '+q['page'])
    print(n,'of',len(Q),'quotations found in the papers, those of the PDF on their own page')
    z=by.get(K['S5']['sha256_of_the_saved_file'])
    if not z or any(norm(V[i]['words']) not in norm(subprocess.run(['pdftotext',str(z),'-'],capture_output=True,text=True).stdout) for i in ('Q8','Q9','Q10','Q11')): bad('the notes as a PDF have other words')
    g=[x for x in json.loads(text('S4') or '{"data":[]}')['data'] if x['classification_desc']=='Year-to-Date' and x['record_date']=='2026-09-30' and x['src_line_nbr']=='28']
    if len(g)!=1 or g[0]['current_month_gross_outly_amt']!=M[2]['dollars']: bad('the sum of the Treasury')
    if 'AlignmentResearchers1.2K' not in re.sub(r'[^\x21-\x7e]','',text('S1','2')): bad('the chart on page 2')
    if '2034' not in text('S1','18') or '$180Ttotalrevenue' not in re.sub(r'\s+','',text('S1','18')).replace('totalrevenuetotalrevenue','totalrevenue'): bad('the chart on page 18')
    if norm('much of the available compute should be spent on safety work') not in norm(text('S2')): bad('the computers in the notes')
print(f'{len(M)} sums, {len(B)} rules, {len(Q)} quotations, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
