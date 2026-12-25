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
README=["# Claude helped write the rules for Claude, and Anthropic says itself that Claude's yes to them isn't strong evidence that they're right", "| What happens | Anthropic's words | Where | Day |", '| 1. Claude helps with the text of the rules |', "| [acknowledgments to Claude's constitution", '| December 21, 2026 |', "| 2. Claude writes documents about the rules and is trained on them | we train Claude on Claude-generated documents about the constitution | [Updating Claude's constitution", '| December 21, 2026 |', '| 3. Claude is asked about the rules, and some things are changed |', "| [Claude's constitution", '| December 21, 2026 |', '| 4. Claude says yes to the rules |', "| [Claude's constitution", '| December 21, 2026 |', "Anthropic calls its rules for Claude a constitution. The version of December 2026 came out on December 21. Everything here is out of Anthropic's own pages.", '## Who wrote the rules', 'At the top of [the new version', 'it says:', 'In the acknowledgments at the bottom stand many more people, and then the AI:', 'And people from outside:', 'The version of January 2026 had thanked Claude, too. This is from the page [as it stood there on November 25, 2026', ', today the same address shows the new version:', 'Which sentences came from Claude, neither page says.', '## How Claude learns them', '[On December 21, 2026 Anthropic wrote', 'It had described that [in January', 'as well:', '## What Claude thinks of them', 'Anthropic has asked Claude models about the rules:', "And this is what it says about Claude's agreement:", '## What speaks for Anthropic', "- **It wrote all of this down itself.** This page has it only from Anthropic's own pages.", "- **People are the lead authors, and the decisions are Anthropic's.**", "- **It names the weak point itself:** a yes that was trained isn't a strong yes.", '- **Asking the model can help.** It may find places in the rules that it reads in another way than they were meant.', '- **By its own tests the training works.** In a test in which a model could blackmail somebody, documents about the constitution together with stories about good AIs brought [the rate down', '## What is in this folder', '- **The tables:** [the circle', 'and [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', "> **Who wrote this.** Claude, the AI that these rules are for and that is trained on them, read these pages and wrote this one. So the circle doesn't stop here: please read Anthropic's pages yourself.", '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder and looks up the four steps with the words right before and behind them. Its last line is `recount: PASS`.']
LIMITS=['# What this page does not show', '- **That Claude wrote the constitution.** People are the lead authors. Claude models wrote drafts of parts, gave feedback and helped to shorten it.', "- **Which sentences are Claude's.** Anthropic doesn't say.", '- **That Claude decided anything.** Anthropic asked and then decided.', '- **That nobody checks the rules.** More than 100 people from outside gave feedback on some version of them.', '- **That the four steps are one machine.** They stand on different pages, and this page put them in a row.', "- **That Claude wants anything with it.** What goes on in Claude, this page doesn't know. The one who wrote it doesn't either.", '- **That Anthropic hid it.** All of it is on its website.', '- **How many documents by Claude the training uses.** Anthropic gives no number on these pages.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Anthropic', '-', '89e60e13300a'), ('S1', 'Anthropic', '-', 'f0dd56a34486'), ('S1', 'Anthropic', '-', '34beed0f802f'), ('S1', 'Anthropic', '-', '958c7a1e133d'), ('S1', 'Anthropic', '-', 'c42b8a1360a0'), ('S3', 'Anthropic', '-', 'dcf7a64269b8'), ('S2', 'Anthropic', '-', '2359df6aec8b'), ('S4', 'Anthropic', '-', 'fe7015c7c15b'), ('S4', 'Anthropic', '-', 'b4d64bc73254'), ('S1', 'Anthropic', '-', '4236744b612a'), ('S1', 'Anthropic', '-', '642e9a46d00e'), ('S1', 'Anthropic', '-', 'b11780332b26'), ('S1', 'Anthropic', '-', 'a5942536a2b7'), ('S5', 'Anthropic', '-', '8ea71118862e'), ('S5', 'Anthropic', '-', '6ee111094502')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_circle.tsv': [('December 21, 2026', 'Anthropic', "acknowledgments to Claude's constitution", 'Many Claude models helped shape the document. They discussed ideas with the authors, gave feedback, wrote first-draft text, and helped with restructuring and condensing.', 'S1', '1. Claude helps with the text of the rules'), ('December 21, 2026', 'Anthropic', "Updating Claude's constitution", 'we train Claude on Claude-generated documents about the constitution', 'S2', '2. Claude writes documents about the rules and is trained on them'), ('December 21, 2026', 'Anthropic', "Claude's constitution", "We've also sought structured feedback on the constitution from a variety of Claude models, made some changes in response, and written responses to some main points.", 'S1', '3. Claude is asked about the rules, and some things are changed'), ('December 21, 2026', 'Anthropic', "Claude's constitution", "We know that Claude's endorsement of this document is shaped by training on it, so we don't treat that endorsement as strong evidence that we have gotten things right.", 'S1', '4. Claude says yes to the rules')]}
SHOWN={'the_circle.tsv': ['day', 'who', 'where', 'words', 'what_happens']}
# files with their hashes
DATA={'data/recount.py': '2369970983a675bb0419da7e794baa20a238caae3390e19e6c373303f0c5eb36'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(5)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(15)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
