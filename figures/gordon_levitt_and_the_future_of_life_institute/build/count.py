"""Holds this page against its tables.  python3 -IB build/count.py --check"""
import re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q=rows('tables/quotations.tsv'); S=rows('sources.tsv'); M=rows('tables/money.tsv'); W=rows('tables/newsletter.tsv'); V=rows('tables/videos.tsv'); R=(O/'README.md').read_text(); X=(O/'LIMITS.md').read_text(); A=R+X; ids={s['source_id']:s for s in S}
def need(w,t=R,n=1):
    if t.count(w)!=n: bad(f'{t.count(w)} times and not {n}: {w[:90]}')
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,19)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,18)]: bad('ids of the sources or passages')
if [q['source_id'] for q in Q]!='S1 S2 S3 S5 S6 S7 S7 S9 S9 S9 S10 S11 S12 S14 S15 S16 S17'.split(): bad('a passage with another source')
for q in Q:
    if q['words'] not in R: bad('passage is not on the page: '+q['id'])
for s in S:
    if s['source_id']!='S9' and '('+s['address']+')' not in R: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
D={m['what'].split(',')[0]+m['year']:int(m['dollars']) for m in M}
if D!={'contributions received2025':1625000,'spent2025':467094,'pay of its president2025':0,'grant to HITRECORD AI SAFETY DIGITAL MEDIA FUND2025':1000000,'lobbying2025':865349,'lobbying2024':401201,'recommended for the Secure AI Project2025':383000,'Speculation Grant to the Secure AI Project2025':520000}: bad('a sum in money.tsv '+str(D))
want=[f"| [{m['whose_paper']}]({ids[m['source_id']]['address']}) | {m['year']} | {m['what']} | {int(m['dollars']):,} |" for m in M[:6]]; have=[l for l in R.split('\n') if l.startswith('| [')]
if want!=have: bad('the table on the page is not money.tsv')
if 1625000-1000000!=625000 or 'The other $625,000 of that year' not in R: bad('the rest of the year')
if len(W)!=63 or any(int(r['times_the_institute_is_named']) for r in W) or min(r['day'] for r in W)!='2025-02-19' or max(r['day'] for r in W)!='2026-12-15': bad('the newsletter')
c=sum(int(r['times_the_word_nonprofit'])>0 for r in W); need(f'the word nonprofit is in {c} of them'); need('In the 63 posts of')
y=[r for r in V if r['line_on_the_institute']=='yes']
if len(V)!=14 or len(y)!=12 or min(r['day'] for r in y)!='2026-11-25' or len({r['address'] for r in V})!=14: bad('the videos')
need('Under 12 of 14 videos'); need('Since November 25, 2026 the institute is named'); need('stands since November 25, 2026')
for w in ('# Joseph Gordon-Levitt asked Utah\'s lawmakers for an AI law. The year before, a group that lobbies for such laws had given $1,000,000 to a nonprofit that Gordon-Levitt runs\n','The money went to the nonprofit and not to the actor.','recommended $383,000 for it in 2025 and had already awarded it a grant of $520,000 before that','one of the five on [the board','39-2390479','4 minutes and 34 seconds','It does not name them.','Who "they" are is not said.','are not in it.'): need(w)
for w in ('was not paid to testify','$0 in pay from the nonprofit','**Nothing here says that the institute asked for the testimony,** or that it took a side on H.B. 286 or SB 27.',"It is in the institute's return for 2025, so it came before the testimony.",'leaves out the names of the givers.','**It was not hidden.**','All of that is after the testimony.','**The day of the $520,000 is not known.** It was paid out:','A seat on a board is not a payment.','Posts on X are not part of this page.'): need(w,X)
body='\n'.join(l for l in A.split('\n') if not l.startswith('![')); pool=[q['words'] for q in Q]+['as a dad','they']
for x in re.findall(r'(?<!\w)"([^"\n]+)"',body):
    if not any(x.strip('.') in w for w in pool): bad('a passage that is in no table: '+x[:80])
for l in body.split('\n'):
    if l.startswith('> ') and l[2:] not in pool: bad('a passage that is in no table: '+l[:80])
days={'January 27, 2026','November 25, 2026','October 1, 2026','October 22, 2025','December 9, 2026','February 19, 2025','December 15, 2026'}
for x in re.findall(r'(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, 20\d\d',A):
    if x not in days: bad('date '+x)
ok={s['address'] for s in S}|{'https://www.anthropic.com/news/anthropic-raises-124-million-to-build-more-reliable-general-ai-systems'}
for u in re.findall(r'\]\(([^)]+)\)',A):
    if u.startswith('http'):
        if u not in ok: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
pic=[l for l in R.split('\n') if l.startswith('![')]
if len(pic)!=1 or not pic[0].endswith('](CARD.png)'): bad('the picture line')
for w in ('Joseph Gordon-Levitt, president, pay $0','given in 2025, by the donor\'s tax return','January 27, 2026','about the donor: not a word'):
    if pic and w not in pic[0]: bad('under the picture: '+w)
print(f'{len(M)} sums, {len(W)} posts, {len(V)} videos, {len(Q)} passages, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
