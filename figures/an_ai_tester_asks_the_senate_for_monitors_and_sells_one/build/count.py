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
README=["# The boss of a company that tests AI told the Senate to make AI companies use monitors. His company sells one. His testimony doesn't say so", "It's Marius Hobbhahn of Apollo Research. The company is known for testing if AI models trick the people who use them. On September 30, 2026 he was a witness in the Senate, in a hearing on AI that breaks into computers.", '| He asked the Senate to require | What his company does |', '| Testers inside the AI companies | Six people of Apollo work inside OpenAI for four months, and they get paid |', '| Monitors on what the AI does | Apollo sells one, Watcher |', '## What he asked for', '[His written testimony', 'has a list of four things. The first:', 'The second is that the training of AI models, their "', '". And then:', 'At the hearing [he said it shorter', 'The third and the fourth are on AI that thinks in words we can read, and on more science before AI gets stronger.', '## The monitor', '[Watcher', 'is by Apollo Research. "', '" There\'s [a free version', '" For companies the page has a button, "Contact sales". In the first days of September [a new version came out', ', and Hobbhahn is one of the three names on the announcement:', '## The market', 'On January 20, 2026 Apollo told why [it was turning from a nonprofit into a company', '. It wrote that "', '". And:', 'The same page has a new kind of director, who is to put the mission first: "', '" Kokotajlo was a witness at the same hearing, for a group of his own. [His testimony', 'names that group. The newest page here on that post at Apollo is of January.', '## The testers', 'On November 16, 2026 [Apollo announced', 'that "', '". On the money [Artiverse', 'writes:', 'And it quotes OpenAI: "', '", but that it\'s important to say so. OpenAI\'s own site doesn\'t let programs in.', '## What he told the senators about his company', "So he says that it's a company, and that it builds things against AI that deceives us. He doesn't say that it sells a monitor. Claude searched the testimony and the transcript of the whole hearing:", '| Words | In his written testimony | In the transcript of the whole hearing |', '| Watcher | 0 | 0 |', '| monitor | 5 | 23 |', '| sell | 0 | - |', '| customer | 0 | - |', '| revenue | 0 | - |', 'The row with "monitor" is there to show that the search works.', '## What Apollo wrote about this in 2023', '[An essay on its website', 'Senator Josh Hawley, who ran the hearing, said of the AI companies at the start: "', '## What speaks for him', "- **It isn't hidden.** Watcher has a website of its own, and his name is on it.", '- **He named no product,** and he asked that independent people test the monitors.', "- **What he asked for is about the AI companies' own models.** Watcher is mostly for companies that use AI agents.", '- **Others have monitors, too,** Anthropic and OpenAI among them.', "- **He may be right.** Somebody who builds a thing often knows best why it's needed.", '- **The essay of 2023 thinks that more rules would do good for now.**', '- **The tables:** [what he asked for', ', [the search', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read these pages and wrote this. Apollo tests Claude, too. Please open the testimony yourself and look for the monitor.', '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder and searches the testimony and the transcript again (needs pdftotext). Its last line is `recount: PASS`.']
LIMITS=['# What this page does not show', "- **That he hid the monitor or lied.** It's on his company's website.", "- **That he had to tell the senators.** The forms that witnesses fill in aren't part of this page, and what he told the staff isn't on record here.", "- **That the senators didn't know.** We don't know that.", '- **That a law like that would make anybody buy Watcher.**', '- **That Anthropic or OpenAI buy it.**', '- **What it costs or how much of it Apollo has sold.**', "- **That the results of Apollo's tests depend on the pay.** OpenAI says that they don't.", '- **That Daniel Kokotajlo still had that post at Apollo in September,** or is paid for it.', '- **How the hearing sounded.** The transcript is "lightly edited".']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Marius Hobbhahn, written testimony', '6', 'ac07c75360a1'), ('S1', 'Marius Hobbhahn, written testimony', '7', '86965f79073b'), ('S1', 'Marius Hobbhahn, written testimony', '7', '6f0e2ae5c295'), ('S1', 'Marius Hobbhahn, written testimony', '1', 'fb5e35a232fb'), ('S1', 'Marius Hobbhahn, written testimony', '1', 'd6632425d6b3'), ('S2', 'Marius Hobbhahn', '-', '5f26f86ebc66'), ('S2', 'Senator Josh Hawley', '-', '3242611be85c'), ('S3', 'Apollo Research', '-', '45f4c1a41193'), ('S3', 'Apollo Research', '-', '50a872439602'), ('S3', 'Apollo Research', '-', '730765d67e08'), ('S4', 'Apollo Research', '-', '49439cc747d6'), ('S5', 'Apollo Research', '-', '1e10f093c51c'), ('S6', 'Apollo Research', '-', '4d471044bf21'), ('S6', 'Apollo Research', '-', 'c3ff61fb4723'), ('S7', 'Apollo Research', '-', '2a2c846b5a3c'), ('S8', 'Artiverse', '-', '2c7921f34f3a'), ('S8', 'OpenAI, quoted by Artiverse', '-', '71978546b4b3'), ('S9', 'Apollo Research in 2023', '-', '5cf1525c6719'), ('S3', 'Apollo Research', '-', '9c8bfad1865b')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_search.tsv': [('Watcher', '0', '0'), ('monitor', '5', '23'), ('sell', '0', '-'), ('customer', '0', '-'), ('revenue', '0', '-')], 'what_he_asked_for.tsv': [('Testers inside the AI companies', 'Six people of Apollo work inside OpenAI for four months, and they get paid', 'S7'), ('Monitors on what the AI does', 'Apollo sells one, Watcher', 'S4')]}
SHOWN={'the_search.tsv': ['words', 'times_in_his_testimony'], 'what_he_asked_for.tsv': ['he_asked_for', 'what_his_company_does']}
# files with their hashes
DATA={'data/recount.py': '5f744140d0cfede642c8b57b57c871a0f002feb052ef7fd82b6c65888c137a3d'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(10)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(19)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
