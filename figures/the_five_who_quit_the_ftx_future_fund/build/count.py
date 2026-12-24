"""Holds this page against its tables.  python3 -IB build/count.py --check"""
import re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
M=rows('tables/messages.tsv'); Q=rows('tables/quotations.tsv'); P=rows('tables/the_five.tsv'); S=rows('sources.tsv'); R=(O/'README.md').read_text(); X=(O/'LIMITS.md').read_text(); A=R+X; ids={s['source_id']:s for s in S}
def need(w,t=R,n=1):
    if t.count(w)!=n: bad(f'{t.count(w)} times and not {n}: {w[:90]}')
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,26)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,26)] or [m['id'] for m in M]!=[f'M{i}' for i in range(1,12)]: bad('ids of the sources, passages or messages')
if [q['source_id'] for q in Q]!='S3 S3 S4 S5 S6 S7 S7 S8 S9 S10 S11 S12 S13 S15 S16 S17 S17 S18 S19 S20 S23 S24 S25 S25 S20'.split(): bad('a passage with another source')
for q in Q:
    if q['words'] not in R: bad('passage is not on the page: '+q['id'])
for s in S:
    if '('+s['address']+')' not in R: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
have=[l for l in R.split('\n') if re.match(r'\| \d+ \| ',l)]
if have!=[f"| {m['sheet_of_the_file']} | {m['time_in_dallas']} | {m['from']} | {m['words']} |" for m in M]: bad('the texts on the page are not messages.tsv')
W=[(m['sheet_of_the_file'],m['from'],m['words'][:18]) for m in M]
for w in (('8','Elon Musk','You vouch for him?'),('8','William MacAskill','Very much so! Very'),('9','Elon Musk','Ok then sure'),('29','Elon Musk','Does Sam actually '),('29','Elon Musk','Disliked "Could do')):
    if w not in W: bad('a row of the texts: '+str(w))
if [m['id'] for m in M if m['also_in_the_transcript_s2']!='yes']!=['M9'] or {m['from'] for m in M}!={'Elon Musk','William MacAskill','a banker'}: bad('who wrote, or what the transcript has')
if [p['who'] for p in P]!=['Nick Beckstead','Avital Balwit','Ketan Ramakrishnan','Leopold Aschenbrenner','William MacAskill'] or {p['the_name_ftx_on_that_page'] for p in P}!={'no'} or [p['own_page_source_id'] for p in P]!=['S11','S10','S12','S13','S14']: bad('the five')
want=[f"| {p['who']} | {p['at_the_fund']} | {p['today']} | [no FTX on it]({ids[p['own_page_source_id']]['address']}) |" for p in P if p['own_page_source_id'] in ids]
if [l for l in R.split('\n') if 'no FTX on it' in l]!=want: bad('the table of the five')
for w in ('Five people signed its letter.','On the pages about them today the name FTX does not appear. Claude read the five on December 23, 2026.','ten of the eleven rows were also compared','The row with the thumbs down is not in that transcript.','the row between the two says why: the blockchain','MacAskill was not paid staff.','about its round of $65 billion','two in California, one in New York and one in Illinois','does name the fund,','spent $10,452,690 for Flynn','for $500 million. In March 2024 its estate was selling two thirds of them for $884 million','were read by Claude, an AI model made by Anthropic. One of the five works at Anthropic.','sat on the board of Effective Ventures','wrote in June 2026 that'): need(w)
for w in ('**Nobody on this page is accused of a crime.**','**Nothing here says that one of them knew of the fraud.**','**It does not say why the name FTX is missing.**','**The five pages are those of December 23, 2026.**','**MacAskill was an unpaid adviser,**','**What the hedge fund holds in Anthropic today** is not shown here.','searched ten more pages','it was about the blockchain.**','**The table has eleven messages.**','turned straight by less than half a degree','is what Dario Amodei said in June 2026.','**Helping with a bill is not writing it.**','is not shown here. Musk let MacAskill introduce the two'): need(w,X)
body='\n'.join(l for l in A.split('\n') if not l.startswith(('![','| '))); pool=[q['words'] for q in Q]+[m['words'] for m in M]+['Self','Disliked','HIGHLY CONFIDENTIAL']
for x in re.findall(r'(?<!\w)"([^"\n]+)"',body):
    if not any(x.strip('.,') in w for w in pool): bad('a passage that is in no table: '+x[:80])
ok={s['address'] for s in S}
for u in re.findall(r'\]\((\S+?)\)(?=[\s.,:;|)]|$)',A):
    if u.startswith('http'):
        if u not in ok: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
pic=[l for l in R.split('\n') if l.startswith('![')]
if len(pic)!=1 or not pic[0].endswith('](CARD.png)'): bad('the picture line')
print(f'{len(M)} messages, {len(P)} people, {len(Q)} passages, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
