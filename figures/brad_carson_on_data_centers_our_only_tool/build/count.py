"""Holds this page against its tables.  python3 -IB build/count.py --check   (--web also asks Anthropic's four pages)"""
import html,re,sys,urllib.request
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q=rows('tables/quotations.tsv'); S=rows('sources.tsv'); D=rows('tables/by_day.tsv'); PO=rows('tables/posts.tsv'); AR=rows('tables/posts_of_americans_for_responsible_innovation.tsv')
RAW=(O/'README.md').read_text(); PIC='\n'.join(re.findall(r'^!\[.*$',RAW,re.M)); R=re.sub(r'^!\[.*$','',RAW,flags=re.M); X=(O/'LIMITS.md').read_text()
def need(w,t=R,n=1):
    if t.count(w)!=n: bad(f'{t.count(w)} times and not {n}: {w[:90]}')
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,16)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,28)]: bad('ids of the sources or passages')
if [q['source_id'] for q in Q]!=['S1']*2+['S2']*2+['S3']*2+['S4']+['S5']*4+['S6']*5+['S7']*4+['S11']*2+['S13','S14','S9','S10','S15']: bad('a passage with another source')
if [q['who'] for q in Q]!=['Anthropic']*11+['Chuck Todd']+['Brad Carson']*4+['Mike Pesca']+['Brad Carson']*10: bad('who says a passage')
DAY={'S1':'2026-02-12','S2':'2026-07-21','S3':'2026-02-11','S4':'2025-11-12','S5':'2026-11-19','S6':'2026-12-07','S7':'2025-11-13','S8':'2026-12-07','S9':'2026-11-03','S10':'2026-11-04','S11':'2026-09-22','S12':'2026-12-23','S13':'2025-10-24','S14':'2025-10-24','S15':'2026-08-02'}
MON='January February March April May June July August September October November December'.split()
for q in Q:
    if DAY.get(q['source_id'])!=q['day']: bad('the day of '+q['id'])
for s in S:
    y,m,d=DAY.get(s['source_id'],'1-1-1').split('-')
    if f'{MON[int(m)-1]} {int(d)}, {y}' not in s['what']: bad('the day of '+s['source_id'])
    if '('+s['address']+')' not in R or s['address'].count('/')<3: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
T={q['id']:q['words'] for q in Q}; P={q['id']:q['place'] for q in Q}; A={s['source_id']:s['address'] for s in S}
if [P.get(k) for k in ('Q8','Q9','Q10','Q11')]!=['page 177']*2+['page 44']*2: bad('a page of the prospectus')
if [P.get(k) for k in ('Q12','Q13','Q14','Q15','Q16','Q17','Q18','Q19')]!=['minute 46:56','minute 47:05','minute 47:16','minute 48:14','minute 48:25','minute 14:53','from minute 14:57','from minute 14:57']: bad('a minute')
for i,w in T.items():
    if w.replace('"',"'") not in R.replace('"',"'"): bad('a passage that the page does not have: '+i)
for k,w in (('Q12','46:56, Chuck Todd:'),('Q13','47:05, Brad Carson:'),('Q14','47:16, Brad Carson:'),('Q15','48:14, Brad Carson:'),('Q16','48:25, Brad Carson:'),('Q17','14:53, Mike Pesca:'),('Q18','14:57, Brad Carson, in the answer:'),('Q19','Brad Carson, the next sentence:')): need('- **'+w+'** "'+T.get(k,'?').replace('"',"'")+'"')
if [(d['day'],d['who'],d['source_id'],d['passage']) for d in D]!=[('2025-10-24','Brad Carson','S13','Q23'),('2025-11-13','Brad Carson','S7','Q19'),('2026-02-11','Anthropic','S3','Q5'),('2026-02-12','Anthropic','S1','Q1'),('2026-07-21','Anthropic','S2','Q3'),('2026-08-02','Brad Carson','S15','Q27'),('2026-09-22','Brad Carson','S11','Q21'),('2026-11-04','Brad Carson','S10','Q26'),('2026-11-19','Anthropic','S5','Q11'),('2026-12-07','Brad Carson','S6','Q16')]: bad('the table by day')
for d in D: need(f"| [{d['day']}]({A.get(d['source_id'])}) | {d['who']} | \"{T.get(d['passage'],'?')}\" |")
if [(p['id'],p['day'],p['clock'],p['who'],p['address'],p['words'],p['views'],p['views_read_on']) for p in PO]!=[('P1','2026-11-03','11:35 PM CST','Brad Carson',A.get('S9'),T.get('Q25'),'726873','2026-12-23'),('P2','2026-11-04','6:12 AM CST','Brad Carson',A.get('S10'),T.get('Q26'),'233122','2026-12-23'),('P3','2026-08-02','3:09 PM CDT','Brad Carson',A.get('S15'),T.get('Q27'),'2494','2026-12-23')]: bad('the two posts of election night')
need('[August 2, 2026]('+A.get('S15','?')+'), 2,494 views by December 23: "'+T.get('Q27','?')+'"'); need('11:35 PM Central time]('+A.get('S9','?')+'), 726,873 views by December 23: "'+T.get('Q25','?')+'"'); need('November 4, 6:12 AM]('+A.get('S10','?')+'), 233,122 views by December 23: "'+T.get('Q26','?')+'"')
if len(AR)!=66 or AR[0]['day']!='2025-11-04' or AR[-1]['day']!='2026-12-22' or [a['day'] for a in AR]!=sorted(a['day'] for a in AR) or len({a['address'] for a in AR})!=66 or any(not re.search('data ?cent|datacent',a['words'],re.I) or not re.fullmatch(r'https://x\.com/americans4ri/status/\d+',a['address']) for a in AR): bad('the 66 posts')
SLOW=[a['day'] for a in AR if re.search(r'\bslow|\bpaus|\bpacing|superintell|catastroph|extinct',a['words'],re.I)]
if SLOW: bad('a post of the 66 speaks of slowing down: '+' '.join(SLOW))
for d,x in (('2026-07-13','Done right, data centers deliver jobs, tax revenue, and grid investment.'),('2026-12-06','Every community deserves a fair deal')):
    if not any(a['day']==d and x in a['words'] and '('+a['address']+')' in R for a in AR): bad('the post of '+d)
W=[a['words'].replace('"',"'") for a in AR]+["It's time for a fair deal on data centers"]+[w.replace('"',"'") for w in T.values()]+["our only tool to stop the crazy race"]
for x in re.findall(r'"([^"\n]+)"',R+'\n'+X):
    if x in ('Some of it','Democratic','stop'): continue
    if not any(x.rstrip('.') in w for w in W): bad('a passage that is in no table: '+x[:80])
for w in ('# Anthropic said that the group would "ensure America leads the AI race". The man who runs it calls the fight against data centers "our only tool to stop the crazy race"','Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.','It has the race twice:','The minutes are those of the show\'s own transcript','And a year earlier, on','has 753 words and none of them is on slowing down AI','to subscribers only','66 posts that name data centers in their own words','the first of November 4, 2025, the last of December 22, 2026','We read them one by one, and none says that this is a way to slow down AI.','Most are about secret contracts, electricity bills, rules and a say','the day before the podcast','On [The Trajectory of October 24, 2025]','111 days before the announcement','The day before the first $20 million,','puts its contracts together on page 177.','not data centers alone','On page 44, among the risks for investors, on states and towns that stop new data centers:','The next sentence:','made by Anthropic','There the question comes at 43:49 and "our only tool" at 45:11.','the whole talk as a video on its own channel'): need(w)
for w in ('**Anthropic does not pay for the fight against data centers.**','No page shows that it knew what Brad Carson would say, wanted it, or agrees with it.','**Ten months lie between.**','**The race is one of three purposes.**','**Neither Brad Carson nor the group started the movement against data centers,**','nothing here says that they run it or pay for it','**It isn\'t what Brad Carson would like best.** The passage at 48:14','is misinformation, by Brad Carson, not all','This page takes no side on that.','**August and December.**','each community may say no','this page only sets the two side by side','can be the party or the people','The sentence a few seconds earlier is on the Democrats.','43-1 is his count and 41-0 was his forecast.','Not every one of these measures was a ban.','nothing here says that he or his groups did','nothing here says that Anthropic pays for it','out of 1,164 of this account since March 2024','**Brad Carson is open about the pace.**','a race with China to one final weapon. No page shows that Anthropic knew that talk.','**Slowing down and stopping are two things.**','has asked for a slower pace as well','**The $900.9 billion**','some of them up to 20','there is none that names data centers. Not all of them could be read.','heard twice. The captions of the video have the same words','a call by the president or Congress to the labs comes first','**Others may have put these two side by side**'): need(w,X)
if PIC and (len(PIC.split('\n'))!=1 or not PIC.endswith('](CARD.png)') or RAW.split('\n')[2]!=PIC or PIC!="![Anthropic's announcement of February 12, 2026, that the group will ensure that America leads the AI race, $40 million in two gifts, under it Brad Carson's post of August 2, 2026, that data centers are going to have to be built if America is going to retain its leadership in the AI race, and Carson's words of December 7, 2026, that this is our only tool to stop the crazy race](CARD.png)"): bad('the picture line')
if '--web' in sys.argv:
    n=lambda t:re.sub(r'\s+',' ',t.replace('’',"'").replace('‘',"'").replace('“','"').replace('”','"').replace('\u2011','-').replace('\xa0',' '))
    for k in ('S1','S2','S3','S4'):
        t=re.sub(r' ([,.;:?!])',r'\1',n(html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'<(script|style)[^>]*>.*?</\1>',' ',urllib.request.urlopen(urllib.request.Request(A[k],headers={'User-Agent':'Mozilla/5.0'}),timeout=50).read().decode('utf8','replace'),flags=re.S)))))
        for q in Q:
            if q['source_id']==k and q['words'] not in t: bad('not on the page today: '+q['id'])
    print("asked Anthropic's four pages")
print('\n'.join('WRONG '+f for f in F) if F else f'{len(Q)} passages, {len(S)} sources, {len(D)} days'); print('count: FAIL' if F else 'count: PASS'); sys.exit(bool(F))
