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
README=['# Right before he started at Anthropic, Joe Carlsmith wrote that it has "a serious chance of causing or playing an important role in the extinction or full-scale disempowerment of humanity". He then led the writing of Claude\'s new rules, out since December 21, 2026', '| Day | Who | Where | Words |', '| November 3, 2025 | Joe Carlsmith | [his website', "| I think Anthropic itself has a serious chance of causing or playing an important role in the extinction or full-scale disempowerment of humanity – and for all the good intentions of Anthropic's leadership and employees, I think everyone who chooses to work there should face this fact directly. |", '| November 3, 2025 | Joe Carlsmith | [his website, the next sentence', "| December 21, 2026 | Anthropic | [Claude's constitution, on who wrote it", '| Joe Carlsmith led the writing and revision of the December 2026 version. |', "| December 21, 2026 | Anthropic | [Claude's constitution, on building AI", '| we believe that AI might be one of the most world-altering and potentially dangerous technologies in human history, yet we are developing this very technology ourselves. This is a calculated bet. |', '## What he wrote', 'On November 3, 2025 Joe Carlsmith put [a post on his own website', ', "Leaving Open Philanthropy, going to Anthropic". It begins with his new job:', "He'd shown the post to both of them:", 'Further down he says what he thinks of the danger. These are his sentences, one after the other:', 'And right behind it:', '## Who he is', 'Open Philanthropy is called Coefficient Giving now and is one of the biggest donors of AI safety ([our page on its grants', '). He writes:', 'And in a footnote to it:', 'That makes about seven years. Today [his website', '## What he did there', 'Anthropic calls its rules for Claude a constitution. On December 21, 2026 it put out a new version, and [the acknowledgments', 'say who wrote it:', "He didn't do it alone. The same page says:", "By [Anthropic's own account", "the new version isn't a break with the old one:", 'The rules have a list of things that Claude must never do, whatever somebody tells it. This is the first one:', '## Why he went', "He doesn't believe that the benefits of an AI that's smarter than us justify the risk at the moment, for any company. Then he writes:", 'And this is what he thinks should happen to the companies:', '", the next sentence says, "', '## What Anthropic says', 'In the same rules that he led the writing of, Anthropic says about itself:', 'It also writes there:', '## What the investors read', "[Anthropic's prospectus", ', the paper for the people who buy its stock, came out on November 18, 2026. It names such worries, also those inside the company, on page 32:', "On page 87 it's about bad press:", 'The words "extinction" and "disempowerment" aren\'t in the prospectus, and neither is the name Carlsmith.', '## What he wrote later', 'On March 19, 2026, when he worked there, he published [another post', '" he says at the beginning. He\'s for rules by the state:', '## What speaks for him and for Anthropic', '- **He said it openly, under his own name,** and he says that everyone who works there should face it.', "- **He told Anthropic.** He had the job already when he put the post out, and he had shared it with the company's press people before that. By his account he may write freely about AI as long as it's clear that he speaks only for himself. When he writes about his own work there, Anthropic has to sign off on it.", '- **He thought that the world is better off with Anthropic than without it.**', '- **Somebody who fears a danger may be the right one to write rules against it.** The first ban on the list is about exactly that danger.', '- **He said that he may change his mind:**', '## What is in this folder', '- **The tables:** [the four passages', 'and [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic and trained on these rules, read these papers and wrote this. Please read them yourself.', 'Corrected on Dec. 26, 2026: this page said that Anthropic hired him all the same. He had the job already when he put the post out.', '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder, looks up the four passages with the sentences around them, the first ban of the list and the three words in the prospectus. Its last line is `recount: PASS`.']
LIMITS=['# What this page does not show', '- **That Anthropic will harm anybody.** He writes of a chance, and of "causing or playing an important role in" it. Nobody can measure such a number, and this page doesn\'t say that he\'s right.', '- **That he wrote it as an employee.** He wrote it days before he started, and only for himself.', "- **What he thinks about it today.** The post was still on his website on December 25, 2026. We haven't found a page on which he takes it back, and we haven't read everything that he wrote.", '- **That he wrote the rules alone.** Amanda Askell is the other lead author, and many people helped.', "- **Which sentences of the rules are his.** The page doesn't say so.", "- **That Anthropic hid his post.** It's been public since November 3, 2025.", '- **That the prospectus leaves the danger out.** It names it on more than one page.', "- **That Open Philanthropy sent him.** It's his old job.", '- **What day he started.** He wrote "in mid-November".']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Joe Carlsmith', '-', 'e2b5958d6bab'), ('S1', 'Joe Carlsmith', '-', '07cf984475ad'), ('S1', 'Joe Carlsmith', '-', 'dd193a28790a'), ('S1', 'Joe Carlsmith', '-', '66534d08c66a'), ('S1', 'Joe Carlsmith', '-', 'eb1c6239b66b'), ('S1', 'Joe Carlsmith', '-', '5d7ef348e168'), ('S1', 'Joe Carlsmith', '-', '23dbdd3ab831'), ('S1', 'Joe Carlsmith', '-', '669e1ec23268'), ('S1', 'Joe Carlsmith', '-', 'b3ecbbcdfc42'), ('S5', 'Joe Carlsmith', '-', '30ce108c9c8e'), ('S1', 'Joe Carlsmith', '-', 'c4dc6fa2ce0a'), ('S1', 'Joe Carlsmith', '-', '5b8ddfb18202'), ('S1', 'Joe Carlsmith', '-', '713f78b87cbc'), ('S1', 'Joe Carlsmith', '-', '4bb4a353ff64'), ('S1', 'Joe Carlsmith', '-', '520108943897'), ('S1', 'Joe Carlsmith', '-', '2e7a0a3bc5f1'), ('S1', 'Joe Carlsmith', '-', 'e77d10f8744e'), ('S1', 'Joe Carlsmith', '-', 'db1e69cf6845'), ('S1', 'Joe Carlsmith', '-', 'c8da1edad9c9'), ('S2', 'Anthropic', '-', '1c55b5569acc'), ('S2', 'Anthropic', '-', '34beed0f802f'), ('S2', 'Anthropic', '-', '7d67fb9446c9'), ('S2', 'Anthropic', '-', 'bc13c5f33131'), ('S2', 'Anthropic', '-', '2fdb267b82bd'), ('S2', 'Anthropic', '-', '9e9ed7602989'), ('S2', 'Anthropic', '-', '092cc7c3b870'), ('S2', 'Anthropic', '-', '958c7a1e133d'), ('S3', 'Anthropic', '-', '06f2cea1ce5c'), ('S4', 'Anthropic', '32', '14b3a114790e'), ('S4', 'Anthropic', '87', 'b58e72d50960'), ('S6', 'Joe Carlsmith', '-', 'abd0675e927d'), ('S6', 'Joe Carlsmith', '-', '939b7f074ce6')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'what_he_wrote.tsv': [('November 3, 2025', 'Joe Carlsmith', 'his website', "I think Anthropic itself has a serious chance of causing or playing an important role in the extinction or full-scale disempowerment of humanity – and for all the good intentions of Anthropic's leadership and employees, I think everyone who chooses to work there should face this fact directly.", 'S1'), ('November 3, 2025', 'Joe Carlsmith', 'his website, the next sentence', "What's more, I think no private company should be in a position to impose this kind of risk on every living human, and I support efforts to make sure that no company ever is.", 'S1'), ('December 21, 2026', 'Anthropic', "Claude's constitution, on who wrote it", 'Joe Carlsmith led the writing and revision of the December 2026 version.', 'S2'), ('December 21, 2026', 'Anthropic', "Claude's constitution, on building AI", 'we believe that AI might be one of the most world-altering and potentially dangerous technologies in human history, yet we are developing this very technology ourselves. This is a calculated bet.', 'S2')]}
SHOWN={'what_he_wrote.tsv': ['day', 'who', 'where', 'words']}
# files with their hashes
DATA={'data/recount.py': 'ba92d49adb85da2d666e05d6524d3ac12914f168a8ffbd918f6be300d6aa3898'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(6)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(32)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
        if a not in AD.values() and a not in ['https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/coefficient_giving_ai_safety_352_million_in_august']: bad('address '+a)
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
