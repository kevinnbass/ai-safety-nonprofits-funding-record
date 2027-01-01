"""Reads the four tax returns again and holds this page against them and its tables.  python3 -IB build/count.py --check"""
import html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q=rows('tables/quotations.tsv'); S=rows('sources.tsv'); BO=rows('tables/the_board.tsv'); GI=rows('tables/gifts_with_a_name.tsv'); FE=rows('tables/moskovitz_to_ff_pac.tsv')
RAW=(O/'README.md').read_text(); PIC='\n'.join(re.findall(r'^!\[.*$',RAW,re.M)); R=re.sub(r'^!\[.*$','',RAW,flags=re.M); X=(O/'LIMITS.md').read_text()
def need(w,t=R,n=1):
    if t.count(w)!=n: bad(f'{t.count(w)} times and not {n}: {w[:90]}')
A={s['source_id']:s['address'] for s in S}; T={q['id']:q['words'] for q in Q}; MO='January February March April May June July August September October November December'.split()
day=lambda s:f'{MO[int(s[5:7])-1]} {int(s[8:])}, {s[:4]}'
# the four tax returns
D={k:(O/'data'/n).read_text() for k,n in (('a','future_tech_insights_990ez_2024.xml'),('b','future_tech_insights_990_2025.xml'),('c','open_philanthropy_action_fund_990_2024.xml'),('g','good_ventures_990pf_2024_2025.xml'))}
def g(t,k):
    v=re.findall(f'<{k}(?: [^>]*)?>([^<]*)</{k}>',t); return html.unescape(v[0]) if v else ''
def one(t,k):
    v=[x for x in re.findall(f'<{k}>.*?</{k}>',t,re.S) if 'FUTURE TECH INSIGHTS' in x]
    if len(v)!=1: bad(f'{len(v)} lines for the group in {k}'); return ''
    return v[0]
a,b,c,gv=(D[k] for k in 'abcg'); fa=re.search(r'<Filer>.*?</Filer>',a,re.S)[0]
adr=f"{g(fa,'AddressLine1Txt')}, {g(fa,'CityNm')}, {g(fa,'StateAbbreviationCd')} {g(fa,'ZIPCd')}"
if (g(a,'EIN'),g(b,'EIN'),g(a,'TaxPeriodBeginDt'),g(a,'TaxPeriodEndDt'),g(a,'SignatureDt'),g(a,'ReturnTypeCd'))!=('994575862','994575862','2024-08-20','2024-12-31','2025-04-28','990EZ'): bad('the head of the first return')
OF=[(g(x,'PersonNm'),g(x,'TitleTxt'),g(x,'AverageHrsPerWkDevotedToPosRt'),g(x,'CompensationAmt'),'') for x in re.findall(r'<OfficerDirectorTrusteeEmplGrp>.*?</OfficerDirectorTrusteeEmplGrp>',a,re.S)]
OG=[(g(x,'PersonNm'),g(x,'TitleTxt'),g(x,'AverageHoursPerWeekRt'),g(x,'ReportableCompFromOrgAmt'),g(x,'OtherCompensationAmt')) for x in re.findall(r'<Form990PartVIISectionAGrp>.*?</Form990PartVIISectionAGrp>',b,re.S)][:6]
if [(r['return'],r['name'],r['title'],r['hours_a_week'],r['pay'],r['other_pay']) for r in BO]!=[('2024',*x) for x in OF]+[('2025',*x) for x in OG]: bad('the board')
did=g(a,'DescriptionProgramSrvcAccomTxt'); gifts=int(g(a,'ContributionsGiftsGrantsEtcAmt')); ac=one(c,'RecipientTable'); gg=one(gv,'GrantOrContributionPdDurYrGrp')
if not gifts==int(g(ac,'CashGrantAmt') or 0)==100000 or g(ac,'RecipientEIN')!='994575862': bad("the first year's money")
if [(z['giver'],z['source_id'],z['from'],z['to'],z['dollars'],z['purpose']) for z in GI]!=[('Open Philanthropy Action Fund','S3',g(c,'TaxPeriodBeginDt'),g(c,'TaxPeriodEndDt'),g(ac,'CashGrantAmt'),g(ac,'PurposeOfGrantTxt')),('Good Ventures Foundation','S4',g(gv,'TaxPeriodBeginDt'),g(gv,'TaxPeriodEndDt'),g(gg,'Amt'),g(gg,'GrantOrContributionPurposeTxt')),('Vanguard Charitable','S5','2024-07-01','2025-06-30','1262250',"FOR RECIPIENT'S EXEMPT PURPOSE")]: bad('the gifts with a name')
if len(OF)==5: need(f'| Address | {adr} | the mailing address of Open Philanthropy, on its own pages of [February 2024]({A.get("S6")}) and [March 2025]({A.get("S7")}), and today as [Coefficient Giving]({A.get("S8")}), its name since November 2025 |'); need(f'| {OF[0][1].capitalize()} | {OF[0][0]} | at Open Philanthropy: an article [of September 29, 2023]({A.get("S9")}) is by Jason Schukraft'); need(f'| {OF[1][1].capitalize()} | {OF[1][0]} | a lawyer at Open Philanthropy: among [the new hires of 2021]({A.get("S11")}), General Counsel [in 2026]({A.get("S12")}), and [at METR]({A.get("S13")}) later |'); need(f'| Chief executive officer | {OF[4][0]} | one hour a week and no pay, like the other four |')
if len(OF)!=5 or OF[4][1]!='CHIEF EXECUTIVE OFFICER' or {x[2:4] for x in OF}!={('1.00','0')}: bad('the chief executive')
need(f'| All gifts of the year | ${gifts:,} | the Open Philanthropy Action Fund gave it [exactly $100,000 in 2024]({A.get("S3")}) |'); need(f'| What it did | "{did}" | |')
y=int(g(b,'CYContributionsGrantsAmt')); ts=int(g(b,'TotalSupportAmt')); sc=int(g(b,'SubstantialContributorsTotAmt')); two=ts*.02
if round(3400000-two)!=sc or g(b,'BusinessNameLine1')!='RESTRICTED' or 'DUSTIN MOSKOVITZ' not in c: bad('the second return')
need(f'**${y:,} in all in 2025,** by [the second return]({A.get("S2")}). For every giver it has the word "RESTRICTED".'); need(f'without public charities: ${sc:,}. Two percent is ${two:,.2f}. One giver of exactly $3,400,000 makes that number to the dollar. Two givers would have to come to ${sc+2*two:,.0f} together, give or take a dollar. That is arithmetic and no proof')
need(f'- **${int(g(gg,"Amt") or 0):,}** from [Good Ventures]({A.get("S4")}), the foundation of Dustin Moskovitz and Cari Tuna, "GENERAL SUPPORT", in its year from July 1, 2024 to June 30, 2025.'); need(f'- **$1,262,250** from [Vanguard Charitable]({A.get("S5")}) in the same year.')
# the eight gifts
s=sum(round(float(z['dollars'])*100) for z in FE)
if len(FE)!=8 or s!=5000000000 or [z['day'] for z in FE]!=sorted(z['day'] for z in FE) or FE[0]['day']!='2024-08-28' or FE[-1]['day']!='2024-10-22' or len({z['transaction_id'] for z in FE})!=8 or {z['name'] for z in FE}!={'MOSKOVITZ, DUSTIN A'}: bad('the eight gifts')
for z in FE: need(f"| {day(z['day'])} | {float(z['dollars']):,.0f} |")
need('| Together | 50,000,000 |'); need(f'he gave ${s/100:,.0f} to FF PAC, the PAC that [spent $306 million]({A.get("S29")}) for Kamala Harris.')
# sources and passages
if [z['source_id'] for z in S]!=[f'S{i}' for i in range(1,31)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,17)]: bad('ids of the sources or passages')
if [q['source_id'] for q in Q]!='S19 S21 S23 S23 S16 S16 S14 S15 S25 S25 S25 S27 S28 S12 S13 S25'.split(): bad('a passage with another source')
if [q['who'] for q in Q]!=['Brendan Steinhauser']*4+['The Hill']*2+['the complaint','The New York Times']+['Luke Muehlhauser']*3+['the group']*2+['Coefficient Giving','METR','Luke Muehlhauser']: bad('who says a passage')
if [q['day'] for q in Q]!='2026-06-30 2026-01-28 2025-08-04 2025-08-04 2025-06-30 2025-06-30 2026-11-12 2026-05-13 2026-10-29 2026-10-29 2026-10-29 2026-11-12 2026-11-13 2026-05-08 2026-11-25 2026-10-29'.split(): bad('the day of a passage')
for z in S:
    if '('+z['address']+')' not in R and z['source_id'] not in ('S1',) or not z['address'].startswith('https://'): bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for q in Q[:-3]+Q[-1:]:
    if q['day'].replace('-','') and day(q['day']) not in {z['source_id']:z['what'] for z in S}.get(q['source_id'],''): bad('the day of '+q['id'])
    need('"'+q['words']+('.' if 0 else '')+'"')
def ln(i,w): return f'[{w}]({A.get(i)})'
need(f"- **{ln('S23','Lions of Liberty, August 4, 2025')}:** \"{T.get('Q3')}\", and then: \"{T.get('Q4')}\" ({ln('S24','second transcription')})")
need(f"- **{ln('S21','The Chad Hasty Show, January 28, 2026')}**, asked what the Alliance is: \"{T.get('Q2')}\" ({ln('S22','second transcription')})")
need(f"- **{ln('S19','1000 Hours Outside, June 30, 2026')}**, on a friend: \"{T.get('Q1')}\" ({ln('S20','second transcription')})")
need(f"- **{ln('S16','The Hill, June 30, 2025')}:** \"{T.get('Q5')}\", and: \"{T.get('Q6')}\".")
need(f"{ln('S14','The complaint of November 12, 2026')}: \"{T.get('Q7')}\"."); need(f"{ln('S15','The New York Times wrote it on May 13, 2026')}: \"{T.get('Q8')}\" The group has that story on its own website.")
need(f"Luke Muehlhauser runs one of the AI policy teams at Coefficient Giving. On {ln('S25','the 80,000 Hours Podcast, October 29, 2026')} he says how they start groups now: \"{T.get('Q9')}\" And: \"{T.get('Q10')}\". In that answer he names no group. \"{T.get('Q11')}\"")
need(f"there he tells it the other way around: \"{T.get('Q16')}\".")
need(f"- **{ln('S27','November 12, 2026')}:** with three other groups it went to court, in its own words \"{T.get('Q12')}\". The five are Anthropic, Google, Meta, OpenAI and SpaceX's AI company."); need(f"- **{ln('S28','November 13, 2026')}:** \"{T.get('Q13')}\". Five groups signed the letter.")
W=list(T.values())+['Brendan Steinhauser',adr,did,'GENERAL SUPPORT','RESTRICTED','and other CG colleagues','a new advocacy group','started']
for x in re.findall(r'"([^"\n]+)"',R+'\n'+X):
    if x!='um' and not any(x.rstrip('.').lower() in w.lower() for w in W): bad('a passage that is in no table: '+x[:80])
for w in ("# Who set up the Alliance for Secure AI? Its first tax return has the funder's address, two people of the funder and only the funder's money",'that the group is "an organization that I started".','has another president, Jason Schukraft of Open Philanthropy, the philanthropy of Dustin Moskovitz and Cari Tuna. Brendan Steinhauser is on that return, too, as chief executive. All five people on it have one hour a week and no pay.','**What is not new here:** that Coefficient Giving paid for the group.','employer number 99-4575862','has the website WWW.SECUREAINOW.ORG. Brendan Steinhauser signed it on April 28, 2025. The return was filed electronically. The cuts on the card show it the way','so the million came between January and June 2025','It gives in its own name, and the return does not say whose money it was.',"and the return doesn't say who it is",'A founder of Facebook with Mark Zuckerberg, and a director of the Open Philanthropy Action Fund','an AI model made by Anthropic. Anthropic is one of the five companies that the group has sued.'): need(w)
for w in ('never said that nobody pays for the group.**','no host asked who pays, and he named no donor','In two of the three talks quoted here he says himself that there were other people first.','He is on the first return, too, as chief executive, and he signed it. When he was hired is not on it.','The return has the names and no word on where the people work.','Where the other two directors worked in 2024 is not said here.','**The gifts are general support.** Nothing here shows that a giver wrote a word that he says, or chose him.','**He has been a conservative for his whole career,**','**The gifts to FF PAC have nothing to do with the group.**',"In that answer he doesn't speak of this group. Earlier in the same interview he does",'**The group has sued Anthropic, too.**','does not stand on the team page of Coefficient Giving','That is common, and the return is public.','heard by two machines','**There may be others**'): need(w,X)
WANT='![Brendan Steinhauser on Texas radio, January 28, 2026: The Alliance for Secure AI is an organization that I started. Under it four cuts from its first tax return, for 2024. The address is the mailing address of Open Philanthropy, the charity of Facebook co-founder Dustin Moskovitz. The list of five officers has Jason Schukraft of Open Philanthropy as president and Brendan Steinhauser as chief executive. The gifts are $100,000, every dollar from the Open Philanthropy Action Fund. And what it did that year ends with: Began research on hiring a team.](CARD.png)'
if PIC!=WANT or (PIC and (RAW.split('\n')[2]!=PIC or not PIC.endswith('](CARD.png)'))): bad('the picture line')
print('\n'.join('WRONG '+f for f in F) if F else f'4 tax returns, {len(Q)} passages, {len(S)} sources, {len(FE)} gifts to FF PAC with ${s/100:,.0f}'); print('count: FAIL' if F else 'count: PASS'); sys.exit(bool(F))
