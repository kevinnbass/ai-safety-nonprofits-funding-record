"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER  (needs pdftotext)"""
import hashlib,html,json,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
# the sentences of the page and of its limits, in their order
README=['# Somebody asked on a forum: would you support bombing an American data center? Eliezer Yudkowsky answered: "If diplomacy failed, but yes, sure."', '| Day | Who | Where | Words |', '| April 6, 2023 | a reader | [LessWrong, the question', '| April 6, 2023 | Daniel Kokotajlo | [LessWrong, his answer, the last sentence', "| Wouldn't you agree that other countries would be well within their rights to attack the relevant bioweapon facilities, after diplomacy failed? |", '| April 6, 2023 | another person there | [LessWrong, an answer', '| American here. Yes, I would support it -- even if it caused a lot of deaths because the data center is in a populated area. |', '| April 9, 2023 | Eliezer Yudkowsky | [LessWrong, his answer', '| April 13, 2026 | Eliezer Yudkowsky | [LessWrong, on what people say about him', '| April 13, 2026 | Eliezer Yudkowsky | [the same text, two paragraphs later', "**He means states, after a treaty, and only when diplomacy has failed.** That stands in his other texts, and they're below.", '## The question', 'On March 29, 2023 the magazine TIME printed a piece by Eliezer Yudkowsky. On April 6 people talked about it on LessWrong, the forum where the AI safety people talk to each other. One reader [asked', '[Later that day', "this reader explained that they aren't an American, and that the talk of bombing Russian data centers as an example had been unpleasant to read. The question was for everybody there, not for Yudkowsky alone.", '## The answers, whole', 'Daniel Kokotajlo, [the same day', '[The same morning', 'he wrote to the reader who had asked:', 'Another person there, [also on April 6', '[One more, on April 7', 'And Eliezer Yudkowsky, [on April 9', ". By the forum's own record his answer hangs directly under that question (its parent is comment yLMGSQESuQmTBpdm6). This is the whole answer:", 'A reader told him that China would see any treaty as an attempt to hold it back, [and he wrote', ', among other things:', 'We hold 416 of his posts and comments on this forum, from December 2018 to December 2026. A search of them for "bomb", "airstrike" and "sabotage" shows nothing in which he takes the answer back.', "## What he'd written in TIME", '[The forum has the whole piece', ', with his later notes under it:', 'And in the notes:', '## What he wrote in 2026', '[Only Law Can Prevent Extinction', ', April 13, 2026:', 'Two paragraphs after the "two words":', "And on people who'd do it on their own:", '## Who they are', '- **Eliezer Yudkowsky** wrote the book [If Anyone Builds It, Everyone Dies', 'together with Nate Soares. In [his text of April 2026', 'he says: "', '- **Daniel Kokotajlo** is the Executive Director of [the AI Futures Project', '. Its plan AI 2040 of July 2026 is "', '", says [the plan\'s own page', '. On the group\'s page AI 2040 is called "', '## Data centers in their plan of 2026', 'The forum talk is from 2023. [AI 2040', 'is a plan for a deal between America and China, and it has an idea of its own for data centers. Page 13:', 'Page 21, on the year 2034:', 'And page 68, on why it could be even better to put them into the sea:', "It goes for both sides in the same way: China's data centers stand in Canada and America's in Mongolia. On pages 13 and 21 each side destroys its own computers before the other one gets them. That's not the attack from the question on the forum. Page 68 does think of bombs, for the case that another country breaks the deal and wants to seize the data centers.", '## What speaks for them', "- **They'd say the same about every country.** That's Kokotajlo's whole point, and in 2026 Yudkowsky takes North Korea as his example.", "- **It's a last resort:** first a treaty, then diplomacy, and only then force, by states.", '- **They think that this AI would kill everybody on earth,** and that an airstrike is the smaller harm.', "- **The wish for sabotage wasn't for China.** He hoped that nobody would build it.", "- **He's against violence by people on their own,** and he says so at length.", "- **It's from April 2023.** AI 2040 is a deal between governments, and it doesn't ask anybody to attack America.", '## What is in this folder', '- **The tables:** [the six passages', 'and [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', "> **Who wrote this.** Claude, an AI made by Anthropic, read these texts and wrote this. It's about people who want to stop AIs like Claude. Please read the texts yourself.", '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', "The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources, it needs `pdftotext`. The second one takes the same folder. It holds the writer and the day of each text, as the forum's own record has them, against sources.tsv, and looks up that the sentence with the missile stands two paragraphs behind the one with the two words, and it reads pages 13, 21 and 68 of the plan again. Its last line is `recount: PASS`."]
LIMITS=['# What this page does not show', "- **That Eliezer Yudkowsky called for bombing America.** He answered a question about a case in which other countries have a treaty, America hasn't signed, and diplomacy has failed.", "- **That he wants anybody to attack a data center on their own.** He's against that, and he writes why.", "- **That he wanted China to win.** He hoped that every country would wreck the others' AI projects, so that nobody builds it.", '- **That he lied in 2026.** The words "bombing datacenters" aren\'t his. In 2023 the word "bomb" stood in the question, and he answered yes.', '- **That Daniel Kokotajlo said yes in so many words.** He answered with a comparison and a question.', '- **That everybody on the forum thinks so.** Other people there put it more carefully, and one made a joke of it.', "- **That AI 2040 asks for airstrikes on America.** It's a plan for a deal between governments. In it the new data centers of both sides are built where they can be destroyed if the deal breaks down.", "- **That they still think the same today.** A search of 416 of his posts and comments for three words shows nothing in which Yudkowsky takes his answer back. It doesn't cover all that he has said, and he wasn't asked.", '- **Where he\'d wished for sabotage "out loud" before.** That earlier text isn\'t on this page.', "- **Who the American reader is.** The page doesn't name that person. The link goes to the comment."]
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'a reader', '-', '08f9e67add25'), ('S2', 'Daniel Kokotajlo', '-', 'f24058d1a1f4'), ('S3', 'Daniel Kokotajlo', '-', '64df82449f47'), ('S4', 'a reader', '-', '7bb3a974d4cf'), ('S5', 'another person there', '-', '5d9aac25eed2'), ('S6', 'Eliezer Yudkowsky', '-', '21bf50264ad5'), ('S7', 'Eliezer Yudkowsky', '-', '78835ec2c51e'), ('S9', 'Eliezer Yudkowsky', '-', '5d81062f9783'), ('S9', 'Eliezer Yudkowsky', '-', '1cdacd71dd1e'), ('S9', 'Eliezer Yudkowsky', '-', 'a136d9e972f5'), ('S9', 'Eliezer Yudkowsky', '-', '5e1870a07f13'), ('S9', 'Eliezer Yudkowsky', '-', '7488d2993872'), ('S10', 'Eliezer Yudkowsky', '-', '25979dad8cb2'), ('S10', 'Eliezer Yudkowsky', '-', '2f612d4c8c64'), ('S10', 'Eliezer Yudkowsky', '-', '4a1ebeeea777'), ('S10', 'Eliezer Yudkowsky', '-', '714bd3e14f0a'), ('S10', 'Eliezer Yudkowsky', '-', '39aa52ea0dc2'), ('S13', 'the AI Futures Project', '-', '38d1bd48b256'), ('S11', 'the AI Futures Project', '-', '1734e8344a11'), ('S10', 'Eliezer Yudkowsky', '-', 'd65c15ad2c13'), ('S12', 'AI 2040', '13', '791aa1359800'), ('S12', 'AI 2040', '13', 'df24a0245926'), ('S12', 'AI 2040', '13', '6e438f17561d'), ('S12', 'AI 2040', '68', 'dba76b5df0e9'), ('S10', 'Eliezer Yudkowsky', '-', 'a5426f341ce5'), ('S12', 'AI 2040', '21', '9963818b196a'), ('S12', 'AI 2040', '21', '523f6384b705'), ('S12', 'AI 2040', '21', 'a89756df74fe'), ('S12', 'AI 2040', '68', 'e2993ba01411'), ('S10', 'Eliezer Yudkowsky', '-', '7ced14956441')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'what_they_wrote.tsv': [('April 6, 2023', 'a reader', 'LessWrong, the question', "Suppose China and Russia accepted the Yudkowsky's initiative. But the USA is not. Would you support to bomb a American data center?", 'S1'), ('April 6, 2023', 'Daniel Kokotajlo', 'LessWrong, his answer, the last sentence', "Wouldn't you agree that other countries would be well within their rights to attack the relevant bioweapon facilities, after diplomacy failed?", 'S2'), ('April 6, 2023', 'another person there', 'LessWrong, an answer', 'American here. Yes, I would support it -- even if it caused a lot of deaths because the data center is in a populated area.', 'S4'), ('April 9, 2023', 'Eliezer Yudkowsky', 'LessWrong, his answer', 'If diplomacy failed, but yes, sure. I\'ve previously wished out loud for China to sabotage US AI projects in retaliation for chip export controls, in the hopes that if all the countries sabotage all the other countries\' AI projects, maybe Earth as a whole can "uncoordinate" to not build AI even if Earth can\'t coordinate.', 'S6'), ('April 13, 2026', 'Eliezer Yudkowsky', 'LessWrong, on what people say about him', 'So I am misquoted (that is, they fabricate a quote I did not say, which is to say, they lie) as calling for "b*mbing datacenters", two words I did not utter.', 'S10'), ('April 13, 2026', 'Eliezer Yudkowsky', 'the same text, two paragraphs later', 'In the last extremity of failed diplomacy, a conventional missile will do quite well.', 'S10')]}
SHOWN={'what_they_wrote.tsv': ['day', 'who', 'where', 'words']}
# files with their hashes
DATA={'data/recount.py': '2792a3684f33f1e3a623040b384b688c7effbab7d349008ef16e731ccd08e83e'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(14)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(30)] or any(z['source_id'] not in AD for z in Q): bad('ids')
    if [(z['source_id'],z['who'],z['page'],hashlib.sha256(z['words'].encode()).hexdigest()[:12]) for z in Q]!=PLACES: bad('who, the page, or the words of a quotation')
    for n,W in TABLES.items():
        G=rows('tables/'+n)
        if [tuple(r.values()) for r in G]!=W: bad('tables/'+n)
        for r in G:
            for c in SHOWN[n]:
                if norm(r[c]) not in norm(Y): bad('tables/'+n+': not on the page: '+r[c][:60])
    if sorted(p.name for p in (O/'tables').iterdir())!=sorted(list(TABLES)+['quotations.tsv']): bad('the list of tables')
    for n,x in DATA.items():
        if hashlib.sha256((O/n).read_bytes()).hexdigest()!=x: bad('changed: '+n)
    pass
except (KeyError,ValueError,IndexError,TypeError,StopIteration,OSError) as x: bad('a cell: '+repr(x)[:90])
for z in Q:
    if z['words'] not in Y: bad(z['id']+' does not stand on the page')
for z in S:
    if z['address']!='-' and '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values() and a not in []: bad('address '+a)
    elif a!='CARD.png' and not (O/a).exists(): bad('no file '+a)
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
     try:
        def read(i):  # {page: text}; '-' is the whole paper
            b=G[i].read_bytes()
            if b[:4]==b'%PDF':
                r=subprocess.run(['pdftotext','-raw',str(G[i]),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace').split('\f')
                d={str(k+1):norm(x) for k,x in enumerate(r)}; d['-']=norm(''.join(r)); return d
            t=b.decode('utf-8','replace')
            if b[:1]==b'{':
                out=[]
                def walk(o):
                    if isinstance(o,dict): [out.append(v) if k=='text' and isinstance(v,str) else walk(v) for k,v in o.items()]
                    elif isinstance(o,list): [walk(v) for v in o]
                walk(json.loads(t)); return {'-':norm(' '.join(out))}
            s=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',t)))); d={'-':norm(s)}
            m=[(x.start(),x[1]) for x in re.finditer(r'(\d{1,3}) Table of Contents',s)]
            if len(m)>200:  # the prospectus: a page's number stands before the page
                for k,(a,q) in enumerate(m): d[q]=d.get(q,'')+norm(s[a:m[k+1][0] if k+1<len(m) else None])
            return d
        R={i:read(i) for i in G}
        for z in Q:
            d=R[z['source_id']]; a=z['page'].split('-') if z['page']!='-' else ['-']; where=''.join(d.get(str(k),'') for k in range(int(a[0]),int(a[-1])+1)) if a[0].isdigit() else d['-']
            if norm(z['words']) not in where: bad(z['id']+' is not in the copy of '+z['source_id']+' as the table says')
        print(len(Q),'quotations looked up in',len(S),'papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,OSError,subprocess.SubprocessError) as x: bad('a paper: '+repr(x)[:120])
print(len(Q),'quotations,',len(TABLES),'other tables,',len(S),'sources')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
