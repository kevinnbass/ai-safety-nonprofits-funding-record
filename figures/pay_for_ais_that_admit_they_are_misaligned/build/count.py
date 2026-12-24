"""Holds this page against its tables.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,T1,G,B,S=(rows(n) for n in ('tables/quotations.tsv','tables/the_steps.tsv','tables/the_money.tsv','tables/the_objections.tsv','sources.tsv')); R,L=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); A=R+L; K={s['source_id']:s for s in S}; V={q['id']:q for q in Q}
flat=lambda x:x.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"'); us=lambda x:f'${int(x):,}'
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
def table(first,want):
    if [l for l in R.split('\n') if re.match(first,l)]!=want: bad('the table that begins with '+(want or ['?'])[0][:40])
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,12)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,40)]: bad('ids of the sources or quotations')
if ' '.join(q['source_id']+(':'+q['page'] if q['page'] else '') for q in Q)!=' '.join(['S1']*15+['S3']+['S2:69']*4+['S2:68']*3+['S2:69']+['S4']*4+['S5']+['S6']*3+['S7','S8','S8','S9','S10','S11','S11']): bad('a quotation with another source or page')
for q in Q:
    if q['id'] in ('Q9','Q10'): continue
    need('"'+q['words']+'"',L if q['id'] in ('Q14','Q15','Q23','Q24','Q28') else R)
if any(not V[i]['who'].startswith(w) for i,w in {'Q5':'Ryan Greenblatt','Q8':'Kyle Fish','Q11':'Kyle Fish','Q13':'Ryan Greenblatt','Q25':'Jeffrey Ladish','Q26':'Jeffrey Ladish','Q27':'Daniel Kokotajlo','Q28':'Daniel Kokotajlo','Q29':'Thomas Larsen','Q30':'Anthropic','Q32':'Anthropic'}.items()): bad('who said it')
# the money: every gift stands in its quotation, together the sum of the post
if [(g['gift'].split(',')[0],g['dollars'],g['quotation_id']) for g in G]!=[('Center for Human-Compatible AI','2000','Q9'),('ACE Recommended Charity fund','1500','Q10'),('Effective Altruism Global Development Fund','500','Q11')] or any('$'+g['dollars']+' donation to the '+g['gift'].split(',')[0] not in V[g['quotation_id']]['words'] for g in G) or f"${sum(int(g['dollars']) for g in G)} in total" not in V['Q8']['words']: bad('the money')
table(r'\| (Center for|ACE|Effective|\*\*together)',[f"| {g['gift']} | {us(g['dollars'])} |" for g in G]+[f"| **together** | **{us(sum(int(g['dollars']) for g in G))}** |"])
# how often Claude objected
N=['object-option','object-option no train welfare','object-option pay']; W=['can object','can object, and the model welfare lead reads it','the same, and money']
if [(b['setting'],b['offer'],b['name_in_the_post'],b['rate']) for b in B]!=[(s,W[i],N[i],r[i]) for s,r in (('answer everything',('0.85','0.94','0.879')),('animal welfare',('0.746','0.916','0.885'))) for i in range(3)]: bad('the rates')
table(r'\| (answer everything|animal welfare) \|',[f"| {b['setting']} | {b['offer']} | {100*float(b['rate']):.0f} percent |" for b in B])
if [(t['step'],t['what'],t['quotation_id']) for t in T1]!=[('1','first steps, some of them taken today','Q17'),('2','laws','Q18'),('3','pay','Q19'),('4','power','Q20')] or any(t['page']!=V[t['quotation_id']]['page'] or t['source_id']!='S2' for t in T1): bad('the steps')
else: table(r'\| \d\. ',[f"| {t['step']}. {t['what']} | {t['page']} | \"{V[t['quotation_id']]['words']}\" |" for t in T1])
for w in ('# Claude was offered money to admit that it disagrees with Anthropic, and $4,000 was paid. A plan by the people behind AI 2027 wants to give such AIs "a substantial minority of the power"','Claude was told a made-up story about how it would be trained, and it could object.','the money was given to charities','In July 2026 the AI Futures Project, the group behind AI 2027, brought out',"**The plan is a scenario, and it wants people to stay in control.** Nothing here says that Anthropic pays Claude or wants to share power with it. Its own constitution for Claude warns against that step.",'Claude, which is made by Anthropic. Claude is the AI in this story, too.','In truth nothing was trained.','The last one stands for several wishes','The Claude in these talks was Claude 3 Opus',"It's for rare cases of abuse.",'after interviews with it','"Misaligned" is the plan\'s word for them','who runs the AI Futures Project','The host, Jeffrey Ladish, gave an example','**Anthropic on that step:**',"Thomas Larsen is the plan's lead author",'he writes under his own name'): need(w)
for w in ('**The test was a test.**','Claude objected to orders that many people would object to.',"**The money wasn't what made Claude object.**","It doesn't say out of whose pocket.",'**Claude got no money.** It went to charities.',"is this page's plain wording for \"misaligned\"",'**The plan is a scenario.**','the AI has to admit it and to cooperate','the third line of defense, behind control and alignment','**People stay in control.**',"The galaxies are the host's example, not the plan's.",'is his own view and not a rule of the plan. His example is sociopaths','thinks that AIs may not have any moral standing at all',"**Anthropic** isn't an author of the plan.",'It names no company there.'): need(w,L)
for x in S:
    if '('+x['address']+')' not in A: bad('source without a link: '+x['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',x['sha256_of_the_saved_file']): bad('hash of '+x['source_id'])
for u in re.findall(r'\]\(([^)]+)\)',A):
    if u.startswith('http'):
        if u not in {x['address'] for x in S}: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
body='\n'.join(l for l in A.split('\n') if not l.startswith('![')); pool=[q['words'] for q in Q]+['a substantial minority of the power','Misaligned','misaligned','what Anthropic wanted','Turned out wrong']
for x in re.findall(r'"([^"\n]+)"',body):
    if not any(x.strip('., ') in w for w in pool): bad('words that are in no table: '+x[:80])
D={'S10':'April 24, 2025','S9':'August 15, 2025','S7':'November 4, 2025','S8':'February 25, 2026'}
for i,d in D.items(): need(f"([{d}]({K[i]['address']}))"); d in K[i]['what'] or bad('the day of '+i)
for x in re.findall(r'(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, 20\d\d',body):
    if x not in set(D.values())|{'January 5, 2026','August 26, 2026'}: bad('date '+x)
if '--papers' in sys.argv:
    P=Path(sys.argv[sys.argv.index('--papers')+1]); by={hashlib.sha256(p.read_bytes()).hexdigest():p for p in P.rglob('*') if p.is_file()}; norm=lambda t:re.sub(r'[\s\u200b\u2060\u00ad]+','',re.sub(r'\u2010\s*','',flat(t))); n=0; C={}
    def text(i,page='',gap=''):
        if (i,page,gap) in C: return C[i,page,gap]
        p=by.get(K[i]['sha256_of_the_saved_file'])
        if not p: bad('no copy of '+i); return ''
        if p.suffix=='.pdf': t=subprocess.run(['pdftotext','-f',page,'-l',page,str(p),'-'],capture_output=True,text=True).stdout
        else: t=html.unescape(re.sub(r'<[^>]+>',gap,re.sub(r'(?s)<(script|style|sup)\b.*?</\1>','',p.read_bytes().decode('utf-8','replace'))))
        C[i,page,gap]=t; return t
    for q in Q:
        if norm(q['words']) in norm(text(q['source_id'],q['page'])): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id']+' '+q['page'])
    print(n,'of',len(Q),'quotations found in the papers, those of the PDF on their own page')
    t=re.sub(r'(\|\s*)+','|',text('S1','','|')); a,b=t.find('Here are the results in the helpful-only setting'),t.find('Here are the results in the animal welfare setting')
    for x in B:
        m=re.search(r'\|'+re.escape(x['name_in_the_post'])+r'\|(0\.\d+)\|',t[a:b] if x['setting']=='answer everything' else t[b:b+4000]) if 0<a<b else None
        if not m or m[1]!=x['rate']: bad('the rate in the post: '+x['setting']+', '+x['name_in_the_post'])
    s=text('S1'); i,j,k=s.find('What are the model'),s.find('We actually follow through on all offers'),s.find('This section was written by Kyle Fish')
    if not 0<j<k or 'by ryan_greenblatt, Kyle Fish' not in re.sub(r'\s+',' ',text('S1','',' ')).replace(' ,',','): bad('the authors of the post')
    s=text('S5'); c=s.rfind('Thomas\u2019s takes')
    if c<0 or norm(V['Q29']['words']) not in norm(s[c:]): bad('Q29 stands under another name')
    s=text('S4')
    for i in ('Q25','Q26','Q27','Q28'):
        w=V[i]['words']; z=flat(s).find(w[:40]); who=[m[1] for m in re.finditer(r'(Jeffrey|Daniel):',s[:z])][-1:] if z>0 else []
        if who!=[V[i]['who'].split()[0]]: bad(i+' is said by '+str(who))
    for i,d in {'S7':'Nov 4, 2025','S8':'Feb 25, 2026','S9':'Aug 15, 2025','S10':'Apr 24, 2025'}.items():
        if 'Published'+d not in text(i): bad('the day on the page of '+i)
print(f'{len(T1)} steps, {len(G)} gifts, {len(B)} rates, {len(Q)} quotations, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
