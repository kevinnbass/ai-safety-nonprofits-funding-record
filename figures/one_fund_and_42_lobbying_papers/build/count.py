"""Reads the papers in data/ again and holds this page and its tables against them.  python3 -IB build/count.py --check"""
import hashlib,html,json,re,sys
from datetime import date,datetime,timezone
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
WANT='PICTURE_LINE_HERE'
R=(O/'README.md').read_text().split('\n## Draw the card again\n')[0]; X=(O/'LIMITS.md').read_text()
SEEN={'R':bytearray(len(R)),'X':bytearray(len(X))}   # which letters of the two pages a check has looked at
def need(w,k='R',n=1):
    t=R if k=='R' else X
    if t.count(w)!=n: bad(f'{t.count(w)} times and not {n}: {w[:140]}')
    for m in re.finditer(re.escape(w),t): SEEN[k][m.start():m.end()]=b'\1'*len(w)
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
def same(n,head,want):
    if (O/n).read_text().split('\n')[0]!='\t'.join(head.split()): bad(n+': the first line')
    got=rows(n)
    if len(got)!=len(want): bad(f'{n}: {len(got)} rows and not {len(want)}')
    for i,(g,w) in enumerate(zip(got,want),1):
        if list(g.values())!=[str(v) for v in w]: bad(f'{n} row {i}: {list(g.values())} and not {w}'[:300])
def flat(t): return re.sub(r'\s+',' ',t.replace('’',"'").replace('“','"').replace('”','"').replace('\u200b','').replace('\u2060','').replace('\xa0',' ')).strip()
def data(n): return (O/'data'/n).read_text(encoding='utf-8-sig')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
MO='January February March April May June July August September October November December'.split()
day=lambda s:f'{MO[int(s[5:7])-1]} {int(s[8:10])}, {s[:4]}'
ORD='first second third fourth'.split(); NUM='no one two three four five six'.split()
# the 42 papers
P=sorted((x for n in ('client_ari_p1.json','client_ari_p2.json') for x in json.loads(data(n))['results']),key=lambda x:x['dt_posted'])
if len({x['filing_uuid'] for x in P})!=42 or {json.loads(data(f'client_ari_p{i}.json'))['count'] for i in (1,2)}!={42}: bad('42 papers')
if any(not x['client']['name'].startswith('AMERICANS FOR RESPONSIBLE INNOVATION') for x in P): bad('another client')
NAMES={'AMERICANS FOR RESPONSIBLE INNOVATION':'Americans for Responsible Innovation','KOUNTOUPES DENHAM CARR & REID, LLC':'Kountoupes Denham Carr & Reid','NAVIGATORS GLOBAL LLC (FORMERLY DC NAVIGATORS, LLC)':'Navigators Global','MINDSET ADVOCACY, LLC':'Mindset Advocacy','NEIL HILL GLOBAL STRATEGIES LLC':'Neil Hill Global Strategies'}
GR,KD,NG,MA,NH=NAMES.values()
filed=lambda x:x['dt_posted'][:10]; who=lambda x:NAMES.get(x['registrant']['name'],'?'); reg=lambda x:x['filing_type'] in ('RR','RA')
q=lambda x:(x['filing_year'],ORD.index(x['filing_period'].split('_')[0])+1); qs=lambda x:'%d Q%d'%q(x); qw=lambda t:f'{ORD[t[1]-1]} quarter of {t[0]}'
kind=lambda x:{'RR':'registration','RA':'amended registration'}.get(x['filing_type'],'quarterly report')
LINE13='Is there an entity other than the client that contributes more than $5,000 to the lobbying activities of the registrant in a quarterly period and either participates in and/or in whole or in major part supervises or controls the registrant\'s lobbying activities?'
E13='Internet Address: Name Address Principal Place of Business Street City State/Province Zip Code Country City State Country City State Country City State Country'
E25='Add the following affiliated organization(s) Internet Address: Name Address Principal Place of Business (city and state or country) Street Address City State/Province Zip Country City State Country 26. Name of each previously reported organization that is no longer affiliated with the registrant or client 1 2 3'
PR={}
for x in P:
    t=re.sub(r'<input[^>]*type="checkbox"[^>]*>',lambda m:' [X] ' if 'checked' in m[0] else ' [ ] ',data(f"prints/{x['filing_uuid']}.html"))
    t=PR[x['filing_uuid']]=flat(html.unescape(re.sub('<[^>]+>',' ',re.sub(r'<(script|style).*?</\1>','',t,flags=re.S)))); i=x['filing_uuid'][:8]
    if reg(x):
        m=re.search(r' 13\. (Is there.*?activities\?) (\[.\]) No --> .*? (\[.\]) Yes --> .*?then proceed to line 14\. (.*?) FOREIGN ENTITIES 14\.',t)
        if not m or m.groups()!=(LINE13,'[X]','[ ]',E13): bad('line 13 of '+i)
    else:
        m=re.search(r' 25\. (.*?) FOREIGN ENTITIES 27\.',t)
        if not m or m[1]!=E25: bad('line 25 of '+i)
    s=re.search(r'Date (\d+)/(\d+)/(\d{4}) ',t[t.index('Digitally Signed By:'):])
    if not s or f'{s[3]}-{int(s[1]):02d}-{int(s[2]):02d}'!=filed(x): bad('the day in print and in the register: '+i)
    if x['registrant']['name'].split()[0] not in t[re.search(r' (?:3|1)\. Registrant ',t).end():].upper()[:200] or ('LD-1' if reg(x) else 'LD-2') not in t[:20]: bad('print and register: '+i)
    for a in x['lobbying_activities']:
        if flat(a['description'] or '') not in t: bad('the subject in print and in the register: '+i)
    if x['filing_document_url']!=f"https://lda.gov/filings/public/filing/{x['filing_uuid']}/print/": bad('address of '+i)
    if re.search(r'coefficient|open phil|good ventures',t+json.dumps(x),re.I): bad('a paper names the fund: '+i)
if {p.stem for p in (O/'data/prints').iterdir()}!=set(PR): bad('the prints')
names=lambda x:int(bool(x['affiliated_organizations']))
if sum(map(names,P)): bad('a paper names somebody')
same('tables/papers.tsv','filed kind quarter filer answer_line_13 names_somebody address',[(filed(x),kind(x),qs(x),who(x),'No' if reg(x) else '',names(x),x['filing_document_url']) for x in P])
REG=[x for x in P if reg(x)]; REP=[x for x in P if not reg(x)]
# the two awards on the list, and the order
CG=rows('tables/two_grants_on_the_list.tsv'); S={s.get('source_id'):s for s in rows('sources.tsv')}
if (O/'sources.tsv').read_text().split('\n')[0]!='source_id what address day_read sha256_of_the_saved_file file_in_data'.replace(' ','\t') or list(S)!=[f'S{i}' for i in range(1,21)]: print('\n'.join('WRONG '+f for f in F+['the ids or the first line of sources.tsv'])); print('FAIL'); sys.exit(1)
A={k:v['address'] for k,v in S.items()}
same('tables/two_grants_on_the_list.tsv','award_date award_date_as_the_list_has_it title dollars subject_area address sha256_of_the_saved_list',[('2024-08-20',1724112000,'General Support',3000000,'Navigating Transformative AI',A.get('S13'),S['S13']['sha256_of_the_saved_file']),('2025-05-27',1748304000,'Biosecurity Policy',446500,'Biosecurity & Pandemic Preparedness',A.get('S14'),S['S14']['sha256_of_the_saved_file'])])
for g in CG:
    if datetime.fromtimestamp(int(g['award_date_as_the_list_has_it']),timezone.utc).date().isoformat()!=g['award_date']: bad('the day of an award')
FIRST,GRANT=[g['award_date'] for g in CG]; A1,A2=[int(g['dollars']) for g in CG]; ORDER='2025-05-05'; eo=flat(data('executive_order_14292.txt'))
if 'Executive Order 14292 of May 5, 2025' not in eo or 'Sec. 4.' not in eo: bad('the order')
gap=(date.fromisoformat(GRANT)-date.fromisoformat(ORDER)).days
yn=lambda v:'yes' if v else 'no'
same('tables/six_answers.tsv','filed filer kind answer_line_13 older_than_the_first_listed_award older_than_the_grant_of_446500 address',[(filed(x),who(x),kind(x),'No',yn(filed(x)<FIRST),yn(filed(x)<GRANT),x['filing_document_url']) for x in REG])
o1,o2=sum(filed(x)<FIRST for x in REG),sum(filed(x)<GRANT for x in REG); late=[x for x in REP if filed(x)>FIRST]
# the table by quarter
EV={(2024,3):(f"{FIRST} first award on Coefficient Giving's list",f"**{day(FIRST)}:** the first award to the group on Coefficient Giving's list, ${A1:,}"),(2025,2):(f'{ORDER} White House order; {GRANT} grant of ${A2:,}',f'**{day(ORDER)}:** a White House order on dangerous biological research. **{day(GRANT)}:** a grant of ${A2:,} for work on AI and bio risks')}
if [((int(d[:4]),(int(d[5:7])+2)//3)) for d in (FIRST,ORDER,GRANT)]!=[(2024,3),(2025,2),(2025,2)]: bad('the quarters of the events')
W=[]
for t in sorted({q(x) for x in P}):
    c=[]; v=[]
    for n in NAMES.values():
        Z=[x for x in P if q(x)==t and who(x)==n]; r=[x for x in Z if reg(x)]; k=len(Z)-len(r); c.append(f'{len(r)}+{k}')
        v.append(', '.join(['1 '+kind(x) for x in r]+([f"{k} report{'s' if k>1 else ''}"] if k else [])))
    n=sum(q(x)==t for x in P); W.append(('%d Q%d'%t,*c,n,sum(names(x) for x in P if q(x)==t),EV.get(t,('',))[0]))
    need(re.sub(' +',' ',f"| {t[0]}, {ORD[t[1]-1]} | {' | '.join(v)} | 0 of {n} | {EV.get(t,('',''))[1]} |"))
same('tables/by_quarter.tsv','quarter americans_for_responsible_innovation kountoupes_denham_carr_reid navigators_global mindset_advocacy neil_hill_global_strategies papers names_somebody the_same_quarter',W)
need(f"| **All** | {' | '.join('**%d**'%sum(who(x)==n for x in P) for n in NAMES.values())} | **0 of {len(P)}** | |")
need("| Quarter | The group itself | Kountoupes Denham Carr & Reid | Navigators Global | Mindset Advocacy | Neil Hill Global Strategies | Papers that name anybody behind the group | In the same quarter |")
# the tax returns
def xml(n): return data(n)
T=dict(g23=xml('americans_for_responsible_innovation_990_2023.xml'),g24=xml('americans_for_responsible_innovation_990_2024.xml'),g25=xml('americans_for_responsible_innovation_990_2025.xml'),f24=xml('open_philanthropy_action_fund_990_2024.xml'),f25=xml('coefficient_giving_action_fund_990_2025.xml'))
def one(t,k):
    v=re.findall(rf'<{k}>([^<]*)</{k}>',t); return v[0] if v else ''
for k,n,e,b,z in (('g23','AMERICANS FOR RESPONSIBLE INNOVATION LTD','933248564','2023-09-01','2023-12-31'),('g24','AMERICANS FOR RESPONSIBLE INNOVATION LTD','933248564','2024-01-01','2024-12-31'),('g25','AMERICANS FOR RESPONSIBLE INNOVATION LTD','933248564','2025-01-01','2025-12-31'),('f24','OPEN PHILANTHROPY ACTION FUND','812644663','2024-01-01','2024-12-31'),('f25','COEFFICIENT GIVING ACTION FUND','812644663','2025-01-01','2025-12-31')):
    h=re.search(r'<Filer>.*?</Filer>',T[k],re.S)[0]
    if (one(h,'BusinessNameLine1Txt'),one(h,'EIN'),one(T[k],'TaxPeriodBeginDt'),one(T[k],'TaxPeriodEndDt'))!=(n,e,b,z): bad('whose return: '+k)
def grants(t,e): return [(int(one(g,'CashGrantAmt')),one(g,'PurposeOfGrantTxt'),one(g,'BusinessNameLine1Txt')) for g in re.findall(r'<RecipientTable>.*?</RecipientTable>',t,re.S) if one(g,'RecipientEIN')==e]
g24,g25=grants(T['f24'],'933248564'),grants(T['f25'],'933248564')
same('tables/lines_of_the_funds_returns.tsv','year fund dollars purpose_word_for_word',[(2024,'Open Philanthropy Action Fund',*g[:2]) for g in g24]+[(2025,'Coefficient Giving Action Fund',*g[:2]) for g in g25])
G=[sum(g[0] for g in z) for z in (g24,g25)]; C,I=[[int(one(T[k],f)) for k in ('g24','g25')] for f in ('CYContributionsGrantsAmt','CYTotalRevenueAmt')]
same('tables/money.tsv','year fund_to_group gifts_to_group',[(2024,G[0],C[0]),(2025,G[1],C[1])])
G.append(sum(G)); C.append(sum(C)); I.append(sum(I)); pc=[f'{100*a/b:.1f} percent' for a,b in zip(G,C)]; inc=f'{100*G[2]/I[2]:.1f} percent'; cents=round(100*G[2]/C[2])
need("# Congress has %d lobbying registrations and quarterly reports on Brad Carson's AI group, and the fund that gave %d cents of every dollar donated to the group in 2024 and 2025 stands on none of them."%(len(P),cents))
if len(R.split('\n')[0])>232: bad('the first line is too long')
need('| The fund\'s grants to the group | '+' | '.join(f'${v:,}' for v in G)+' |'); need('| All gifts and grants to the group | '+' | '.join(f'${v:,}' for v in C)+' |'); need("| **The fund's part of the gifts** | "+' | '.join(f'**{v}**' for v in pc)+' |'); need('| All income of the group | '+' | '.join(f'${v:,}' for v in I)+' |')
need('| By the two tax returns of each year | 2024 | 2025 | Both years |')
need(f'${G[2]:,} out of ${C[2]:,} is {pc[2]}, or {cents} cents of every dollar given. Of all income it is {inc}.')
if len(g24)!=1 or len(g25)!=3 or g24[0][0]+min(g25)[0]!=A1 or A2 not in [g[0] for g in g25]: bad('the lines of the returns and the list')
need(f"The fund's return for 2024 has one line for the group: ${g24[0][0]:,}, \"{g24[0][1]}\". Its [return for 2025]({A.get('S4')}) has three:")
for g in g25: need(f'| {g[0]:,} | "{g[1]}" |')
need(f'The three lines add up to ${G[1]:,}.'); need(f"The first award on [Coefficient Giving's list]({A.get('S13')}) is ${A1:,}. That is exactly the ${g24[0][0]:,} of 2024 and the ${min(g25)[0]:,} of 2025 added up. The grant of ${A2:,} stands on [the list]({A.get('S14')}), too, under the title {CG[1]['title']}.")
people=lambda t:{one(g,'PersonNm') for g in re.findall(r'<Form990PartVIISectionAGrp>.*?</Form990PartVIISectionAGrp>',t,re.S)}
if (people(T['g24'])|people(T['g25']))&(people(T['f24'])|people(T['f25'])) or min(len(people(T[k])) for k in ('g24','g25','f24','f25'))<5: bad('an officer or director of both')
if not re.search(r'<PersonNm>BRAD CARSON</PersonNm>(?:(?!</Form990PartVIISectionAGrp>).)*<TitleTxt>[^<]*PRESIDENT',T['g25'],re.S): bad('the president')
bb=[(int(one(g,'CashGrantAmt')),one(g,'PurposeOfGrantTxt')) for g in re.findall(r'<RecipientTable>.*?</RecipientTable>',T['f25'],re.S) if one(g,'BusinessNameLine1Txt')=='BLUEPRINT BIOSECURITY ACTION']
if len(bb)!=1 or any('LOBBY' in g[1] for g in g24+g25): bad('the word lobbying')
# the subject
BIO=re.compile(r'\bbio|\bgene\b|\bgenes\b|genetic|genom|synthe|nucleic|\bdna\b|pathogen|pandemic|virus|viral|disease|vaccin|laborator',re.I)
B=[(x,a) for x in P for a in x['lobbying_activities'] if BIO.search(a['description'] or '')]
same('tables/subjects_of_biology.tsv','filed quarter filer code words address',[(filed(x),qs(x),who(x),a['general_issue_code'],flat(a['description']),x['filing_document_url']) for x,a in B])
GS='Issues related to gene synthesis and national security'; BS='Issues related to biosecurity.'
gs=[q(x) for x,a in B if who(x)==GR and a['description']==GS]; ks=[q(x) for x,a in B if who(x)==KD and BS in a['description']]
if gs!=[(2025,2),(2025,3),(2025,4),(2026,1),(2026,2)] or ks!=[(2026,1),(2026,2),(2026,3)] or {who(x) for x,a in B}!={GR,KD} or any(reg(x) for x,a in B) or min(q(x) for x,a in B)!=(2025,2): bad('the subject')
def paper(n,t,r=False): return next(x for x in P if who(x)==n and q(x)==t and reg(x)==r)
u=lambda *a:paper(*a)['filing_document_url']; n1,n9=paper(GR,(2025,2)),paper(GR,(2026,3))
need(f"The group's [report for the {qw(gs[0])}]({n1['filing_document_url']}), filed on {day(filed(n1))}, has a line that was not there before: \"{GS}\"."); need(f'The grant of ${A2:,} is from the same quarter.')
need(f'| The group itself | "{GS}" | the {qw(gs[0])} to the {qw(gs[-1])}, {NUM[len(gs)]} in a row |'); need(f'| Kountoupes Denham Carr & Reid, for the group | "{BS}" | the first, second and third quarter of 2026 |')
need(f"The line is not on the group's own [report for the {qw(q(n9))}]({n9['filing_document_url']}), filed on {day(filed(n9))}.")
need('No report for a quarter before that has a subject of biology, and neither has any registration.'); need('for words that begin with bio, genetic, genom, synthe, nucleic, pathogen, pandemic, virus, viral, disease, vaccin or laborator, and for the words gene, genes and DNA.'); need('The program looks at every line 16, and at line 12 of the registrations,')
need(f"On {day(ORDER)} the White House had put out an order, \"[Improving the Safety and Security of Biological Research]({A.get('S11')})\". Section 4(b) is on gene synthesis.")
# the sentences on the papers
need(f'The 42 papers run from {day(filed(P[0]))} to {day(filed(P[-1]))}.'); need('The four firms in the table have lobbied for the group.'); need('[the 42 papers](tables/papers.tsv)'); need('[all 42 papers in print](data/prints)'); need('[the six answers](tables/six_answers.tsv)'); need("[the two grants on Coefficient Giving's list]"); need('is the count across the 42 papers.')
need('**That can be perfectly legal.** The law asks for the name of a giver only if two things come together: the giver pays more than $5,000 a quarter for the lobbying, and it helps to plan, supervise or control that lobbying. No paper we found shows that the fund did the second.')
need('The group is Americans for Responsible Innovation. Brad Carson is its president,'); need('The fund is the Coefficient Giving Action Fund, until November 2025 the Open Philanthropy Action Fund.')
need('- **If the fund only gives, naming nobody is right.** No paper we found shows that the fund does more than give.')
need(f"- **{NUM[o1].capitalize()} of the {NUM[len(REG)]} answers are older than the first award** on Coefficient Giving's list. {NUM[o2].capitalize()} are older than the grant of ${A2:,}."); need(f'- **The White House order came {gap} days before that grant** and deals with the same subject.'); need("- **The new subject is gone** from the group's newest report."); need('About one in twenty new registrations names an organization behind the client.')
need("InfluenceWatch](%s) already had the fund's $%.1f million of 2024."%(A.get('S19'),G[0]/1e6)); need(f'## 1. The question on the registration, and {NUM[len(REG)]} answers'); need(f'On all {NUM[len(REG)]} the box "No" is ticked.'); need('Line 13 asks:'); need('There is a box for "No" and a box for "Yes".')
need(f"| Filed | Filer | Line 13 | Older than the fund's first listed award ({day(FIRST)}) | Older than the grant of ${A2:,} ({day(GRANT)}) |")
for x in REG: need(f"| {day(filed(x))} | [{who(x)}{', amended' if x['filing_type']=='RA' else ''}]({x['filing_document_url']}) | No | {yn(filed(x)<FIRST)} | {yn(filed(x)<GRANT)} |")
tw=[x for x in REP if who(x)==KD and q(x)==(2025,1)]; sec=(datetime.fromisoformat(tw[-1]['dt_posted'])-datetime.fromisoformat(tw[0]['dt_posted'])).seconds
if len(tw)!=2 or sec!=8 or tw[0] not in late or len(REP)-len({(who(x),q(x)) for x in REP})!=1: bad('the second filing')
need('Line 25 is headed:'); need('as in line 13.'); need(f'There are {len(REP)} quarterly reports, and line 25 is empty on every one. {len(late)} of the {len(REP)} were filed after {day(FIRST)}. One of the {len(late)} is a second filing for the same quarter, eight seconds after the first.')
need('says what a registration has to have:'); need('Both have to be true. Money alone is not enough.'); need('None of the 42 papers gives one. If the fund takes no part, none is needed.'); need("The papers here don't say."); need('and we found neither in public.')
for w in ('## 2. The line on the quarterly report','## 3. The money','## 4. The subject','On line 16 a report says','## 5. The law','page 2, has examples. Active is','Passive is','For a major part, page 3 speaks of','By its own words,','We found one decision of an appeals court on this rule,','of September 8, 2009.','The court let the rule stand:','We found no decision on when a grant turns into taking part.','SHA-256','The last line is `PASS`.','python3 -IB build/count.py --check','[part 1](data/client_ari_p1.json), [part 2](data/client_ari_p2.json)','an AI model made by Anthropic.',f"[2023](data/americans_for_responsible_innovation_990_2023.xml), [2024](data/americans_for_responsible_innovation_990_2024.xml) and [2025](data/americans_for_responsible_innovation_990_2025.xml), the fund's for [2024](data/open_philanthropy_action_fund_990_2024.xml) and [2025](data/coefficient_giving_action_fund_990_2025.xml)"): need(w)
need(f"[Title 2 of the United States Code, section 1603(b)(3)]({A.get('S8')})"); need(f"[official guidance]({A.get('S9')})"); need(f"[National Association of Manufacturers v. Taylor]({A.get('S10')})")
law=flat(data('us_code_title_2_section_1603.txt')); ct=data('appeals_court_2009.txt')
if not law.startswith('§1603. Registration of lobbyists') or 'NATIONAL ASSOCIATION OF MANUFACTURERS' not in ct or 'Decided September 8, 2009' not in ct or 'Affirmed.' not in ct: bad('the law or the court')
# LIMITS.md
Y=rows('tables/yardstick.tsv'); L4=Y[:4]; y=[int(r['papers']) for r in Y]; z=[int(r['name_an_organization']) for r in Y]
if [r['year'] for r in Y]!=['2022','2023','2024','2025','2026'] or {r['what_was_counted'] for r in L4}!={'registrations and amended registrations'} or Y[4]['what_was_counted']!='new registrations' or {r['where'] for r in L4}!={'a copy of the register, read up to April 2026'} or Y[4]['where']!="the register's own count, December 24, 2026": bad('the yardstick')
CR=rows('tables/contribution_reports.tsv')
if any(r['names_the_fund']!='0' or r['filed_by'] not in ('the group','one of its lobbyists') or not re.fullmatch(r'https://lda\.gov/filings/public/contribution/[0-9a-f-]{36}/print/',r['address']) or not re.fullmatch(r'20\d\d (mid-year|year-end)',r['half_year']) or not '2024-07-22'<=r['filed']<='2026-07-24' for r in CR) or len({r['address'] for r in CR})!=len(CR) or [r['filed'] for r in CR]!=sorted(r['filed'] for r in CR): bad('the contribution reports')
for h in {r['half_year'] for r in CR}:
    if sum(r['half_year']==h and r['filed_by']=='the group' for r in CR)!=1: bad('the contribution report of the group for '+h)
own=lambda t:sum(int(float(x['expenses'])) for x in REP if who(x)==GR and x['filing_year']==t); no=[x for x in REP if x['filing_type'].endswith('Y')]
if [(who(x),q(x)) for x in no]!=[(MA,(2026,3))]: bad('the report without lobbying')
if [filed(x) for x in REG[:o1]][::o1-1]!=['2024-04-17','2024-05-14'] or [filed(x) for x in REG if filed(x)>=GRANT]!=['2026-03-11']: bad('the days of the answers')
for w in ('- **Naming nobody is right if the fund only gives.** The law asks for a name only if the giver also takes part in planning, supervising or controlling the lobbying.',"- **No paper we found shows that the fund does more than give.** We don't say that it does. We found no proposal for the grant and no grant agreement in public. Such papers might say something about it, or nothing.",
f"- **{NUM[o1].capitalize()} of the {NUM[len(REG)]} answers are older than the first award.** They were filed from April 17 to May 14, 2024. The first award on Coefficient Giving's list is of {day(FIRST)}. {NUM[o2].capitalize()} of the {NUM[len(REG)]} are older than the grant of ${A2:,}. Only the one of March 11, 2026 is newer.",
f'- **The White House order came first.** It is of {day(ORDER)}, {gap} days before the grant, and one part of it is on gene synthesis.',f"- **The subject is gone from the group's newest report,** the one for the {qw(q(n9))}. A firm that works for the group still has biosecurity on its report for that quarter.",
'The website has the name Coefficient Giving, and not the name of the action fund.','- **Nobody is an officer or a director of both.** That is so by the returns of the fund and of the group for 2024 and for 2025.',f"On the same return a grant of ${bb[0][0]:,} to another group, Blueprint Biosecurity Action, is for \"[{bb[0][1]}]({A.get('S4')})\".",'say general support and policy advocacy work.',f'- **A large share of the gifts is not control.** {pc[2]} of the money does not mean {pc[2]} of the say, or any of it.',
f'Its own quarterly reports put the cost of its lobbying at ${own(2024):,} for 2024 and ${own(2025):,} for 2025. The gifts of the two years are ${C[2]:,}.',f"- **It is the same with most groups.** Of {y[4]:,} new registrations of 2026, {z[4]} name an affiliated organization, by the register's own count. That is {100*z[4]/y[4]:.1f} percent. In a copy of the register for 2022 to 2025 it is {sum(z[:4]):,} of {sum(y[:4]):,} registrations, {100*sum(z[:4])/sum(y[:4]):.1f} percent, amended ones included.",
'- **Giver and group may book a grant in different years.** Each return stands for itself. That is why the two years are added up here.',f"- **There may have been money before August 2024.** We read Coefficient Giving's lists for 2024 and 2025, and not the one for 2023. The ${max(g25)[0]:,} of 2025 is on neither list under the group's name, so the lists are not complete. The group's first return, for September 1 to December 31, 2023, has ${int(one(T['g23'],'CYContributionsGrantsAmt')):,} in gifts. The givers are not public.",
"- **The fund's own givers are not public either.** No paper was found that shows Anthropic's money in it. That is all we can say about it.",f'- **Half-yearly contribution reports are not among the {len(P)}.** They list what a lobbyist or a lobbying group gives, not what it gets. The register had {len(CR)} of them for the group and its lobbyists on December 24, 2026. None names the fund.',f'- **The register had {len(P)} papers on December 24, 2026.**',
'- **One report was filed twice.**','sent the one for the first quarter of 2025 two times, eight seconds apart. Both are among the 42.',f"the one of Mindset Advocacy for the {qw(q(no[0]))}. It is among the {len(P)}, too.",'The tax return has no date.','The court decision is of 2009, and we have not looked through all courts for others.','- **Curly quotation marks** are written as straight ones here,'): need(w,'X')
# quotations and sources
Q=rows('tables/quotations.tsv')
if (O/'tables/quotations.tsv').read_text().split('\n')[0]!='id day who where exact_words address sha256_of_the_saved_file file_in_data'.replace(' ','\t'): print('WRONG the first line of quotations.tsv\nFAIL'); sys.exit(1)
SHA={k:s['sha256_of_the_saved_file'] for k,s in S.items()}; PU={x['filing_document_url']:x for x in P}; Cb='The Secretary of the Senate and the Clerk of the House'
HOW=[('S4','2025-12-31','Coefficient Giving Action Fund')]*3+[('S8','2026-12-12','Congress')]*4+[('S9','2025-02-28',Cb)]*4+[('S10','2009-09-08','The appeals court in Washington')]*2+[('S11',ORDER,'The White House')]*2+[('S12','2026-12-23',GR)]*2
WHERE='registration, line 13|quarterly report, line 25|quarterly report, line 16|quarterly report, line 16|Schedule I, Part II|Schedule I, Part II|Schedule I, Part II, the grant to Blueprint Biosecurity Action|2 U.S.C. 1603(b)(3)|2 U.S.C. 1603(b)(3)(A)|2 U.S.C. 1603(b)(3)(B)|2 U.S.C. 1603(b), the paragraph after (7)|page 2|page 2|page 2|page 3|page 40|page 48|title|section 4(b)|Our Supporters|on its money'.split('|')
if [v['id'] for v in Q]!=[f'Q{i:02d}' for i in range(1,22)] or [v['where'] for v in Q]!=WHERE: bad('ids or places of the quotations')
for v,w in zip(Q[:4],[(GR,(2024,1),True),(GR,(2026,3)),(GR,(2025,2)),(KD,(2026,1))]):
    x=paper(*w)
    if (v['day'],v['who'],v['address'],v['file_in_data'])!=(filed(x),who(x),x['filing_document_url'],f"data/prints/{x['filing_uuid']}.html"): bad('who, when or where of '+v['id'])
for v,(s,d,w) in zip(Q[4:],HOW):
    if (v['address'],v['sha256_of_the_saved_file'],v['day'],v['who'])!=(A.get(s),SHA.get(s),d,w): bad('who, when or where of '+v['id'])
for v in Q:
    f=v['file_in_data']
    if not f: continue
    p=O/f
    if not p.exists(): bad('no file for '+v['id']); continue
    t=p.read_text(encoding='utf-8-sig')
    if v['where'].startswith('page '): t=t.split('\f')[int(v['where'][5:])-1]   # the page of the PDF
    if f.endswith('.html'):
        t=html.unescape(re.sub('<[^>]+>',' ',t))
        if sha(p)!=v['sha256_of_the_saved_file']: bad('sha256 of '+v['id'])
    if v['exact_words'] not in flat(t): bad('not in the original: '+v['id'])
if [bool(v['file_in_data']) for v in Q]!=[True]*19+[False]*2 or [v['exact_words'] for v in Q[19:]]!=['ARI is supported by organizations including Inclusive Abundance Action, Omidyar Network, and Coefficient Giving','our organization is run fully independently of our donors']: bad('the quotations of the web page')
used=set()
for k,t in (('R',R),('X',X)):
    t0=re.sub(r'\[([^\[\]]*)\]\(https:[^)\s]+\)',r'\1',t)
    for w in re.findall(r'"([^"\n]+)"',t0):
        hit=[v['id'] for v in Q if w in v['exact_words']]; used|=set(hit)
        if not hit and w not in ('No','Yes','americans for responsible innovation'): bad('a quotation that is in no table: '+w[:90])
    for w in re.findall(r'"\[?[^"\n]+"',t):
        for m in re.finditer(re.escape(w),t): SEEN[k][m.start():m.end()]=b'\1'*len(w)
if len(used)!=len(Q): bad('a quotation of the table that no page has: '+', '.join(sorted({v['id'] for v in Q}-used)))
FILES='client_ari_p1.json client_ari_p2.json open_philanthropy_action_fund_990_2024.xml coefficient_giving_action_fund_990_2025.xml americans_for_responsible_innovation_990_2024.xml americans_for_responsible_innovation_990_2025.xml americans_for_responsible_innovation_990_2023.xml - lobbying_guidance_2025.pdf appeals_court_2009.pdf executive_order_14292.txt - - - - - - - - prints/2bf31fb4-7449-43cd-8fc4-3762c4859902.html'.split()
if [s['file_in_data'] for s in S.values()]!=['' if f=='-' else 'data/'+f for f in FILES]: bad('the sources')
for k,s in S.items():
    if s['file_in_data'] and (not (O/s['file_in_data']).exists() or sha(O/s['file_in_data'])!=SHA[k]): bad('sha256 of '+k)
    if not re.fullmatch('[0-9a-f]{64}',SHA[k]) or not re.fullmatch(r'https://\S+',s['address']) or s['day_read'] not in ('2026-12-23','2026-12-24'): bad('source '+k)
if sorted(p.name for p in (O/'data').iterdir())!=sorted([f for f in FILES if f!='-' and '/' not in f]+['prints','us_code_title_2_section_1603.txt','lobbying_guidance_2025.txt','appeals_court_2009.txt']): bad('the files in data')
# the form of the page
card=(O/'CARD.png').exists(); three=(R.split('\n')+['']*3)[:4]
if three[1] or three[3] or not (three[2]==WANT or card and re.fullmatch(r'!\[[^\]\n]+\]\(CARD\.png\)',three[2])): bad('the picture line')
if len(re.findall(r'^(?:!\[|PICTURE_LINE_HERE)',R,re.M))!=1: bad('one picture line')
LI=set(A.values())|set(PU)
for k,t in (('R',R),('X',X)):
    for m in re.findall(r'\]\(([^)\s]+(?:\([^)]*\))?[^)\s]*)\)',t):
        if m.startswith('https:'):
            if m not in LI: bad('an address that is in no table: '+m)
        elif m!='CARD.png' and not (O/m).exists(): bad('a link to nothing: '+m)
    # no number may stand on a page that nothing above has looked at
    t0=re.sub(r'\]\([^)\s]+\)|^PICTURE_LINE_HERE$|^!\[.*$',lambda m:' '*len(m[0]),t,flags=re.M)
    for m in re.finditer(r'\d+(?:[.,]\d+)*|\b(?:two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|twice|half)\b',t0,re.I):
        if not all(SEEN[k][m.start():m.end()]): bad('a number that nobody checked: '+t[max(0,m.start()-40):m.end()+30].replace('\n',' '))
for p in sorted(O.rglob('*')):
    f=p.relative_to(O).as_posix()
    if p.is_file() and p.suffix not in ('.png','.pdf','.ttf','.otf','.woff2') and re.search('/(home|mnt|tmp)/',p.read_text(encoding='utf-8',errors='replace')): bad('a path of a computer in '+f)
if (O/'SHA256SUMS').exists():                                   # the finished folder has MANIFEST.sha256 in its place
    SUM=dict(reversed(l.split('  ',1)) for l in (O/'SHA256SUMS').read_text().splitlines()); have={p.relative_to(O).as_posix() for p in O.rglob('*') if p.is_file()}-{'SHA256SUMS'}
    if set(SUM)!=have: bad('SHA256SUMS and the files: '+', '.join(sorted(set(SUM)^have)))
    for f in have&set(SUM):
        if sha(O/f)!=SUM[f]: bad('SHA256SUMS: '+f)
print('\n'.join('WRONG '+f for f in F) if F else f'{len(P)} papers, {len(REG)} registrations and {len(REP)} reports, {len(late)} reports after {FIRST}, 0 name anybody, ${G[2]:,} of ${C[2]:,} is {pc[2]}, {len(Q)} quotations, {len(S)} sources'); print('FAIL' if F else 'PASS'); sys.exit(bool(F))
