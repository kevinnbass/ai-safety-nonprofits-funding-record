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
README=["# The man whose goodbye to Google has 19 million views once signed a paper for Anthropic. He wasn't allowed to tell anybody that it existed", '| Day | Who | Where | Words |', '| December 18, 2026 | Neel Nanda | [X, the day he left Google', '| signed in 2022, printed July 12, 2024 | the agreement with Anthropic | [his comment on LessWrong, on what may be said', '| signed in 2022, printed July 12, 2024 | the agreement with Anthropic | [the same comment, on the agreement itself', '| July 4, 2024 | Sam McCandlish | [LessWrong, for Anthropic', '| July 12, 2024 | Neel Nanda | [LessWrong, on his own agreement', '| July 8, 2026 | Anthropic | [its rule for dangerous AI, version 3.4, page 16', '## Who he is', 'Neel Nanda ran a team at Google that looks into how AI works inside. On December 18, 2026 [he wrote on X', '" And:', 'That post had 19,108,184 views on December 25, 2026, by the record that we saved. Before Google he had worked at Anthropic. [He wrote about that', 'on July 12, 2024:', '## The agreement', 'In the same comment he printed two clauses of it. The first:', 'The Employment Rights Act 1996 is British law. The second clause:', 'Behind that stand exceptions that he doesn\'t print. He calls them "', '## How it came out', 'By June 30, 2024 Oliver Habryka, who runs LessWrong, had written there [what he knew', '. The forum shows July 2 as the day of his comment, but [the first answer', 'under it is from June 30, 09:59 UTC:', 'On July 4, 2024 Sam McCandlish [answered', '" Point by point:', 'The account was new. The next day Nanda [wrote', '## Was it unclear?', 'Nanda had asked under the answer on July 4, 2024 [what about the rest', ". In the thread as we saved it there's no answer to that:", 'On July 5 Habryka [wrote', 'about the words "were unclear on this point":', 'On July 9 McCandlish [wrote', 'The same day Habryka [wrote', 'On July 12, when Anthropic had let him out of his agreement, Nanda [wrote', '## What he said when he was free', '[In his long comment', '## How many', 'McCandlish gave no number. Nanda [wrote', "So if he's right about that, Habryka had heard about somebody else. Two people from Anthropic wrote that nobody had offered them such a paper, [one who worked there", 'and [one who had left', "## What stands on Habryka's profile", 'On December 25, 2026 the man who had brought it up had this line on [his own profile', '## The rule today', 'Since then Anthropic has it in its rule for dangerous AI, the Responsible Scaling Policy. [Version 3.4', ', page 16:', '## What speaks for Anthropic', "- **It's from 2022, and Anthropic says that it stopped.** It let him out when he asked.", "- **It bound both sides.** Anthropic couldn't say anything bad about him, either.", '- **He could still go to the authorities,** see the exception behind the first clause.', '- **Such clauses are common.** The founder of a startup [wrote in the thread', "- **Nobody took anything away from him,** and by the co-founder's word no shares were ever tied to it.", '- **It paid for his lawyer:** "', "- **He's a fan of it, broadly,** and he doesn't think that it acted that badly.", "- **Everybody who signed is free to say so** since July 2024, by the co-founder's word.", '## What is in this folder', '- **The tables:** [the six passages', 'and [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', "> **Who wrote this.** Claude, which is made by Anthropic, read these papers and wrote this. It's about an agreement of the company that made it. Please read the papers yourself.", '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', "The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder. It holds the writer and the day of each comment, as the forum's own record has them, against sources.tsv, and it looks up the two clauses together with the exceptions right behind them. Its last line is `recount: PASS`. The first one needs `pdftotext`."]
LIMITS=['# What this page does not show', '- **That Neel Nanda is still bound.** Anthropic released him by July 12, 2024.', '- **That Anthropic threatened him or took something from him.**', '- **That he had something bad to say and kept it to himself.** He writes that he has nothing too disparaging to say.', "- **How many people signed such a paper.** Nobody at Anthropic has given a number that we've found.", '- **That all employees did.** Two people write that they were never offered one.', "- **That Sam McCandlish lied.** That's Oliver Habryka's question of July 5. On July 9 his best guess was confusion, and Nanda thought that McCandlish may not have known of his agreement.", "- **The whole agreement.** He printed two clauses and says that there's more.", '- **That his goodbye to Google has to do with any of this.**', '- **That Anthropic has offered such an agreement since then.** Its rule says "If we offer", and no more.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Neel Nanda', '-', '8eea585032d7'), ('S1', 'Neel Nanda', '-', 'd4085544e402'), ('S2', 'the agreement of 2022', '-', '874bc684ceac'), ('S2', 'the agreement of 2022', '-', 'bfff617150e0'), ('S2', 'the agreement of 2022', '-', '26334265d5db'), ('S2', 'Neel Nanda', '-', '93504bc0ee8a'), ('S2', 'Neel Nanda', '-', '881bdcbedb58'), ('S2', 'Neel Nanda', '-', '23c1c62f763e'), ('S2', 'Neel Nanda', '-', '2cad781571fd'), ('S2', 'Neel Nanda', '-', '69b99e03ce55'), ('S2', 'Neel Nanda', '-', '27c64d776cd7'), ('S2', 'Neel Nanda', '-', 'fa574a04fc76'), ('S3', 'Oliver Habryka', '-', '40a309102807'), ('S3', 'Oliver Habryka', '-', '6b3c9aa2ae6c'), ('S3', 'Oliver Habryka', '-', 'bafd2736c161'), ('S4', 'Sam McCandlish', '-', 'b02999836d02'), ('S4', 'Sam McCandlish', '-', 'a3ed822005c0'), ('S4', 'Sam McCandlish', '-', '436ac5ba896c'), ('S4', 'Sam McCandlish', '-', '42de5b5fc8b0'), ('S4', 'Sam McCandlish', '-', '79517d834b09'), ('S7', 'Neel Nanda', '-', 'f693c31ef504'), ('S8', 'Neel Nanda', '-', 'ea613da00625'), ('S9', 'Oliver Habryka', '-', '62f02d650028'), ('S9', 'Oliver Habryka', '-', '628b64c24fd6'), ('S10', 'Sam McCandlish', '-', 'ea60bb664b54'), ('S11', 'Oliver Habryka', '-', 'd3dc19fd70b7'), ('S5', 'Neel Nanda', '-', 'ae26a79197a6'), ('S5', 'Neel Nanda', '-', '8f03e5c9a5eb'), ('S6', 'Neel Nanda', '-', '20bd5ec41ffb'), ('S6', 'Neel Nanda', '-', '8d4301f75af6'), ('S12', 'nwinter', '-', 'c45d21566ae3'), ('S13', 'Zac Hatfield-Dodds', '-', 'd144f3e6d9f6'), ('S14', 'Ivan Vendrov', '-', '85bb7f5c1bc5'), ('S14', 'Ivan Vendrov', '-', 'fa5b56de7274'), ('S16', 'Anthropic', '16', '7de281bb5673'), ('S16', 'Anthropic', '16', '664ed34e081e'), ('S17', 'Oliver Habryka', '-', '5795d35342f3')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'what_they_wrote.tsv': [('December 18, 2026', 'Neel Nanda', 'X, the day he left Google', 'I resigned from Google today.', 'S1'), ('signed in 2022, printed July 12, 2024', 'the agreement with Anthropic', 'his comment on LessWrong, on what may be said', 'each party agrees that it will not make or publish or cause to be made or published any disparaging or untrue remark about the other party or, as the case may be, its directors, officers or employees.', 'S2'), ('signed in 2022, printed July 12, 2024', 'the agreement with Anthropic', 'the same comment, on the agreement itself', "both Parties agree to keep the terms and existence of this agreement and the circumstances leading up to the termination of the Consultant's engagement and the completion of this agreement confidential", 'S2'), ('July 4, 2024', 'Sam McCandlish', 'LessWrong, for Anthropic', 'Anyone who has signed a non-disparagement agreement with Anthropic is free to state that fact (and we regret that some previous agreements were unclear on this point).', 'S4'), ('July 12, 2024', 'Neel Nanda', 'LessWrong, on his own agreement', "I can confirm that my concealed non-disparagement was very explicit that I could not discuss the existence or terms of the agreement, I don't see any way I could be misinterpreting this.", 'S5'), ('July 8, 2026', 'Anthropic', 'its rule for dangerous AI, version 3.4, page 16', 'If we offer agreements with a non-disparagement clause, that clause will not preclude raising safety concerns, nor will it preclude disclosure of the existence of that clause.', 'S16')]}
SHOWN={'what_they_wrote.tsv': ['day', 'who', 'where', 'words']}
# files with their hashes
DATA={'data/recount.py': 'bf7a6658498171517eb3e8173da72f00ced3e3fb33ef6b2f340188aca3f6a9ca'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(17)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(37)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
