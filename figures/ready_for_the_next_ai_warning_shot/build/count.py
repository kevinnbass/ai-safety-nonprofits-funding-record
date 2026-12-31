"""Holds this page against its tables.  python3 -IB build/count.py --check   (--web also asks 80,000 Hours, Holly Elmore, PauseAI US, the House, the Public Papers and Anthropic)"""
import datetime,html,re,sys,urllib.request
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q=rows('tables/quotations.tsv'); S=rows('sources.tsv'); K=rows('tables/the_next_shocks.tsv'); W=rows('tables/the_law_of_2024.tsv'); D=rows('tables/shocks_so_far.tsv')
RAW=(O/'README.md').read_text(); PIC='\n'.join(re.findall(r'^!\[.*$',RAW,re.M)); R=re.sub(r'^!\[.*$','',RAW,flags=re.M); X=(O/'LIMITS.md').read_text(); A=R+X
def need(w,t=R,n=1):
    if t.count(w)!=n: bad(f'{t.count(w)} times and not {n}: {w[:90]}')
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,12)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,42)]: bad('ids of the sources or passages')
if [q['source_id'] for q in Q]!=['S1']*20+['S2']*3+['S3']+['S4']*7+['S5']*2+['S6']+['S7']*3+['S1']*4: bad('a passage with another source')
P={q['id']:q['place'] for q in Q}; T={q['id']:q['words'] for q in Q}
CH={'[00:02:27]':'Q1 Q2','[00:18:58]':'Q38 Q39','[00:30:38]':'Q7 Q40','[00:37:33]':'Q10 Q11 Q12 Q13 Q14 Q15 Q16 Q17 Q18 Q19 Q20 Q41','[01:00:13]':'Q3 Q4 Q5 Q6','[02:02:42]':'Q8 Q9'}
for c,ids in CH.items():
    if any(not P.get(i,'').endswith(c) for i in ids.split()): bad('the chapter of a passage: '+c)
if [P.get(k) for k in ('Q25','Q26','Q27','Q28','Q29','Q30','Q31','Q32','Q33')]!=['page 35']*4+['page 36','page 3','page 5','page 12','page 12']: bad('the page of a passage of the law')
for c in ('[01:00:13]','[00:30:38]','[02:02:42]','[00:18:58]'):
    if c not in R: bad('a chapter that the page does not name: '+c)
for i,w in T.items():
    if i in ('Q28','Q29'): continue                       # these two stand in the table of the law
    if w not in A: bad('a passage that the page does not have: '+i)
for s in S:
    if '('+s['address']+')' not in A: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
if [k['passage'] for k in K]!=['Q14','Q15','Q16','Q17','Q18']: bad('the list of shocks')
for k in K: need(f"| {k['what']} | \"{T.get(k['passage'],'?')}\" |")
if [(w['who'],w['how_long']) for w in W]!=[('The head of a new office alone','up to 60 days'),('Started or confirmed by the President','up to a year'),('Confirmed by Congress','longer')]: bad('who and how long in the law')
if T.get('Q28','?') not in W[0]['what'] or T.get('Q29','?') not in W[1]['what'] or 'no more than 60 days' not in T.get('Q26','') or 'no more than 1 year' not in T.get('Q27',''): bad('the powers in the law')
for w in W: need(f"| {w['who']} | {w['how_long']} | {w['what']} | {w['where']} |")
ad={s['source_id']:s['address'] for s in S}
if [(d['month'],d['short'],d['day'],d['source_id']) for d in D]!=[('April 2026',"Anthropic's Mythos",'April 7, 2026','S9'),('July 2026','the break-in at Hugging Face','July 16, 2026','S10')] or any(d['day'] not in next((s['what'] for s in S if s['source_id']==d['source_id']),'') for d in D): bad('the days of the two warning shots')
for d in D: need(f"| {d['day']} | [{d['what']}]({ad.get(d['source_id'])}) |")
need(f"| ? | \"{T.get('Q19','?')}\" |")
words=list(T.values())+['warning shot',P.get('Q3',''),P.get('Q7',''),P.get('Q8',''),P.get('Q38','')]
flat=lambda t:t.replace('"People are policy,"','(People are policy,)').replace('"Just keep funding university talent programmes through the singularity"','(Just keep funding university talent programmes through the singularity)').replace('"we just have to hope for warning shots"','(we just have to hope for warning shots)').replace('"high-concern" or "extremely high-concern."','(high-concern) or (extremely high-concern.)').replace('"clear and convincing evidence"','(clear and convincing evidence)')
words=[flat(w) for w in words]+['something like']
for x in re.findall(r'"([^"\n]+)"',flat(A)+'\n'+PIC):
    if not any(x.rstrip('.') in w for w in words): bad('a passage that is in no table: '+x[:80])
if (datetime.date(2001,10,26)-datetime.date(2001,9,11)).days!=45: bad('the 45 days')
for w in ('Luke Muehlhauser runs one of the AI policy teams at Coefficient Giving,','has two of them, AI Geopolitics under Luke Muehlhauser and U.S. AI Policy under Caleb Watney.','# The head of one of the AI policy teams at Coefficient Giving on the next AI scare: "just prepare to make maximal use of those warning shots"','on October 29, 2026 and prints every word of it','away from building political will for AI rules, and toward being ready when the next scare brings it','There are three things.','1. **Laws in the drawer.**','Muehlhauser calls that the hardest one','2. **People in place.**','3. **Relationships.**','The NDAA is the yearly law on the American military.',"The words in square brackets are the show's.",'on May 28, 2025 about the hope for warning shots','Elmore is against it:','The article is more than a year older than the talk and is not about Muehlhauser.','Another group, the Center for AI Policy, wrote [a model law of 40 pages](','in April 2024. Section 16 is on emergencies.','Narrow and harmless systems can be taken out.','came back on October 23, 2001','President George W. Bush [signed it]','on October 26, 2001, 45 days after September 11.','were read by Claude, an AI model made by Anthropic',"Mythos is Anthropic's, too."): need(w)
for w in ('**Nobody here says that they want a disaster.**','**Nothing here says that the two warning shots of 2026 hurt anybody.**','lists what they could be, and says that it is hard to know which ones will come','**Muehlhauser says that the answer can go wrong.**','**Laws in the drawer are only one of three things,**','**Muehlhauser names no program and no fellow.**','is allowed and common','the memo is not public','**The model law is another group\'s.** No paper here ties Muehlhauser or Coefficient Giving to it.','**It is a draft and never became law.**','**The powers were for an emergency.**','**The Center for AI Policy has shut down.**','on September 17, 2025','**The Patriot Act was not written in one day.**',"**The transcript is the show's own.**",'**Others may have written about this part of the talk,**'): need(w,X)
if PIC and (len(PIC.split('\n'))!=1 or not PIC.endswith('](CARD.png)') or RAW.split('\n')[2]!=PIC or any(w not in PIC for w in ('![The plan for the next AI scare.','just prepare to make maximal use of those warning shots','hospitals, a virus, jobs',"Anthropic's Mythos in April 2026, the break-in at Hugging Face in July 2026",'every three-ish months'))): bad('the picture line')
if '--web' in sys.argv:
    n=lambda t:re.sub(r'\s+',' ',t.replace('’',"'").replace('‘',"'").replace('“','"').replace('”','"').replace('\u2011','-').replace('\xa0',' '))
    for k in ('S1','S2','S3','S7'):
        t=re.sub(r' ([,.;:?!])',r'\1',n(html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'<(script|style)[^>]*>.*?</\1>',' ',urllib.request.urlopen(urllib.request.Request(ad[k],headers={'User-Agent':'Mozilla/5.0'}),timeout=50).read().decode('utf8','replace'),flags=re.S)))))
        for q in Q:
            if q['source_id']==k and q['words'] not in t: bad('not on the page today: '+q['id'])
    if 'October 26, 2001' not in urllib.request.urlopen(urllib.request.Request(ad['S8'],headers={'User-Agent':'Mozilla/5.0'}),timeout=50).read().decode('utf8','replace'): bad('the day of the signing')
    if 'Apr 7, 2026' not in urllib.request.urlopen(urllib.request.Request(ad['S9'],headers={'User-Agent':'Mozilla/5.0'}),timeout=50).read().decode('utf8','replace'): bad('the day of Mythos')
    print('asked 80,000 Hours, Holly Elmore, PauseAI US, the House, the Public Papers and Anthropic')
print('\n'.join('WRONG '+f for f in F) if F else f'{len(Q)} passages, {len(S)} sources, {len(K)} shocks, {len(D)} days, {len(W)} lines of the law'); print('count: FAIL' if F else 'count: PASS'); sys.exit(bool(F))
