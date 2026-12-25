"""Holds this page against its tables.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,subprocess,sys
from datetime import date
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
B,A,M,Q,S=(*(rows('tables/'+n+'.tsv') for n in ('the_bills','the_ad','the_money','quotations')),rows('sources.tsv')); R,L=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); K={s['source_id']:s for s in S}; X=R+L
flat=lambda x:x.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"'); cents=lambda x:round(float(x)*100); usd=lambda c:f'${c//100:,}'+(f'.{c%100:02d}' if c%100 else '')
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
# Google's two answers
W={}
for f,h in (('1_the_whole_ad.txt','8462d2edfa9b255d7878240022a58cf70dd17b91e0892f4640b269593b00f4dd'),('2_the_crowd.txt','8f6bbe9ebab30fad3ee7cd354784bf7631ad6ffd5153f919b0f99b7538090264')):
    t=(O/'the_check'/f).read_text(encoding='utf-8'); W['the_check/'+f]=t.split('\n---\n',1)[-1]
    if 'SHA-256 of the file: '+h+'\n' not in t or 'the owner of this repository, December 24, 2026' not in t or t.count('\n---\n')!=1: bad('the head of '+f)
if hashlib.sha256((O/'the_check/crowd.png').read_bytes()).hexdigest()!='8f6bbe9ebab30fad3ee7cd354784bf7631ad6ffd5153f919b0f99b7538090264': bad('not the picture that was checked')
if K['S1']['sha256_of_the_saved_file']!='8462d2edfa9b255d7878240022a58cf70dd17b91e0892f4640b269593b00f4dd': bad('not the film that was checked')
if (date(2026,6,13)-date(2026,6,5)).days!=8: bad('the days')
def table(start,rows_):
    n=len(rows_); T=R.split('\n'); i=next((k for k,l in enumerate(T) if l.startswith(start)),None)
    if i is None or T[i+2:i+2+n]!=rows_ or (i+2+n<len(T) and T[i+2+n].startswith('|')): bad('the table '+start)
table('| Bill |',[f"| [{b['bill']}]({K[b['source_id']]['address']}) | {b['first_day']} | {b['what_it_does']} | {b['what_became_of_it']} |" for b in B])
table('| Second |',[f"| {a['second']} | {a['picture']} | {a['words']} | {a['in_the_stretch_that_google_names']} |" for a in A]); table('| Report to',[f"| [{m['report']}]({K[m['source_id']]['address']}) | {m['from']} | {m['to']} | {usd(cents(m['taken_in']))} | {usd(cents(m['from_public_first_action']))} |" for m in M])
if [float(a['second']) for a in A]!=sorted({float(a['second']) for a in A}) or len(A)!=34 or any((float(a['second'])<12)!=(a['in_the_stretch_that_google_names']=='yes') for a in A): bad('the seconds')
if any(re.search(r'\bAI\b|artificial|generated|synthetic|altered',a['words'],re.I) for a in A) or re.search(r'\bAI\b|artificial|generated|synthetic|altered',R.split('The voice: ')[1].split('\n')[0],re.I): bad('a word on AI in the ad')
if [a['second'] for a in A if 'BORES HIMSELF' in a['picture']]!=['10.0'] or [a['second'] for a in A if 'THE CROWD' in a['picture']]!=['1.0']: bad('Bores or the crowd at another second')
if [b['bill'] for b in B]!=['A7106-B','A6453-B','A6540-E','A8523','A10260']: bad('the bills')
for k,w in ((2,'From January 1 to June 3, 2026, two days before the ad, it took in {i}, and {p} of it came from Public First Action, {s} percent.'),(5,"Through November 23 it's {p} of {i}, {s} percent.")):
    i,p=sum(cents(m['taken_in']) for m in M[:k]),sum(cents(m['from_public_first_action']) for m in M[:k]); need(w.format(i=usd(i),p=usd(p),s=round(100*p/i)))
if [m['to'] for m in M]!=['2026-03-31','2026-06-03','2026-06-30','2026-09-30','2026-11-23']: bad('the reports')
if [(q['id'],q['source_id']) for q in Q]!=[(f'Q{i+1}',x) for i,x in enumerate('S5 S5 S5 S6 S12 S12 S11 S14 S13 the_check/1_the_whole_ad.txt the_check/2_the_crowd.txt the_check/1_the_whole_ad.txt the_check/2_the_crowd.txt S24'.split())] or [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,25)]: bad('ids of the sources or quotations')
for q in Q:
    if '"'+q['words']+'"' not in X: bad(q['id']+' does not stand on the page')
    if q['source_id'] in W and q['words'] not in W[q['source_id']]: bad(q['id']+' is not in the answer of Google')
for w in ("# This ad for Alex Bores has AI pictures in it and doesn't say so. In 2023 he introduced a bill in New York that political ads have to say it. Google's own check found the mark of its AI\n",'On June 5, 2026 Jobs and Democracy PAC put an ad of 30 seconds on','**The super PAC made the ad, not Bores.**',"the owner of this repository gave the ad to Google's own check in the Gemini app",'Then the owner gave it one picture alone, [the crowd at second 1](the_check/crowd.png).','**The man in the picture is not Alex Bores.**','Nothing in the ad says so, not on the screen and not in the voice.','made by Anthropic, noticed the pictures on December 24, 2026',"Anthropic funds the group that most of the super PAC's money comes from",'were run by the owner of this repository, not by Claude',"They don't say which of the two, or how much.",'**Not every picture up to second 12 is called AI here.**','**Alex Bores himself stands in those 12 seconds, from second 10 on,** and nobody says that AI made him or the people around him.','Only the picture of the crowd was checked alone.','**The other 18 seconds are the cross-check.**','both the same byte for byte','But it never became law, and none of the others was a rule for this ad on the day it came out.','It has to work apart from the candidate','A narrower rule did become law in 2024, in the state budget.','Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.','No filing says whose money the group passed on.','[Its ad of February 19, 2026](','a woman with a drink on the beach, and right under her it says "AI GENERATED IMAGERY"','The ad came out on June 5, and the Knicks won the title [on June 13](','That alone would prove nothing','The voice: "New Yorkers know something about loyalty.',"deserve a congressman who'll stick with them."): need(w)
for w in ("Google's answers don't say which.",'nobody here says that the pictures are made up from nothing, or that the ad is a fake',"isn't known here, and also not whether the super PAC knew",'**Only one picture was checked alone.**',"That's an opinion and no mark",'**No control pictures yet.**','The black frame around it is off',"can't be seen from outside","**Alex Bores didn't make the ad,**",'**None of his bills would have bound this ad on June 5, 2026.**','it starts 180 days after it was signed','**He also asked for less once.**','It kept the label.','March 18, 2024','S6954-B','And whether it counts in a race for Congress is open.','The rule of 2024 came in the state budget','So nothing here says that the ad broke a law or needed a label.','[the East on May 25](','[the NBA Cup on December 16, 2025](',"We're done waiting",'$1,037,128.33 that a firm paid back','Nothing here says that Anthropic made the ad','120,007 views','read by Claude','a transcript by an AI model',"**The super PAC and Alex Bores weren't asked.**"): need(w,L)
for x in S:
    if '('+x['address']+')' not in X: bad('source without a link: '+x['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',x['sha256_of_the_saved_file']): bad('hash of '+x['source_id'])
for u in re.findall(r'\]\(([^)]+)\)',X):
    if u.startswith('http'):
        if u not in {x['address'] for x in S}: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
if '--papers' in sys.argv:
    P=Path(sys.argv[sys.argv.index('--papers')+1]); by={hashlib.sha256(p.read_bytes()).hexdigest():p for p in P.rglob('*') if p.is_file()}; norm=lambda t:re.sub(r'[\s-]+','',re.sub(r'\[\+|\+\]','',flat(t))); n=0
    def raw(i):
        p=by.get(K[i]['sha256_of_the_saved_file'])
        if not p: bad('no copy of '+i); return b''
        return p.read_bytes()
    dec=lambda i:(subprocess.run(['pdftotext','-','-'],input=raw(i),capture_output=True).stdout if raw(i)[:4]==b'%PDF' else raw(i)).decode('utf-8','replace'); text=lambda i:norm(re.sub(r'\n\s*\d+ ','\n',html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style|sup)\b.*?</\1>','',dec(i))))))
    for q in Q:
        if q['source_id'] in W: n+=1
        elif norm(q['words']) in text(q['source_id']): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    print(n,'of',len(Q),'quotations found in the papers')
    y=dec('S2')
    for w in ('"title":"Loyalty: Alex Bores"','"publishDate":"2026-06-05','"viewCount":"120007"','"lengthSeconds":"30"','"author":"Jobs and Democracy PAC"','"isUnlisted":true'):
        if w not in y: bad('the page of the ad does not have '+w)
    for i,words in (('S3',('94-90victoryinGame5','OnDec.16,theKnicksbeattheSpurs')),('S5',('05/10/2023referredtoelectionlaw','03/18/2024printnumber7106b')),('S6',('06/04/2026passedassembly','12/19/2026SIGNEDCHAP.573','SPONSOR:Bores','onehundredeightiethday')),('S7',('12/19/2025SIGNEDCHAP.699','SPONSOR:Bores')),('S8',('05/20/2025referredtoelectionlaw','01/07/2026referredtoelectionlaw')),('S13',('05/15/2024referredtoelectionlaw',)),('S15',('130-93routMondaynight',)),('S18',('selectingthecheckbox',)),('S14',('actualknowledgethatitismateriallydeceptive',)),('S9',('$20million',)),('S10',('another$20million',))):
        t=text(i).lower()
        for w in words:
            if norm(w).lower() not in t: bad(f'{i} does not have {w}')
    for m in M:
        tot=pf=0
        for l in dec(m['source_id']).replace('\r','').split('\n'):
            f=l.split('\x1c')
            if f[0].startswith('F3X') and not tot: tot=cents(f[23]); 
            if f[0].startswith('F3X') and (f[13],f[14])!=(m['from'].replace('-',''),m['to'].replace('-','')): bad('the days of report '+m['report'])
            if f[0][:2]=='SA' and len(f)>20 and (len(f)<43 or f[42]!='X') and f[6].lower().startswith('public first action'): pf+=cents(f[20])
        if (tot,pf)!=(cents(m['taken_in']),cents(m['from_public_first_action'])): bad(f"report {m['report']}: {tot} {pf}")
    y=dec('S17')
    for w in ('"publishDate":"2026-02-19','"author":"Public First Action"'):
        if w not in y: bad('the page of the ad of the group does not have '+w)
    for i in ('S1','S4','S16'):
        if not raw(i): bad('no copy '+i)
print(f"{len(W)} answers of Google, {len(A)} pictures, {len(B)} bills, {len(M)} reports, {len(Q)} quotations, {len(S)} sources"); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
