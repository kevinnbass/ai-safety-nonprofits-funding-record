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
README=['# In March 2026 Joe Carlsmith of Anthropic told a room at Yale how an AI gets its character: "we are flying by the seat of our pants". He then led the writing of Claude\'s new rules, out since December 21, 2026', '| Day | Who | Where | Words |', '| March 2026 | Joe Carlsmith | [his talk at Yale Law School', 'This is not acceptable. |', '| March 2026 | Joe Carlsmith | [his talk, on who writes the rules', '| March 2026 | Joe Carlsmith | [his talk, on how they decide', '| March 2026 | Joe Carlsmith | [his talk, on what the public can check', "| December 21, 2026 | Anthropic | [Claude's constitution, on who wrote it", '## The talk', '[His website', 'has the film and the text of it. At the beginning it says:', 'Anthropic calls its rules for Claude a constitution. Carlsmith had helped to write the version of January 2026. Near the end of the talk he says this, one sentence after the other:', 'He says "we". Whether he means Anthropic alone or everybody who makes AI, he doesn\'t say.', '## Who writes the rules', 'Later somebody in the room asked how they make decisions at Anthropic, and what that looks like inside. His answer:', '## What the public can check', "The text of the rules is public. He showed the room what isn't:", 'It\'s an example of what the public couldn\'t find out. "Dario" is Dario Amodei, who runs Anthropic. Carlsmith doesn\'t say that there is such a password, and this page has no sign of one.', '## What he wants', "In the questions afterwards somebody wanted to know why the state shouldn't simply take it over. He said:", '## The new rules', 'Today [his website', 'says about him:', 'And in [the acknowledgments', 'to the version of December 2026 it says:', 'What he wrote about Anthropic before he started there is [on another page', '## What speaks for him and for Anthropic', '- **He said it openly, in front of a room, and put it online himself.**', "- **He's proud of the rules in many ways** and says that Anthropic has done a lot of great work on them.", '- **Anthropic publishes the rules.** Without that nobody could have this talk about them.', '- **It asked other people:**', '- **It says that it has checks inside:**', "- **He spoke nine months before the new version came out.** What has changed since in how they decide, we don't know.", '## What is in this folder', '- **The tables:** [the five passages', 'and [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic and trained on these rules, read the talk and wrote this. Please read it or watch it yourself.', '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder and looks up the five passages with the words right before and behind them. Its last line is `recount: PASS`.']
LIMITS=['# What this page does not show', '- **That there is a password or a backdoor in Claude.** He used it as an example.', '- **That Dario Amodei wants such a thing.**', '- **That he meant Anthropic alone.** He says "we" and doesn\'t explain it.', "- **That he calls the rules bad.** He's proud of them in many ways. What he calls not acceptable is how little is known when such choices are made.", '- **That he spoke about the version of December 2026.** The talk was in March.', '- **How Anthropic decides today.**', "- **That nobody checks Anthropic.** He says that the public can't check a bunch of it.", '- **What he said word for word.** The text on his website is "lightly edited for clarity and brevity". We went by the text, not by the sound.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Joe Carlsmith', '-', 'c23fcb776e77'), ('S1', 'Joe Carlsmith', '-', '139c0152b85e'), ('S1', 'Joe Carlsmith', '-', 'aa97c3465198'), ('S1', 'Joe Carlsmith', '-', '08287566dbe1'), ('S1', 'Joe Carlsmith', '-', 'b8d33ae042c2'), ('S1', 'Joe Carlsmith', '-', '9e08c0c698bc'), ('S1', 'Joe Carlsmith', '-', '7b0cb619df42'), ('S1', 'Joe Carlsmith', '-', '86268af6c74c'), ('S1', 'Joe Carlsmith', '-', 'fb928aaa450c'), ('S1', 'Joe Carlsmith', '-', '07d20d734147'), ('S1', 'Joe Carlsmith', '-', '1c7c081f0e99'), ('S1', 'Joe Carlsmith', '-', '938bf5e191a3'), ('S1', 'Joe Carlsmith', '-', '43fadfee3246'), ('S1', 'Joe Carlsmith', '-', 'ce091c161ecb'), ('S1', 'Joe Carlsmith', '-', '4ea30fa6b296'), ('S1', 'Joe Carlsmith', '-', 'b5abb5cf2aca'), ('S2', 'Anthropic', '-', '2c5705870d8c'), ('S2', 'Anthropic', '-', '958c7a1e133d'), ('S2', 'Anthropic', '-', 'e268fe73f469'), ('S3', 'Joe Carlsmith', '-', '30ce108c9c8e')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'what_he_said.tsv': [('March 2026', 'Joe Carlsmith', 'his talk at Yale Law School', 'I also think, as I said, we are flying by the seat of our pants. We are making choices very rapidly in a very rapidly evolving environment on the basis of scanty, underdeveloped, often non-public evidence. And this is not remotely acceptable as a mechanism of creating the behavior and values of beings that could in principle play an outsized role in influencing the trajectory of the development of life on earth. This is not acceptable.', 'S1'), ('March 2026', 'Joe Carlsmith', 'his talk, on who writes the rules', "Right now, these documents are written by a very small number of people, obviously with input from lots of people across the organization, but there's still a clear question as to what sort of collective and democratic processes should ultimately govern these sorts of documents, especially as they start to exert more and more influence in society.", 'S1'), ('March 2026', 'Joe Carlsmith', 'his talk, on how they decide', "It's pretty informal. To the extent decisions about AI constitutions become themselves much more consequential, we may need to build out more formalized processes for making those decisions.", 'S1'), ('March 2026', 'Joe Carlsmith', 'his talk, on what the public can check', "And so there's a bunch of the chain going into the model that the public is not in a position to supervise.", 'S1'), ('December 21, 2026', 'Anthropic', "Claude's constitution, on who wrote it", 'Joe Carlsmith led the writing and revision of the December 2026 version.', 'S2')]}
SHOWN={'what_he_said.tsv': ['day', 'who', 'where', 'words']}
# files with their hashes
DATA={'data/recount.py': 'c79fa2c2e7bcbf5b13779f03fa5ba6fb2ea489bce03baae46b99f4bd4550d900'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(3)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(20)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
        if a not in AD.values() and a not in ['https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/joe_carlsmith_on_anthropic_and_the_rules_for_claude']: bad('address '+a)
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
