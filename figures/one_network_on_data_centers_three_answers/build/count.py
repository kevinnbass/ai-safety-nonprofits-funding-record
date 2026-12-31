"""Holds this page against its tables.  python3 -IB build/count.py --check"""
import re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q=rows('tables/quotations.tsv'); S=rows('sources.tsv'); AN=rows('tables/three_answers.tsv'); PA=rows('tables/the_two_super_pacs.tsv')
RAW=(O/'README.md').read_text(); PIC='\n'.join(re.findall(r'^!\[.*$',RAW,re.M)); R=re.sub(r'^!\[.*$','',RAW,flags=re.M); X=(O/'LIMITS.md').read_text()
def need(w,t=R,n=1):
    if t.count(w)!=n: bad(f'{t.count(w)} times and not {n}: {w[:90]}')
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,19)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,18)]: bad('ids of the sources or passages')
if [q['source_id'] for q in Q]!=['S1','S2','S1','S4','S6','S6','S7','S8','S9','S10','S12','S13','S14','S15','S16','S17','S18']: bad('a passage with another source')
if [q['who'] for q in Q]!=['Fox','Chris Stewart','Chris Stewart','Brad Carson','Ian Masters']+['Brad Carson']*4+['Deseret News','Public First Action','Public First Action','Inside Political Money','Anthropic','Anthropic','Brad Carson','Americans for Responsible Innovation']: bad('who says a passage')
A={s['source_id']:s['address'] for s in S}; T={q['id']:q['words'] for q in Q}; P={q['id']:q['place'] for q in Q}
DAY={'S1':'2025-11-30','S2':'2025-11-30','S3':'2025-11-20','S4':'2025-11-20','S5':'2026-01-28','S6':'2026-01-28','S7':'2026-11-03','S8':'2026-11-03','S9':'2026-11-04','S10':'2026-06-09','S11':'2026-06-13','S12':'2026-07-17','S13':'2026-11-04','S14':'2026-10-09','S15':'2026-02-12','S16':'2026-07-21','S17':'2026-08-02','S18':'2026-07-28'}
MON='January February March April May June July August September October November December'.split()
for q in Q:
    if DAY.get(q['source_id'])!=q['day']: bad('the day of '+q['id'])
for s in S:
    y,m,d=DAY.get(s['source_id'],'1-1-1').split('-')
    if f'{MON[int(m)-1]} {int(d)}, {y}' not in s['what']: bad('the day of '+s['source_id'])
    if '('+s['address']+')' not in R or not s['address'].startswith('https://'): bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
if [P.get(k) for k in ('Q1','Q2','Q3')]!=['minute 3:11','about minute 11','about minute 6:20']: bad('a minute')
for i,w in T.items():
    if w not in R: bad('a passage that the page does not have: '+i)
need('Fox at 3:11: "'+T.get('Q1','?')+'"'); need('- **About minute 11, asked about jobs, children and China:** "'+T.get('Q2','?')+'"'); need('- **About minute 6:20:** "'+T.get('Q3','?')+'"')
need('Ian Masters asks: "'+T.get('Q5','?')+'" Brad Carson: "'+T.get('Q6','?')+'"')
for i,s,w in (('Q4','S3','The Road to Accountable AI, November 20, 2025'),('Q10','S10','Deseret News, June 9, 2026'),('Q14','S15','February 12, 2026'),('Q15','S16','July 21, 2026')): need(f'[{w}]({A.get(s)}): "{T.get(i)}"')
for i,s,w,v in (('Q7','S7','November 3, 8:56 PM Central time',':**'),('Q8','S8','November 3, 11:35 PM','**, 726,873 views by December 23:'),('Q9','S9','November 4, 6:12 AM','**, 233,122 views by December 23:'),('Q11','S12','Public First Action, July 17, 2026',':**'),('Q12','S13','Public First Action, November 4, 2026',':**'),('Q13','S14','Inside Political Money, October 9, 2026',':**'),('Q16','S17','August 2, 2026',':**')): need(f'- **[{w}]({A.get(s)}){v} "{T.get(i)}"')
need(f"- **His lobbying group on its own poll, [July 28, 2026]({A.get('S18')}):** \"{T.get('Q17')}\"")
if [(z['day'],z['who'],z['source_id'],z['words']) for z in AN]!=[('2025-11-30','Chris Stewart, on Fox','S1','build the data centers here'),('2026-06-09','the Deseret News, on the super PAC that Chris Stewart leads','S10','neutral on AI data centers'),('2026-11-03','Brad Carson, on X','S8','are, I predict, going to go 41-0')]: bad('the three answers')
for z,k in zip(AN,('Q2','Q10','Q8')):
    if z['words'] not in T.get(k,''): bad('an answer that is not in its passage: '+z['words'])
    need(f"| [{z['day']}]({A.get(z['source_id'])}) | {z['who']} | \"{z['words']}\" |")
if [(z['super_pac'],z['led_by'],z['side'],z['dollars_of_ads'],z['through']) for z in PA]!=[('Jobs and Democracy PAC','Brad Carson','candidates of the Democrats','18417061.49','2026-11-23'),('Defending Our Values PAC','Chris Stewart','candidates of the Republicans','7880855.10','2026-11-23')]: bad('the two super PACs')
c=[round(float(z['dollars_of_ads'])*100) for z in PA]
if len(c)==2: need(f'${c[0]/100:,.0f} by Jobs and Democracy PAC and ${c[1]/100:,.0f} by Defending Our Values PAC, together ${sum(c)/100:,.0f}. One more ad, $57,720 for Brian Poindexter of April 22, was canceled and paid back within five days, and with it the sum is ${sum(c)/100+57720:,.0f}. No filing says whose money paid for them.')
W=list(T.values())+['41-0','not in my backyard']
for x in re.findall(r'"([^"\n]+)"',R+'\n'+X):
    if x in ('um',) : continue
    if not any(x.rstrip('.').lower() in w.lower() for w in W): bad('a passage that is in no table: '+x[:80])
for w in ('# One political network, three answers on data centers: "build the data centers here", "41-0" against them, and "neutral"','Chris Stewart, a former Republican congressman from Utah, and Brad Carson, a former Democratic congressman from Oklahoma, founded Public First Action','Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.',"**On Fox Chris Stewart didn't speak for this network.** Fox had him on for another job, as the head of an AI initiative at the America First Policy Institute.",'the daily podcast of Fox News',"That is about electric power for AI. He doesn't name data centers in these sentences.",'Voters in 41 places had data centers on the ballot, by his count.',"It is the paper's own sentence.",'printed the same story on June 13','for and against 16 candidates, through November 23, 2026','[the page on the ads](../public_first_ads_16_candidates/)','**He counted, the voters voted.** In none of the three posts does he say that he wanted the votes to go that way.','made by Anthropic','at minute 11.'): need(w)
for w in ('**On Fox Chris Stewart was there for another job.** Nothing here says that the network said it there','**A group may leave a question open.**','**Forty-one to nothing was a forecast,** and 43-1 is Brad Carson\'s own count.','Not every one of these measures was a ban','**Nobody here started, paid for or ran these votes,** as far as this page shows.','**Eleven months lie between**','**Nothing here says that Anthropic asked for one of the answers.**','months after the Fox podcast','it cannot be used for elections','This page takes no side on that.','heard by two machines',"We don't know if both still hold.",'**Others may have put these three side by side,**'): need(w,X)
WANT="![Which one is it? One political network on data centers, three answers. Chris Stewart, Republican, on the Fox News Rundown, November 30, 2025: If you want to have good jobs for American workers, then build the data centers here. The Deseret News on Stewart's super PAC, June 9, 2026: Defending Our Values is neutral on AI data centers. Brad Carson, Democrat, on X, November 3, 2026: the 41 datacenter moratoria are, I predict, going to go 41-0. Under them Carson's words of January 28, 2026: Chris and I work on it together.](CARD.png)"
if PIC!=WANT or (PIC and (RAW.split('\n')[2]!=PIC or not PIC.endswith('](CARD.png)'))): bad('the picture line')
print('\n'.join('WRONG '+f for f in F) if F else f'{len(Q)} passages, {len(S)} sources, {len(AN)} answers'); print('count: FAIL' if F else 'count: PASS'); sys.exit(bool(F))
