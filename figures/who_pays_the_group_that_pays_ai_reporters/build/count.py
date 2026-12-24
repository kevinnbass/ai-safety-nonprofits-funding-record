"""Holds this page against its tables.  python3 -IB build/count.py --check"""
import datetime as dt,json,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
G=rows('tables/grants.tsv'); D=rows('tables/supporters.tsv'); Q=rows('tables/quotations.tsv'); S=rows('sources.tsv'); R=(O/'README.md').read_text(); X=(O/'LIMITS.md').read_text(); A=R+X; ids={s['source_id']:s for s in S}
def need(w,t=R,n=1):
    if t.count(w)!=n: bad(f'{t.count(w)} times and not {n}: {w[:90]}')
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,30)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,20)]: bad('ids of the sources or passages')
if [q['source_id'] for q in Q]!='S11 S10 S12 S13 S14 S15 S15 S16 S16 S17 S20 S21 S23 S24 S25 S26 S27 S28 S29'.split(): bad('a passage with another source')
for q in Q:
    if q['words'].rstrip(',') not in A: bad('passage is not on the page: '+q['id'])
for s in S:
    if '('+s['address']+')' not in A: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
n=lambda g:int(g['dollars']); cg=[g for g in G if g['funder']=='Coefficient Giving']; jt=[g for g in G if g['main_source_of_the_funders_money']=='Jaan Tallinn']; tot=sum(map(n,G)); a=sum(map(n,cg)); b=sum(map(n,jt)); big=max(G,key=n)
if (len(G),len(cg),len(jt),len({g['funder'] for g in G}))!=(12,4,3,7): bad('the number of grants')
if {g['funder'] for g in jt}!={'Survival and Flourishing Fund'}: bad('the source of the second fund')
need(f'of ${tot:,} in 12 grants with a public amount since February 2024, ${a:,} are from Coefficient Giving and ${b:,} from the Survival and Flourishing Fund, together {100*(a+b)/tot:.1f} percent'); need(f'# {round(100*(a+b)/tot)} percent of the money with a public amount for the Tarbell Center')
need(f"The largest is of February 11, 2026. It's ${n(big):,}, {n(big)/(a-n(big)):.1f} times Coefficient Giving's three earlier grants"); need('were read by Claude, an AI model made by Anthropic.'); need(f'Of $30 million the ${a+b:,} of the two funds are {100*(a+b)/30e6:.0f} percent at most.',X); need(f'| | **All 12** | | **{tot:,}** |')
import hashlib
J=O/'data/coefficient_giving_search_tarbell.json'; j=[h for h in json.loads(J.read_text())['hits'] if h['organization_name']==['Tarbell Center for AI Journalism']]
if sorted((dt.datetime.fromtimestamp(h['award_date'],dt.timezone.utc).strftime('%Y-%m-%d'),h['grant_amount']) for h in j)!=sorted((g['day_or_year'],n(g)) for g in cg): bad('the saved list and the four grants are not the same')
if hashlib.sha256(J.read_bytes()).hexdigest()!=ids['S1']['sha256_of_the_saved_file']: bad('the saved list is not the file in sources.tsv')
if {g['kind'] for g in G if g['funder'] in ('ACX Grants','Julia Wise and Jeff Kaufman')}!={'awarded to the center\'s director, Cillian Crosson, for Tarbell Voices','given through a donor-advised fund, a quarter of $42,172'}: bad('the kind of two grants')
if big['day_or_year']!='2026-02-11' or min(g['day_or_year'] for g in G if len(g['day_or_year'])>4)!='2024-02-10': bad('the days')
want=[f"| {g['day_or_year']} | [{g['funder']}]({g['address']}) | {g['kind']} | {n(g):,} |" for g in G]; have=[l for l in R.split('\n') if re.match(r'\| 20\d\d',l)]
if want!=have: bad('the table on the page is not grants.tsv')
no=[d for d in D if d['has_a_public_amount_in_grants_tsv']=='no']; least=sum({'$1M and more':1000000,'$100k to $1M':100000,'$10k to $100k':10000}.get(d['size_by_the_center'],0) for d in no)
need(f"The center's list has {len(D)} names, and {len(no)} of them have no public amount."); need(f'the ten gave at least ${least:,} together.'); need(f"The ${a+b:,} on record from the two funds are {100*(a+b)/30e6:.0f} percent of $30 million, so they are at most {100*(a+b)/30e6:.0f} percent of what the center says it has raised."); need('One is Longview Philanthropy, with $1 million or more in 2026.')
if (len(D),len(no),least)!=(19,10,1450000) or ('$1M and more','Longview Philanthropy','2026','no') not in {tuple(d.values()) for d in D}: bad('the list of supporters')
for w in ('Nothing on this page contradicts that.','has no word on shareholders','lists both funds among its supporters','The foundation is not named there.','Coefficient Giving runs mostly on the money of Dustin Moskovitz and Cari Tuna','names Jaan Tallinn as the source','is not shown here.','is not counted here.','and Moskovitz was in it','Tuna said that this was partly to','first announced funding round\n','A grant of $999,000 in September 2023 to Training for Good','answered 404 on December 23, 2026','The search behind the list still answered on December 23, 2026, and its five rows are','speaks of people who work there today','The wave is the new money expected from AI.','still ran through a sponsor','that was up in December 2026',"fourth grant, three times its first three",'Six newsrooms with its fellows say that the center, or their funders, have no say in their reporting, and TIME says that its editors alone decide.'): need(w)
if [q['words'] for q in Q[12:]]!=re.findall(r'"([^"\n]+)"',R.split('## What the newsrooms say')[1].split('\n## ')[0]): bad('the seven newsrooms')
for w in ('**It does not show that the center broke its word.**','not a company and not an employee','came out of shares of Anthropic.**','Tax returns to June 2025 show $999,500 from Good Ventures for the fellowship and Training for Good','and $816,000 to the center\'s former sponsor, the size of the award of 2024','Whose money is behind the later awards is not public.','that was up on December 23, 2026 the center writes','funders have no say in which fellows and grants it picks','**Awarded is not paid.**','$200,000 of Tallinn\'s $783,000 is a match','**It is not all of the money.**',f'{len(no)} supporters on its list','**Nothing here says that a story was bought or steered.**','is not public.** The center says that it pays them','is not known.** Moskovitz'): need(w,X)
body='\n'.join(l for l in A.split('\n') if not l.startswith('![')); pool=[q['words'] for q in Q]+['our foundation','a nonprofit vehicle']
for x in re.findall(r'(?<!\w)"([^"\n]+)"',body):
    if not any(x.strip('.,') in w for w in pool): bad('a passage that is in no table: '+x[:80])
days={'February 11, 2026','December 23, 2026','May 28, 2021','March 30, 2026','August 26, 2026','November 10, 2025','December 18, 2025','November 25, 2026'}
for x in re.findall(r'(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, 20\d\d',A):
    if x not in days: bad('date '+x)
ok={s['address'] for s in S}|{g['address'] for g in G}
for u in re.findall(r'\]\(([^)]+)\)',A):
    if u.startswith('http'):
        if u not in ok: bad('address '+u)
    elif u!='CARD.png' and not u.startswith('../') and not (O/u).exists(): bad('no file '+u)
pic=[l for l in R.split('\n') if l.startswith('![')]
if len(pic)!=1 or not pic[0].endswith('](CARD.png)'): bad('the picture line')
o=tot-a-b; sh=[100*x/tot for x in (a,b,o)]; ce=[int(x) for x in sh]
for i in sorted(range(3),key=lambda i:ce[i]-sh[i])[:100-sum(ce)]: ce[i]+=1
need(f'The three shares are {sh[0]:.1f}, {sh[1]:.1f} and {sh[2]:.1f} percent. They are drawn as {ce[0]}, {ce[1]} and {ce[2]}, so that they make {sum(ce)}.',X)
for w in (f'A dollar as {sum(ce)} coins, for the {len(G)} grants with a public amount to the Tarbell Center, ${tot:,} since 2024.',f'{ce[0]} coins are from Coefficient Giving, ${a:,}, mostly the money of Dustin Moskovitz and Cari Tuna.',f'{ce[1]} are from the Survival and Flourishing Fund, ${b:,}, here the money of Jaan Tallinn.',f'{ce[2]} are from five others, ${o:,}.','led by Tallinn, with Moskovitz in it','no money from frontier AI companies or their employees, and that funders have no say'): need(w,pic[0] if pic else '')
if len({g['funder'] for g in G})!=7: bad('five others')
print(f'{len(G)} grants, {len(D)} supporters, {len(Q)} passages, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
