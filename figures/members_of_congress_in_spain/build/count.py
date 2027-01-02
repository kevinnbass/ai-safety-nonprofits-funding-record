"""Holds this page against its own tables and data.
python3 -IB build/count.py --check            recomputes every number and every line of README.md and LIMITS.md
python3 -IB build/count.py --papers FOLDER    the same, and looks for every quotation in your own copies of the papers in FOLDER
                                              (it knows a paper by its SHA-256; for PDF files it needs the program pdftotext)
python3 -IB build/count.py --write            writes README.md and LIMITS.md anew from the tables
The text of the two files stands below with holes in it. The holes are filled from tables/ and data/."""
import hashlib,html,re,subprocess,sys
from collections import Counter
from datetime import date
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
WANT='PICTURE_LINE_HERE'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); L=[r for r in L if len(r)==len(L[0])]
    return [dict(zip(L[0],r)) for r in L[1:]]
S={s['source_id']:s for s in rows('sources.tsv')}; Q={z['id']:z for z in rows('tables/quotations.tsv')}; T=rows('tables/travelers.tsv'); P=rows('tables/program.tsv'); G=rows('tables/filings.tsv'); D=rows('tables/days.tsv'); M=rows('tables/grants.tsv')
MO='January February March April May June July August September October November December'.split()
def day(s): y,m,d=map(int,s.split('-')); return f'{MO[m-1]} {d}, {y}'
if list(S)!=[f'S{i}' for i in range(1,21)] or list(Q)!=[f'Q{i}' for i in range(1,29)] or not T or not G: print('WRONG the ids in sources.tsv or quotations.tsv'); print('FAIL'); sys.exit(1)
W='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split(); w=lambda n:W[n] if n<len(W) else str(n); C=lambda n:w(n).capitalize()
usd=lambda n:f'${n:,}'
def table(h,R): return '\n'.join('| '+' | '.join(map(str,r))+' |' for r in [h,['---']*len(h),*R])
def fill():
    """All numbers come from here."""
    H=[t for t in T if t['chamber']=='House']; Z=[t for t in T if t['chamber']=='Senate']; n=lambda t,k:int(t[k]) if t[k] else 0
    for t in H:
        for who in ('member','companion'):
            if t[who+'_other'] and t[who+'_other']!='287': bad('conference services: '+t['name'])
            if sum(n(t,f'{who}_{k}') for k in ('transport','lodging','meals','other'))!=n(t,who+'_dollars'): bad(f"sum of the {who}: {t['name']}")
        if n(t,'member_dollars')+n(t,'companion_dollars')!=n(t,'together'): bad('together: '+t['name'])
        if (t['companion']=='none')!=(n(t,'companion_dollars')==0) or t['companion'] not in ('spouse','child','none'): bad('companion: '+t['name'])
    if [t['name'] for t in H]!=[t['name'] for t in sorted(H,key=lambda t:-n(t,'together'))]: bad('the order of the travelers')
    if any(v for t in Z for k,v in t.items() if 'dollars' in k or k in ('together','filing')) or any((t['address'],t['sha256'])!=(S['S4']['address'],S['S4']['sha256']) for t in Z): bad('the three senators')
    if {(t['filing'],t['name'],t['address'],t['sha256']) for t in H}!={(g['filing'],g['member'],g['address'],g['sha256']) for g in G} or len(G)!=len(H): bad('travelers.tsv and filings.tsv differ')
    for g in G:
        if g['filing'] not in g['address']: bad('address of '+g['filing'])
    for s,f in (('S1','500031250'),('S2','500031286'),('S3','500031258')):
        g=next((g for g in G if g['filing']==f),None)
        if not g or (g['address'],g['sha256'],g['pages'])!=(S[s]['address'],S[s]['sha256'],S[s]['pages']): bad('source '+s+' and filings.tsv differ')
    for s,z in S.items():
        if z['file_in_data'] and sha(O/z['file_in_data'])!=z['sha256']: bad('sha256 of '+s)
        if not re.fullmatch('[0-9a-f]{64}',z['sha256']) or not z['address'].startswith('https://') or not re.fullmatch(r'2026-1[12]-\d\d',z['day_read']): bad('source '+s)
    if sorted(p.name for p in (O/'data').iterdir())!=sorted(z['file_in_data'][5:] for z in S.values() if z['file_in_data']): bad('the files in data')
    for k,z in Q.items():
        s=S.get(z['source_id'])
        if not s or (z['address'],z['sha256'])!=(s['address'],s['sha256']): bad('address or sha256 of '+k); continue
        if s['file_in_data'] and z['words'] not in html.unescape((O/s['file_in_data']).read_text()): bad(f'{k} is not in {s["file_in_data"]}')
        if s['pages'] and not 1<=int(z['page'])<=int(s['pages']): bad('page of '+k)
    # the two tax returns
    X=[]
    for f in ('S5','S6'):
        x=(O/S[f]['file_in_data']).read_text(); g=lambda k:html.unescape(re.search(f'<{k}>([^<]*)',x)[1])
        r=re.findall(r'<RecipientTable>.*?</RecipientTable>',x,re.S)
        if len(r)!=1 or 'THE ASPEN INSTITUTE' not in r[0] or 'CENTER FOR RESPONSIBLE INNOVATION' not in x: bad('grants in '+f)
        X.append([g('TaxPeriodEndDt')[:4],g('CashGrantAmt'),g('PurposeOfGrantTxt'),g('CYTotalExpensesAmt'),re.search(r'<PersonNm>BRAD CARSON</PersonNm>\s*<TitleTxt>([^<]*)',x)[1].replace('&amp;','&'),f])
    if [list(m.values()) for m in M]!=X: bad('tables/grants.tsv and the tax returns differ')
    # the program
    clean=lambda s:re.sub(r' \(.*','',s); sp=[[clean(x) for x in p['speakers'].split('; ')] if p['speakers'] else [] for p in P]
    talk=[x for p,s in zip(P,sp) if p['kind']!='visit' for x in s if x!='Charlie Dent']; every=set(talk)
    org={}
    for p in P:
        for x in p['speakers'].split('; '):
            if ' (' in x: org.setdefault(clean(x),set()).add(x[x.index(' (')+2:-1])
    if any(len(v)>1 for v in org.values()): bad('one speaker with two organizations')
    of=lambda o:sorted(x for x in every if o in org.get(x,())); dd=lambda p:f"{date.fromisoformat(p['day']):%A}, {day(p['day'])[:-6]}"
    def places(who): return '\n'.join(f"{i}. {dd(p)}, {p['time']}: {p['title']}"+(', alone' if len(s)==1 else ', with '+' and '.join([', '.join(o[:-1]),o[-1]] if len(o:=[x for x in s if x!=who])>1 else o))+f". Page {p['page']}." for i,(p,s) in enumerate(((p,s) for p,s in zip(P,sp) if who in s),1))
    if [p['title'] for p,s in zip(P,sp) if s==['Jack Clark']]!=['Software Singularity'] or not (P[-2]['title'].startswith('Final Reflections') and sp[-2]==['Brad Carson','Sébastien Krier']): bad('the program')
    gap=lambda a,b:(date.fromisoformat(b)-date.fromisoformat(a)).days; dt=lambda k:Q[k]['day']
    c=Counter(t['companion'] for t in H); sg=Counter(g['sponsor_form_signed'] for g in G); pr=Counter(g['program_in_it'] for g in G)
    nopr=[g['member'] for g in G if g['program_in_it']=='none']; old=[g['member'] for g in G if g['program_in_it']=='older draft']; nol=[g['member'] for g in G if g['approval_letter']=='no']
    late=[g['member'] for g in G if g['sponsor_form_signed']>'2025-05-26']
    com={'spouse':'spouse','child':'child, 18 or older','none':'nobody'}; own=lambda t:t['own_days'] or 'left blank'
    A=lambda s,x:f"[{x}]({S[s]['address']})"
    v=dict(all=len(T),house=len(H),HOUSE=C(len(H)),sen=w(len(Z)),SEN=C(len(Z)),brought=c['spouse']+c['child']+sum(t['companion']=='spouse' for t in Z),spouses=c['spouse'],kids=w(c['child']),comp=c['spouse']+c['child'],alone=' and '.join(t['name'] for t in H if t['companion']=='none'),kidsof=' and '.join(t['name'] for t in H if t['companion']=='child'),
      people=len(H)+c['spouse']+c['child'],m=usd(sum(n(t,'member_dollars') for t in H)),k=usd(sum(n(t,'companion_dollars') for t in H)),tot=usd(sum(n(t,'together') for t in H)),
      owndays=sum(n(t,'own_days')>0 for t in H),blank=w(sum(t['own_days']=='' for t in H)),names=sum(t['member_names_the_charity']=='yes' for t in H),names2=sum(t['member_names_the_charity']=='no' for t in H),pages=sum(int(g['pages']) for g in G),
      finding=table(['Member','Party and state','Who came along','For the member','For the companion','Together','Days at own cost','Payer on the member\'s own form','Filing'],[[t['name'],t['party']+', '+t['state'],com[t['companion']],usd(n(t,'member_dollars')),usd(n(t,'companion_dollars')) if n(t,'companion_dollars') else '',usd(n(t,'together')),own(t),'Aspen and the charity' if t['member_names_the_charity']=='yes' else 'Aspen',f"[{t['filing']}]({t['address']})"] for t in H]+[['**All '+str(len(H))+'**','','','**'+usd(sum(n(t,'member_dollars') for t in H))+'**','**'+usd(sum(n(t,'companion_dollars') for t in H))+'**','**'+usd(sum(n(t,'together') for t in H))+'**','','','']]),
      senators=', '.join(t['name'] for t in Z[:-1])+' and '+Z[-1]['name'],senstates='; '.join(f"{t['name']}, {t['party']}, {t['state']}" for t in Z),
      program=table(['Day','Time','Session','Speakers','Page'],[[dd(p),p['time'],(p['kind']+': ' if p['kind']!='talk' else '')+p['title'],p['speakers'],p['page']] for p in P]),clark=places('Jack Clark'),carson=places('Brad Carson'),nclark=w(sum('Jack Clark' in s for s in sp)),ncarson=w(sum('Brad Carson' in s for s in sp)),
      nsp=len(every),gdm=w(len(of('Google DeepMind'))),gdmn=' and '.join(of('Google DeepMind')),pal=w(len(of('Palantir Technologies'))),paln=' and '.join(of('Palantir Technologies')),ant=w(len(of('Anthropic'))),asp=w(len(of('Aspen Digital'))),aspn=' and '.join(of('Aspen Digital')),
      g1=usd(int(M[0]['dollars'])),p1=M[0]['purpose_as_printed'],g2=usd(int(M[1]['dollars'])),p2=M[1]['purpose_as_printed'],y1=M[0]['year'],y2=M[1]['year'],
      same=pr['the same'],older=old[0] if len(old)==1 else '?',noprog=nopr[0] if len(nopr)==1 else '?',letters=sum(g['approval_letter']=='yes' for g in G),noletter=nol[0] if len(nol)==1 else '?',
      apr=sg['2025-04-10'],may=w(sg['2025-05-13']),june=w(sg['2025-06-12']),late=', '.join(late[:-1])+' and '+late[-1],
      six=w(gap(dt('Q16'),dt('Q6'))),forty=gap(dt('Q6'),dt('Q21')),months=(date.fromisoformat(dt('Q6')).year-date.fromisoformat(dt('Q24')).year)*12+5-10,
      days='\n'.join(f"- **{d['when']}:** {d['what']} {A(d['source_id'],'Source')}." for d in D),nq=len(Q),
      jo=next((t for t in H if t['name']=='Jay Obernolte'),{}).get('name','?'))
    if [d['day'] for d in D]!=sorted(d['day'] for d in D) or any(day(d['day']) not in d['when'] and d['when']!='June 2025' and not (d['day']=='2025-05-26' and d['when']=='May 26 to 31, 2025') for d in D): bad('the line of days')
    if len({p['day'] for p in P})!=4 or any(not 11<=int(p['page'])<=18 for p in P): bad('days or pages of the program')
    class V(dict):
        def __missing__(s,k):
            if k[:2]=='b_': return '> '+Q[k[2:]]['words']
            if k[:2]=='q_': return '"'+Q[k[2:]]['words']+'"'
            if k[:2]=='a_': return S[k[2:]]['address']
            if k[:2]=='d_': return day(Q[k[2:]]['day'])
            if k[:2]=='p_': return Q[k[2:]]['page']
            raise KeyError(k)
    return V(v)
README='''# {all} members of Congress went to Spain in May 2025 for a program on AI. Brad Carson's charity helped to pay, a co-founder of Anthropic had the hour before dinner, and Brad Carson summed up the week.

{picture}

The Aspen Institute ran the program in Málaga and Seville from May 26 to 31, 2025. {house} of the {all} members are from the House and {sen} are senators. The {house} from the House filed travel forms. By those forms, transport, hotels, meals and conference services for them and their {comp} companions came to {tot}. Aspen named one more payer to the House, the Center for Responsible Innovation. That is a charity, and Brad Carson is its president. The program gave one evening hour to Jack Clark of Anthropic alone, and the last session to Brad Carson and Sébastien Krier of Google DeepMind.

**{all} and {house}:** [Aspen's report]({a_S4}), printed page 11, lists {all} members. The {sen} senators are {senators}, each with a spouse. The sums, the forms and business class on this page are about the {house} from the House only.

{finding}

Highest sum first. The sums are those on Aspen's form after the trip, page 2 of each filing. A companion is a spouse or a grown child. We give no companion's name.

- **The tables:** [the travelers with every part of the sum](tables/travelers.tsv), [the program](tables/program.tsv), [the {house} filings](tables/filings.tsv), [the two grants](tables/grants.tsv), [the line of days](tables/days.tsv), [all {nq} quotations](tables/quotations.tsv).
- **The papers in this folder:** [the charity's tax return for {y1}](data/cri_990_2024.xml) and [for {y2}](data/cri_990_2025.xml). The {house} filings are not copied here, because they have the names of the companions. They are public at the Clerk of the House, and every row above has the link.
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What speaks against the post, and what this page does not show:** [LIMITS.md](LIMITS.md).

## What is not new here

- The [Daily Herald]({a_S17}) wrote on September 5, 2026 about the part of Bill Foster in this trip, with the name of the Center for Responsible Innovation.
- [LegiStorm]({a_S18}), a service that lists such trips, has the sum of Darrell Issa.
- [Dirty Congress]({a_S19}) lists filings for this trip, with both payers.

## Who came along

{brought} of the {all} members brought somebody. For the House it is {spouses} spouses and {kids} children of 18 or older, with {kidsof}. {alone} came alone by their forms after the trip. For the {sen} senators it is a spouse each, by Aspen's list.

The {tot} are {m} for the {house} members and {k} for the {comp} companions. {OWN} members added days at their own cost. {blank} left that field blank.

Business class stands in box 13b of the sponsor's form in all {house} filings. [The invitation]({a_S2}), page {p_Q5}, says it, too:

{b_Q5}

## Who paid

Aspen's form of {d_Q1} has a box 3c, on [page {p_Q1} of the filing of Rick Larsen]({a_S2}). It is ticked:

{b_Q1}

The name behind it is {q_Q2}. An appendix by Aspen, page {p_Q3} of the same filing, says what the charity did:

{b_Q3}

The charity's own form, signed by Brad Carson on {d_Q4}, is on [page {p_Q4} of the filing of Ted Lieu]({a_S1}). It ticks this:

{b_Q4}

After the trip, {names} of the {house} members named the charity as a payer on their own form. {NAMES2} named only Aspen.

By its tax returns the charity gave the Aspen Institute {g1} in {y1}, with the purpose "{p1}", and {g2} in {y2}, with the purpose "{p2}". The forms don't say how much of this trip the charity paid.

Brad Carson is also the president of [Public First Action]({a_S14}), by its tax return for 2025. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. That was after the trip. Public First Action and the charity are two organizations. The announcements: [February 12]({a_S12}), {q_Q25}, and [July 21]({a_S13}), {q_Q26}.

In Aspen's report, printed page 13, Brad Carson stands among the foundation representatives with a third organization: {q_Q27}.

## The closed door

The invitation, [page {p_Q7} of the filing of Rick Larsen]({a_S2}):

{b_Q7}

## The program

All sessions, meals with a program and visits, from [the program in the filing of Ted Lieu]({a_S1}), pages 11 to 18. Breakfasts, breaks and the bus are left out. Charlie Dent of the Aspen Institute led the discussions.

{program}

The program that Aspen printed in its report after the trip has one more session, on Friday from 11:10 to 11:50 AM: Chris Krebs, a former head of the federal cyber security agency, on information manipulation by hostile states.

**Jack Clark stands in it at {nclark} places:**

{clark}

**Brad Carson stands in it at {ncarson} places:**

{carson}

What the program says on the evening of {d_Q6}, page {p_Q6}:

{b_Q6}

What it says on the last session, {d_Q8}, page {p_Q8}:

{b_Q8}

## What Aspen's report says about that subject

[The report]({a_S4}) of June 2025 has a part called "Agentic AI and the Challenge of Self-Improving Systems", printed pages 21 and 22. It says:

{b_Q9}

{b_Q10}

{b_Q11}

And on rules:

{b_Q12}

The story of the blackmail comes again in the part on the cyber session, which the program has on Thursday from 8 to 10 AM. Printed page 24:

{b_Q13}

The report gives no names for any of this. It says "A Scholar", "One case study", "Some" and "One Scholar".

Behind it stands a "Policy action memorandum for members of Congress". One of its points, printed page 33:

{b_Q14}

A footnote on printed page 31 says what these points are:

{b_Q15}

## The test that Anthropic had published {six} days earlier

Anthropic brought out Claude 4 on [{d_Q16}]({a_S8}). [The system card of that day]({a_S7}) has a section 4.1.1.2, "Opportunistic blackmail", page {p_Q16}:

{b_Q16}

## Jack Clark's essay in the report

The report prints an essay by Jack Clark, "What if we're right about AI timelines? What if we're wrong?", printed pages 53 and 54. It was first printed on {d_Q17} in [Import AI 405]({a_S9}). Before a list of examples it says:

{b_Q17}

One of the examples, whole:

{b_Q18}

## What Anthropic asked for, before and after the trip

[{d_Q24}]({a_S11}), "The case for targeted regulation", {months} months before the trip:

{b_Q24}

[{d_Q21}]({a_S10}), "The need for transparency in Frontier AI", {forty} days after the evening in Málaga:

{b_Q21}

The same paper says that others did much of this already. The sentence is about the safety framework, not about the system card:

{b_Q22}

## The line of days

{days}

One thing after another is no proof that one led to the other.

## Check it

```sh
python3 -IB build/count.py --check
```

It fills every number and every line of this page from the tables and the two tax returns again. The last line is `PASS`. If you have your own copies of the papers, `python3 -IB build/count.py --papers FOLDER` looks for every quotation in them.

## Who read it

The forms are pictures. Two readers, both of them Claude, an AI model made by Anthropic, took the sums from the page images, without seeing each other's table, and agreed in every sum. A third pass, by Claude, too, held the {house} pages with the sums against the table. A co-founder of Anthropic stands on this page, so please open a few of the forms yourself. The sums are always on page 2.
'''
LIMITS='''# What speaks against the post, and what this page does not show

- **The trip was approved in advance.** The House ethics committee wrote to the members on {d_Q23}. {letters} of the {house} filings carry such a letter. It says that the committee {q_Q23} the trip, and it names both payers. The filing of {noletter} has no letter in it. That says nothing about whether there was one.
- **It is legal.** House Rule 25 covers trips that private groups pay for. The members filed their forms, and all we know about the money of this trip comes from those public forms.
- **The Aspen Institute says that it ran the program and chose the guests.** From its appendix: {q_Q28} AICP is the Aspen Institute Congressional Program. The appendix also says that the charity had no part in organizing it.
- **Anthropic was one voice of many.** The program names {nsp} speakers besides Charlie Dent, who led the discussions. {ANT} is from Anthropic, {gdm} are from Google DeepMind ({gdmn}), {pal} is from Palantir ({paln}) and {asp} is from Aspen itself ({aspn}). Google guided a visit to its cyber security center. Aspen's list of foundation representatives has a manager of Amazon, too.
- **No paper shows that Anthropic paid** for the trip or for Jack Clark's part in it. Its two announcements for Public First Action came after the trip.
- **Anthropic had asked for published safety tests before the trip,** on {d_Q24}. So the idea in its plan of {d_Q21} was not new after the trip.
- **We show no cause** between the trip and any bill, plan or vote. {jo} brought in [the FRONTIER Act]({a_S15}) on July 23, 2026, 14 months later. {jo} had brought in two other AI bills [before the trip]({a_S20}), on March 26 and May 15, 2025. The link goes to the first of the two.
- **Brad Carson's lobbying group spoke against a draft by {jo}.** Brad Carson, for Americans for Responsible Innovation, in [Roll Call of {d_Q20}]({a_S16}): {q_Q20}
- **Aspen's report names nobody** for the story of the blackmail, for the live demos or for the recommendation. It does not say that Jack Clark told the story, and it does not say that members of Congress made the recommendation. "Some" can be members, scholars or both.
- **The report does not say that the AI in the story was Claude.** We don't say it either. We only show that Anthropic had published a test like it {six} days before.
- **The report's own account has the other side, too.** The recommendation itself wants to keep an accident from bringing overregulation. The policy memorandum has many points, and Aspen says that they are no position of its own.
- **The essay warns against the very thing it describes.** It calls such actions likely 'regretful actions' if the bets on time are wrong, and it says how it can go bad. The whole passage stands on the page.
- **The essay was not written for the trip.** It was first printed two months before.
- **A second essay by Jack Clark in the same report is skeptical of alarm.** It is from {d_Q19}, printed page 55: {q_Q19}
- **Other companies had safety frameworks and published them, too.** Anthropic's plan names Google DeepMind, OpenAI and Microsoft.
- **The program is a plan.** It is no proof of who spoke, or of what was said. {same} of the {house} filings have the same program. The filing of {older} has [an older draft]({a_S3}) without the evening talk by Jack Clark, and with Owen Larter as a third speaker in the last session. The filing of {noprog} has no program in it. Aspen printed the program with the evening talk in its report after the trip.
- **Brad Carson did not have the last session alone.** Sébastien Krier of Google DeepMind stands beside Brad Carson in it.
- **"The hour before dinner" is one evening.** On the other two evenings with a talk before dinner, two or three people stand in the program. In the program printed after the trip, Chris Krebs has 40 minutes alone, too, on a morning. Mark Dybul is the only speaker at a lunch.
- **Lobbyists were kept out, too.** The invitation says so in the same sentence that keeps the media out.
- **The sum is for {people} people,** the {house} members from the House and their {comp} companions. It is not the cost of the conference. It has $287 a person for meeting space and conference services. What the staff and the speakers cost, no paper here says.
- **How much of it the charity paid is not known.** One grant by the charity to Aspen has the purpose "{p1}". The other names an AI policy conference, and not this one by name.
- **{OWN} members paid for days that they added.** The sum above does not have those days in it, by the forms.
- **Business class** stands on the sponsor's form for the approval, not on the forms after the trip, which print no class. {apr} copies of that form are signed April 10, 2025 and {may} are signed May 13. In {june} filings ({late}) the copy is signed June 12, 2025, after the trip.
- **The third card shows an offer.** It doesn't show who flew in business class. The ethics committee's letter to Darrell Issa, [page 7 of that filing](https://disclosures-clerk.house.gov/gtimages/MT/2025/500031267.pdf), says: "We note that you will not be accepting outbound transportation from the sponsor".
- **Transportation is one sum for each person.** The forms after the trip don't split it into flights and other travel. So the second card says transportation, and not airfare.
- **The $0 for the relatives' lodging** is what the forms have. They enter the lodging under the member alone.
- **The card by home state doesn't say that one state's relatives cost more each.** A bar grows with the number of members. The five relatives with members from California cost $7,557 each on average, and all 17 cost $7,811 each.
- **Sara Jacobs, John Joyce and the three senators aren't on the card by home state.** Jacobs and Joyce came alone by their forms after the trip. For the senators' spouses this page has no sum.
- **What the trips of the {sen} senators cost, and how they flew,** would stand in filings of the Senate and isn't on this page. Aspen's list gives their names and the word spouse.
- **Aspen's form after the trip names only Aspen as a payer,** in all {house} filings. The charity stands on the form for the approval, on the letters of the committee and on {names} of the members' own forms.
- **John Joyce:** a relative was named before the trip. The form after the trip says that nobody came along, and it has no sum for a companion.
- **Two names in the program are spelled two ways.** We write Jaime Sevilla and Kayla Blomquist throughout.
- **We leave out names of companions, telephone numbers and e-mail addresses.** They stand in the public filings.
- **Curly quotation marks** and a few odd spaces of the papers are written plainly here.
'''
def build(pic):
    v=fill(); v['picture']=pic; v['ANT']=v['ant'].capitalize()
    v['blank']=v['blank'].capitalize(); v['OWN']=C(v['owndays']); v['NAMES2']=C(v['names2'])
    return README.format_map(v),LIMITS.format_map(v)
def papers(folder):
    have={sha(p):p for p in Path(folder).rglob('*') if p.is_file()}; sq=lambda t:re.sub(r'[\s\-\u200b]','',html.unescape(t).translate(str.maketrans('“”’‘—–','""\'\'--')))
    ok=no=eye=0
    for k,z in Q.items():
        p=have.get(z['sha256'])
        if not p: no+=1; continue
        if z['how_read']=='picture': eye+=1; print(f"{k}: a picture, please look at page {z['page']} of {p.name}"); continue
        if p.read_bytes()[:4]==b'%PDF':
            a=z['page']; t=subprocess.run(['pdftotext','-f',a,'-l',a,str(p),'-'],capture_output=True,text=True).stdout
        else: t=re.sub(r'<[^>]+>','',re.sub(r'<(script|style)[^>]*>.*?</\1>',' ',p.read_text(errors='replace'),flags=re.S))
        if sq(z['words']) in sq(t): ok+=1
        else: bad(f'{k} is not in {p.name}')
    print(f'{ok} quotations found again, {eye} to look at, {no} without a copy of the paper')
def more():
    """the second, the third and the fourth card: their sums, added up from the travelers again, and the lines of README.md about them"""
    t=(O/'README.md').read_text(); H=[r for r in T if r['chamber']=='House']; K=('transport','lodging','meals','other'); m=lambda x:f'${x:,}'
    V={(w,k):sum(int(r[f'{w}_{k}'] or 0) for r in H) for w in ('member','companion') for k in K}; n={'member':len(H),'companion':sum(r['companion']!='none' for r in H)}; W={'member':'members','companion':'relatives'}
    if [(r['who'],r['people'],r['kind'],r['dollars']) for r in rows('tables/by_kind.tsv')]!=[(W[w],str(n[w]),k,str(x)) for (w,k),x in V.items()]: bad('tables/by_kind.tsv and the travelers')
    I=rows('tables/invitations.tsv'); yes=[r for r in I if r['invitation_with_the_line_on_expenses']=='yes']
    if [(r['filing'],r['address']) for r in I]!=[(r['filing'],r['address']) for r in H] or any(r['page']=='' for r in yes): bad('tables/invitations.tsv and the travelers')
    f=V['companion','transport']; r=sum(V['companion',k] for k in K); a=sum(V.values()); each=[int(x['companion_transport']) for x in H if x['companion_transport']]
    for l in [f'**The second card: what the {m(a)} paid for**',f"Of the {m(r)} for the relatives, {m(f)} was transportation. That is {f/r*100:.0f} percent, and {m(round(f/n['companion']))} each on average, from {m(min(each))} to {m(max(each))}.",f'| **Together** | **{m(a-r)}** | **{m(r)}** |',
              *(f"| {x} | {m(V['member',k])} | {m(V['companion',k])} |" for x,k in zip(('Transportation','Lodging','Meals','Meeting space, AV, conference services'),K))]:
        if l not in t.split('\n'): bad('README.md lacks: '+l)
    if f'{len(yes)} of the {len(H)} House filings have an invitation with this sentence' not in t: bad('README.md: the number of invitations')
    Y={}
    for x in H:
        if x['companion']!='none': Y.setdefault(x['state'],[]).append(x)
    c=lambda v,k:sum(int(x['companion_'+k]) for x in v); Y=sorted(Y.items(),key=lambda x:-c(x[1],'dollars')); who=[x for _,v in Y for x in v]; ca=dict(Y)['California']
    if [list(x.values()) for x in rows('tables/relatives_by_state.tsv')]!=[[s,', '.join(x['name'] for x in v),str(len(v)),*(str(c(v,k)) for k in (*K,'dollars'))] for s,v in Y]: bad('tables/relatives_by_state.tsv and the travelers')
    top=t.split('## The card with the post, Dec. 30, 2026')[0]; alt=(O/'ALT__v4.txt').read_text().rstrip('\n'); kin=[x['companion'] for x in who]
    for l in [f'the relatives alone cost {m(r)}',f'took {len(H)} members of the House',f"{len(who)} of them brought a spouse or a grown child: {kin.count('spouse')} spouses and {globals()['w'](kin.count('child'))} children of 18 or older",f'The relatives alone cost {m(r)}.',f"{m(f)} of the {m(r)} is transportation",f"{globals()['w'](len(ca))} of the {len(who)} members are from there",f"the {globals()['w'](len(Y))} bars as a table",f'![{alt}](CARD__v4.png)']:
        if l not in top: bad('README.md, the card by home state, lacks: '+l)
    for l in [f"{len(who)} House members' relatives cost {m(r)}",*(f"{s} ({', '.join(x['name'].split()[-1] for x in v)}) {m(c(v,'dollars'))}" for s,v in Y)]:
        if l not in alt: bad('ALT__v4.txt lacks: '+l)
    if f"cost {m(round(c(ca,'dollars')/len(ca)))} each on average, and all {len(who)} cost {m(round(r/len(who)))} each" not in (O/'LIMITS.md').read_text(): bad('LIMITS.md: the averages of the card by home state')
    for l in re.findall(r'\]\(((?!https:)[^)]+)\)',t):
        if l[0]!='#' and not (O/l).exists(): bad('a link to nothing: '+l)
def main():
    a=sys.argv[1:]; R=(O/'README.md').read_text() if (O/'README.md').exists() else '\n\n'+WANT
    R=re.sub(r'(?s)## The card with the post, .*?\nThe earlier card of this page stays below as `CARD\.png`\.\n\n','',R,count=1)   # the block of the later card has its own table and program in card_dec30
    pic=R.split('\n')[2] if R.count('\n')>2 else ''
    if not (pic==WANT or (O/'CARD.png').exists() and re.fullmatch(r'!\[[^\]\n]+\]\(CARD\.png\)',pic)): bad('the picture line'); pic=WANT
    r,x=build(pic)
    if '--write' in a: (O/'README.md').write_text(r); (O/'LIMITS.md').write_text(x); print('written'); return
    R=R.split('\n## Draw the card again\n')[0].rstrip('\n')+'\n'                 # the finished folder has one more section
    for n,g,s in (('README.md',R,r),('LIMITS.md',(O/'LIMITS.md').read_text(),x)):
        g,s=g.split('\n'),s.split('\n')
        if len(g)!=len(s): bad(f'{n}: {len(g)} lines and not {len(s)}')
        for i,(p,q) in enumerate(zip(g,s),1):
            if p!=q: bad(f'{n} line {i}: {p[:120]!r} and not {q[:120]!r}')
        for l in g:
            if l.startswith('> ') and l[2:] not in [z['words'] for z in Q.values()]: bad(f'{n}: a passage that is in no table: {l[:80]}')
        for m in re.findall(r'\]\(((?!https:)[^)]+)\)','\n'.join(g)):
            if m!='CARD.png' and not (O/m).exists(): bad('a link to nothing: '+m)
    used=set(re.findall(r'\{[bq]_(Q\d+)\}',README+LIMITS))
    if set(Q)!=used: bad('quotations that stand in no text: '+', '.join(sorted(set(Q)^used)))
    if (O/'SHA256SUMS').exists():                                  # the finished folder has MANIFEST.sha256 in its place
        SUM=dict(reversed(l.split('  ',1)) for l in (O/'SHA256SUMS').read_text().splitlines()); have={p.relative_to(O).as_posix() for p in O.rglob('*') if p.is_file()}-{'SHA256SUMS'}
        if set(SUM)!=have: bad('SHA256SUMS and the files: '+', '.join(sorted(set(SUM)^have)))
        for f in have&set(SUM):
            if sha(O/f)!=SUM[f]: bad('SHA256SUMS: '+f)
    for f in ['README.md','LIMITS.md','sources.tsv',*(p.relative_to(O).as_posix() for d in ('tables','data') for p in (O/d).iterdir())]:
        if re.search('/(home|mnt|tmp)/',(O/f).read_text()): bad('a path of a computer in '+f)
    more()
    if '--papers' in a: papers(a[a.index('--papers')+1])
    print('\n'.join('WRONG '+f for f in F) if F else f"{len(T)} members, {len(G)} filings, {sum(int(t['together'] or 0) for t in T):,} dollars, {len(P)} rows of the program, {len(Q)} quotations, {len(S)} sources"); print('FAIL' if F else 'PASS'); sys.exit(bool(F))
main()
