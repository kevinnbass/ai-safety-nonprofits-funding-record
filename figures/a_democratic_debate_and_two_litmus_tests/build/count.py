"""Reads the form and the election commission's lines again, writes this page anew from them and the tables, and compares.  python3 -IB build/count.py --check"""
import hashlib,re,sys
from datetime import date
from pathlib import Path
PIN={'sources.tsv': '78bab1792bdb214d41282c19fdc99ab055afea30a6462305a1a791e048dffea0', 'data/candidate_questionnaire_public_first_action.pdf': 'c37bd1a72ebdb6543b822de45dfa7ee4d15ac71094408063786fe001f5ec4cea'}
WANT='![A sentence that Brad Carson said in March 2026, over two sentences that Politico printed in September 2026](CARD.png)'
STEPS='Strongly Agree / Somewhat Agree / Neutral / Somewhat Disagree / Strongly Disagree / Not sure'
MO='January February March April May June July August September October November December'.split(); NUM='zero one two three four five six seven eight nine ten'.split()
day=lambda s:f'{MO[int(s[5:7])-1]} {int(s[8:])}, {s[:4]}' if re.fullmatch(r'\d{4}-\d\d-\d\d',s) else s
norm=lambda t:re.sub(r'\s+',' ',re.sub('[\u200b\xad]','',t)).strip()
def rows(p):
    L=[x.split('\t') for x in Path(p).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): raise ValueError(f'{Path(p).name}: a line with too few or too many cells')
    return [dict(zip(L[0],r)) for r in L[1:]]
def the_form(text):
    """page, heading, words, kind of answer of every question, out of the text of the PDF"""
    R=[]; pages=re.sub('[\u200b\xad]','',text).rstrip('\f').split('\f')
    for p,t in enumerate(pages,1):
        t=re.sub(r'Artificial Intelligence Policy\s+Candidate Questionnaire','',t); t=re.sub(r'_+','',t)
        m=re.search(r'Have you completed.*?if available\.',t,re.S)
        if m: R.append((p,'Other questionnaires',norm(m[0]),'open'))
        for m in re.finditer(r'(?ms)^([A-Z][^:?.\n]*(?:\n[^:?.\n]*)?): ((?:(?!^\s+(?:Strongly Agree|Yes, frequently)).)*?)\n\s*\n?\s+((?:Strongly Agree|Yes, frequently).*?Not sure)',t):
            R.append((p,norm(m[1]),norm(m[2]),' / '.join(norm(x) for x in m[3].split('\n') if x.strip())))
        for m in re.finditer(r'(?ms)^(\d)\.\s+(.*?)(?=\n\s*\n|\Z)',t): R.append((p,'Open question '+m[1],norm(m[2]),'open'))
    return R
def crypto(F):
    """each payment once: a line goes out when a later report amends the report it stands in"""
    M='JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split(); d=lambda s:f'20{s[7:]}-{M.index(s[3:6])+1:02d}-{s[:2]}'
    gone={(r['prev_file_num'],r['tran_id']) for r in F if r['prev_file_num']}; T=[]; S=[]
    for c in sorted({r['cand_name'] for r in F},reverse=True):
        A=[r for r in F if r['cand_name']==c]; K=[r for r in A if (r['file_num'],r['tran_id']) not in gone]
        if len({r['tran_id'] for r in K})!=len(K): raise ValueError('a payment that stands twice: '+c)
        if {(r['spe_id'],r['spe_nam'],r['sup_opp'],r['can_office'],r['ele_type']) for r in A}!={('C00835959','Fairshake','O','S','P')}: raise ValueError('a line of another kind: '+c)
        if any(not r['pur'].replace(' ','').startswith('IE-'+c.split(',')[0]+'-') for r in A): raise ValueError('a purpose for another candidate: '+c)
        K=sorted(K,key=lambda r:(d(r['exp_date'] or r['dissem_dt']),r['tran_id'])); T+=[(c,d(r['exp_date'] or r['dissem_dt']),'day of the payment' if r['exp_date'] else 'day it went out',f"{float(r['exp_amo']):.2f}",r['pur'],r['pay'],r['file_num'],r['tran_id']) for r in K]
        last=max(K,key=lambda r:(d(r['dissem_dt']),int(r['file_num']))); days=sorted(d(r['dissem_dt']) for r in K)
        S.append(dict(name=c,state=A[0]['can_office_state'],lines=len(A),used=len(K),sum=sum(round(float(r['exp_amo'])*100) for r in K),printed=round(float(last['agg_amo'])*100),first=days[0],last=days[-1]))
    return T,S
usd=lambda c:f'${c/100:,.2f}'
def readme(q,l,L,CS,G,FO,pic):
    p=[r for r in FO if r[3]==STEPS]; o=[r for r in FO if r[1].startswith('Open question')]; n=max(r[0] for r in FO); by={s['name'].split(',')[0]:s for s in CS}; s,k=by['Stratton'],by['Porter']
    both=[r for r in L if r[2] and r[3]]; four=[r for r in L if r[3]]
    if len(both)!=2 or [r for r in L if r[2]]!=both or any(any(r[1:4]) for r in L[5:]) or len(four)!=4 or [r for r in L if r[1]]!=[L[0]] or any(L[0][2:]) or s['sum']!=s['printed'] or s['last']>='2026-03-19' or k['last']>='2026-03-19': raise ValueError('the three lists or the crypto lines do not carry the page')
    ln={'S17':l('S17','2024'),'S18':l('S18','2026')}
    T=''.join(f"| {r[0]} | "+' | '.join('"'+x.rstrip(';')+'"' if x else 'no' for x in r[1:4])+f" | {'page '+str(r[4]) if r[4] else 'no'} |\n" for r in L[:5])
    return f'''# In March 2026 Brad Carson said that a candidate only has to believe in a democratic debate about AI. In September Politico reported two litmus tests

{pic}

Brad Carson is a co-founder of Public First Action, a nonprofit that works for AI rules together with a network of super PACs. A super PAC is a political committee that may spend on elections without a limit. On March 19, 2026 Chuck Todd asked about the biggest concern in this fight, and Brad Carson said what a candidate has to believe to earn support. On September 17, 2026 Politico reported {NUM[len(both)]} "litmus tests" that Public First Action uses, and named Brad Carson as the source. Both subjects are among the {NUM[len(four)]} priorities in Anthropic's announcement of February 12, 2026. The group also has a form of {NUM[n]} pages for candidates, with {NUM[len(p)]} positions and {NUM[len(o)]} open questions.

| Subject | {l('S1','Brad Carson, March 19, 2026')} | {l('S3','The two tests, Politico, September 17, 2026')} | {l('S4',"Anthropic's four priorities, February 12, 2026")} | {l('S6','The form, January 28, 2026')} |
|---|---|---|---|---|
{T}
The form has {NUM[len(p)-4]} more positions that stand on neither list. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.

- **The form, whole:** [the PDF](data/candidate_questionnaire_public_first_action.pdf), [its text](data/candidate_questionnaire_public_first_action.txt), [every question in a table](tables/the_form.tsv).
- **The tables:** [every quotation with its day and place](tables/quotations.tsv), [the lists side by side](tables/three_lists.tsv), [forms of other groups](tables/other_forms.tsv), [crypto money against two candidates](tables/crypto_against_candidates.tsv), [three gifts to the crypto super PAC](tables/gifts_to_fairshake.tsv), [the election commission's own lines](data/fairshake_against_two_candidates.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What it does not show:** [LIMITS.md](LIMITS.md).

**What is not new here:** Axios reported the form on February 13, 2026. We have read only {l('S15',"the Benton Institute's summary")}: "{q['Q26']}" And the two tests are Politico's report.

## March 19, 2026: the talk

{l('S1','The Chuck ToddCast')}, about minute 37. Brad Carson: "{q['Q1']}" People often ask what they have to believe to earn support, Brad Carson says, and the answer is: "{q['Q2']}" Then:

> {q['Q3']}

## September 17, 2026: the two tests

{l('S3','Politico')}, which calls Brad Carson "{q['Q27'].split(', ')[1]}":

> {q['Q4']}

> {q['Q5']}

> {q['Q6']}

The last sentence is Politico's own. It does not quote Brad Carson.

## February 12, 2026: the four priorities

{l('S4','Anthropic')} on Public First Action:

> {q['Q7']}

> {q['Q8']}

> {q['Q9']}

> {q['Q10']}

> {q['Q11']}

## The form

[Public First Action]({l('S6','x')[4:-1]}) offers it on its website. A candidate ticks one of five steps from "Strongly Agree" to "Strongly Disagree", or "Not sure". The last page says: "{q['Q16']}". Three of the {NUM[len(p)]} positions:

- **Page {L[1][4]}, on chips:** "{q['Q13']}"
- **Page {L[2][4]}, on state laws:** "{q['Q14']}"
- **Page {p[-1][0]}, on extinction:** "{q['Q15']}"

## Others have such a form, too

- **{l('S9','Build American AI')}**, on the other side of the debate: "{q['Q19']}" One of its statements: "{q['Q20']}"
- **{l('S10','Leading the Future')}**, the super PAC on that side, told NBC News that "{q['Q21']}"
- **{l('S11','AFL-CIO')}**, the labor unions: "{q['Q22']}"
- **{l('S12','Humane World Action Fund')}**, animal protection: "{q['Q23']}"
- **{l('S13','Texans for Fiscal Responsibility')}**: "{q['Q24']}"

## What crypto's super PAC spent against two candidates before the talk

Brad Carson named no committee. We looked up Fairshake. Crypto companies have paid for it. {l('S19','Three of its gifts')}: '''+', '.join(f"{'Ripple Labs' if g['giver'].startswith('RIPPLE') else 'Coinbase'} ${int(g['dollars']):,} on {day(g['day'])}" for g in G)+f'''. In the files of the Federal Election Commission for {ln['S17']} and {ln['S18']}, Fairshake reports this spending against two candidates for the Senate:

| Against | In the primary | From | To | Lines in the file | Payments, each once | Our sum | Total the committee printed |
|---|---|---|---|---:|---:|---:|---:|
| Juliana Stratton | Illinois, 2026 | {day(s['first'])} | {day(s['last'])} | {s['lines']} | {s['used']} | {usd(s['sum'])} | {usd(s['printed'])} |
| Katie Porter | California, 2024 | {day(k['first'])} | {day(k['last'])} | {k['lines']} | {k['used']} | {usd(k['sum'])} | {usd(k['printed'])} |

**We use the total that the committee printed,** ${s['printed']//100:,} and ${k['printed']//100:,}. For Juliana Stratton our sum is the same to the cent. For Katie Porter our sum is {usd(k['sum']-k['printed'])} higher, and the file doesn't say why. {NUM[s['lines']-s['used']].capitalize()} lines on Juliana Stratton stand in one report and again in its amended copy, and we count them once. The days are the days on which it went out to the public. The lines say what was bought, not why.

## December 7, 2026: the money

{l('S7','The Chuck ToddCast')}, about minute 5. Brad Carson:

> {q['Q17']}

The network pays for ads about candidates. {l('S16','CNBC')} on February 12, 2026: "{q['Q18']}" No filing says whose money paid for them. {l('S5','Anthropic')} on July 21, 2026: "{q['Q12']}"

## Check it

```sh
python3 -IB build/count.py --check
```

It reads the form and the lines of the election commission again, writes this page anew from them and the tables, and compares every character. The last line is `count: PASS`.

## Who read it

The two recordings were transcribed by machines, each passage twice. Everything was read by Claude, an AI model made by Anthropic, and Anthropic gave money to the group on this page. So please open [the form](data/candidate_questionnaire_public_first_action.pdf) yourself. It is short.
'''
def limits(q,l):
    a=(date(2026,2,12)-date(2026,1,28)).days; b=(date(2026,9,17)-date(2026,3,19)).days
    return f'''# What this page does not show

- **The form is {a} days older than Anthropic's announcement.** The file was made on January 28, 2026, and the announcement is from February 12, 2026. So the form was not written from that list. Nothing here says that Anthropic wrote the form or set the tests.
- **The other side and the unions have forms, too.** Leading the Future told NBC News that it uses one, and Build American AI, its nonprofit partner, has one on its website. Such forms are common.
- **The two statements are six months apart,** {b} days. A group can set itself new rules in that time.
- **Brad Carson may have meant the first one lightly.** It was an answer in a long talk, and its point was the difference from crypto policy.
- **"{q['Q6'][q['Q6'].index('inclined'):-1]}" is Politico's sentence,** not Brad Carson's. We have read the report in the copy on Yahoo.
- **The form promises nothing.** It names no super PAC, no money and no right answer, and it offers "Not sure" at every position. It belongs to the nonprofit, and in March Brad Carson spoke of "leading a super PAC".
- **No paper that we have read shows that an answer on the form brought or cost a candidate an ad.** We know of no candidate's answers.
- **Chip export controls have broad support.** On December 21, 2026 the House {l('S14','"'+q['Q25']+'"')} that tightens them.
- **Anthropic says that its donations "{q['Q12'][q['Q12'].index('cannot be used'):]}"** That is in its announcement of July 21, 2026. No filing says whose money paid for the ads of the network.
- **The words on state laws are close and not the same.** Politico has "absent a federal framework", and Anthropic has "unless Congress enacts stronger safeguards". Two of Anthropic's four priorities, transparency and the near-term high risks, are not among the two tests.
- **The $83 million is Brad Carson's number.** We have not added it up from filings. It is what the network spent on the elections, not what the form or the tests cost.
- **The talks are machine transcripts.** Two machines heard each passage, and we have not had a person check them. We print the second. In March only the second has the word "like" before "made it impossible". In December one machine heard were and the other heard are before "good on the question of AI regulation". Commas are the machine's.
- **Brad Carson named no crypto super PAC.** That Fairshake is meant is our reading. The page shows two candidates as examples, and Fairshake reported spending against others, too. Nothing here says that its money decided an election.
- **Fairshake's lines are its own reports** to the Federal Election Commission, as the files stood on April 6, 2026 (for 2024) and August 16, 2026 (for 2026). Later corrections are not in them.
- **We have not searched everywhere** for others who have set these statements side by side.
'''
def main():
    O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
    try:
        have={p.relative_to(O).as_posix():p for p in O.rglob('*') if p.is_file() and p.name!='SHA256SUMS'}; H={k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in have.items()}
        if (O/'SHA256SUMS').exists():  # the finished folder has MANIFEST.sha256 in its place, over all files
          S=dict(reversed(x.split('  ',1)) for x in (O/'SHA256SUMS').read_text().rstrip('\n').split('\n'))
          for k in sorted(set(S)|set(H)):
            if S.get(k)!=H.get(k): bad('SHA256SUMS: '+k)
          for k,p in have.items():
            if p.suffix!='.pdf' and p.suffix!='.png' and any('/'+w+'/' in p.read_text() for w in ('home','mnt','tmp')): bad('a path of a computer in '+k)
        for k,v in PIN.items():
            if H.get(k)!=v: bad('not the file as it was read: '+k)
        SO=rows(O/'sources.tsv'); A={s['source_id']:s for s in SO}; Q=rows(O/'tables/quotations.tsv'); q={x['id']:x['words'] for x in Q}
        l=lambda s,w:f"[{w}]({A[s]['address']})"
        form=(O/'data/candidate_questionnaire_public_first_action.txt').read_text(); FO=the_form(form)
        if [tuple(map(str,r)) for r in FO]!=[tuple(r.values()) for r in rows(O/'tables/the_form.tsv')]: bad('the table of the form is not what the form says')
        if (len(FO),sum(r[3]==STEPS for r in FO),form.rstrip('\f').count('\f')+1)!=(20,10,6): bad('the form has other questions or pages')
        if [x['id'] for x in Q]!=[f'Q{i}' for i in range(1,28)]: bad('the ids of the quotations')
        for x in Q:
            s=A[x['source_id']]
            if (x['address'],x['sha256_of_the_saved_file'])!=(s['address'],s['sha256_of_the_saved_file']): bad('address or checksum of '+x['id'])
            if x['source_id'] not in ('S9','S11','S12','S13') and day(x['day']) not in s['what']: bad('the day of '+x['id'])
            if x['source_id'] in ('S9','S11','S12','S13') and x['day']!={'S9':'undated','S13':'2025-2026'}.get(x['source_id'],'2026'): bad('the day of '+x['id'])
            who={'S1':'Brad Carson','S2':'Brad Carson','S8':'Brad Carson','S10':'NBC News on Leading the Future'}.get(x['source_id'])
            if x['who']!=who and not (who is None and s['what'].startswith(x['who'])): bad('who says '+x['id'])
            wh={'S2':'The Chuck ToddCast, about minute 37','S8':'The Chuck ToddCast, about minute 5','S3':'report on Democratic candidates and AI','S5':'announcement of the second $20 million','S4':'announcement of the first $20 million','S10':'report on ads','S14':'report on the chip bill','S15':'summary of the Axios report','S16':'report on the first donation'}.get(x['source_id'],'its form for candidates')
            if x['source_id']=='S6':
                pg=[p for p,t in enumerate(form.split('\f'),1) if x['words'] in norm(t)]
                if not pg: bad('not in the form: '+x['id'])
                wh=f'the form, page {pg[0] if pg else 0}'
            if x['where']!=wh: bad('the place of '+x['id'])
        L=[tuple(r.values()) for r in rows(O/'tables/three_lists.tsv')]; W=' '.join(norm(x) for x in q.values())
        for r in L:
            if any(x and x not in W for x in r[1:4]): bad('three_lists.tsv has words that are in no quotation: '+r[0])
            if r[4] and tuple(r[4:7]) not in {tuple(map(str,x[:3])) for x in FO}: bad('three_lists.tsv against the form: '+r[0])
            if not any(r[1:4]) and r[0]!=r[5]: bad('three_lists.tsv: '+r[0])
        if sorted(r[5] for r in L if r[5])!=sorted(x[1] for x in FO if x[3]==STEPS): bad('three_lists.tsv lacks a position')
        CT,CS=crypto(rows(O/'data/fairshake_against_two_candidates.tsv'))
        if [tuple(r.values()) for r in rows(O/'tables/crypto_against_candidates.tsv')]!=CT: bad('the crypto table is not what the lines give')
        G=rows(O/'tables/gifts_to_fairshake.tsv')
        if A['S19']['sha256_of_the_saved_file']!=H['tables/gifts_to_fairshake.tsv'] or {A[s]['sha256_of_the_saved_file'] for s in ('S17','S18')}!={H['data/fairshake_against_two_candidates.tsv']}: bad('checksum of the election commission lines')
        OF=[tuple(r.values()) for r in rows(O/'tables/other_forms.tsv')]
        if OF!=[(g,s,w,i,A[s]['address']) for g,s,w,i in (('Build American AI','S9','a nonprofit associated with the super PAC Leading the Future, on the other side of the AI debate','Q19 Q20'),('Leading the Future','S10','the super PAC on the other side, as told to NBC News','Q21'),('AFL-CIO','S11','a federation of labor unions','Q22'),('Humane World Action Fund','S12','animal protection','Q23'),('Texans for Fiscal Responsibility','S13','a taxpayer group in Texas','Q24'))]: bad('other_forms.tsv')
        R=(O/'README.md').read_text().split('\n## Draw the card again\n')[0]; X=(O/'LIMITS.md').read_text()
        for n,have_,want in (('README.md',R,readme(q,l,L,CS,G,FO,WANT)),('LIMITS.md',X,limits(q,l))):
            a,b=have_.split('\n'),want.split('\n')
            for i in range(max(len(a),len(b))):
                if a[i:i+1]!=b[i:i+1]: bad(f'{n} line {i+1}: {(a[i:i+1] or [""])[0][:80]}'); break
        for x in Q:
            if x['words'].rstrip(';') not in R+X and x['id']!='Q27': bad('a quotation that is on no page: '+x['id'])
        body=re.sub(r'^!\[.*$','',R,flags=re.M)+'\n'+X; ok=(W+' '+norm(form)).lower()
        for ln in body.split('\n'):
            if ln.startswith('> ') and ln[2:] not in q.values(): bad('a passage that is in no table: '+ln[:70])
            t=ln
            for w in sorted(q.values(),key=len,reverse=True):
                for v in (w,w.rstrip(';')): t=t.replace('"'+v+'"','').replace(v,'')
            for w in re.findall(r'"([^"]+)"',t):
                if w.rstrip('.,').lower() not in ok: bad('a passage that is in no table: '+w[:70])
    except (KeyError,ValueError,IndexError,OSError,TypeError) as e: bad(f'cannot be read: {type(e).__name__} {e}'); CS=[]; Q=[]; FO=[]; SO=[]
    print('\n'.join('WRONG '+f for f in F) if F else f'{len(FO)} questions in the form, {len(Q)} quotations, {len(SO)} sources, '+' and '.join(f"{s['used']} payments with {usd(s['printed'])} against {s['name'].split(',')[0]}" for s in CS)); print('count: FAIL' if F else 'count: PASS'); return bool(F)
if __name__=='__main__': sys.exit(main())
