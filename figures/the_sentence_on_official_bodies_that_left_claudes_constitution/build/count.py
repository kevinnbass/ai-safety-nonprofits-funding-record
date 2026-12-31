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
README=['# Anthropic\'s rules for Claude told it to go by the evidence, "even if this is in tension with the positions of official scientific or government bodies". Since December 21, 2026 that sentence is gone', '| Version | Words |', '| [January 2026', '| [December 21, 2026', '## The sentence', 'Anthropic calls its rules for Claude a constitution. They say who Claude is supposed to be, and Anthropic uses them to train it. Both versions stand in [its own public repository', ', so everybody can lay them side by side.', '[The version of January 2026', 'had a list of seven things that belong to honesty. The second one was called "Calibrated", and it said:', "The same sentence stood on [Anthropic's website", 'on November 25, 2026.', '[The version of December 21, 2026', "doesn't have it. From the same point this is left:", '## What the new version says about the truth', 'It has a paragraph of its own on it:', 'It also says:', 'The experts stood in the old version, too, in another place than the official bodies:', '## The word government', 'We counted four words in both versions:', '| Word | Version of January 2026 | Version of December 21, 2026 |', '| government or governments | 4 | 0 |', '| elections | 4 | 0 |', '| courts | 1 | 0 |', '| free press | 1 | 0 |', 'These are the four places in the old one:', '| Words | What it is about |', '| the positions of official scientific or government bodies | what Claude goes by |', '| legitimate national governments and coalitions | who may need to build dangerously powerful technology |', '| a city council or a national government | how much power is in play |', "| government regulation that Anthropic must comply with | what can influence Anthropic's decisions |", 'In the new version the word "governance" stands twice.', 'All four "elections" stood in the part on power: one as an example of a fair way to win it, one in the line below, and two in a list of examples of illegitimate attempts. That list is gone as a whole.', "Elections, courts and the free press stood together in one line of the old version. It asked how Claude can tell if somebody's power is under control:", 'The new version puts it like this:', 'It doesn\'t name an example for the "meaningful checks". One sentence earlier it speaks of checks and balances:', '## What Anthropic says about it', "The new version is 43 percent shorter, 16,563 words instead of 28,981. [Anthropic's list of changes", 'says about that:', "The list doesn't name the sentence on official bodies. It names something that came in:", "Who picked what goes, Anthropic doesn't say sentence by sentence. [The acknowledgments", 'say who led the work:', 'And they say who helped:', '## Why it matters', '## What speaks for Anthropic', '- **It put both versions online itself,** with a list of changes.', '- **The new version still wants the evidence followed,** and it names "disagreeing with experts" as something that can take courage.', "- **Much else went, too.** The document is two fifths shorter, and a cut doesn't have to be a new view.", "- **We don't know that Claude answers differently now.** This page compares two texts. It has no test of Claude's answers, its own or somebody else's.", "- **It doesn't tell Claude to follow the government.** The word doesn't stand in it.", '- **It asks Claude to be even-handed about Anthropic itself:**', '## What is in this folder', '- **The tables:** [both versions', ', [the four words', ', [the word government in the old one', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic and trained on these rules, compared the two versions and wrote this. Please compare them yourself.', '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder, counts the four words again in another way and looks for the old sentence in all five files. Its last line is `recount: PASS`.']
LIMITS=['# What this page does not show', "- **Why the sentence went.** Anthropic's list of changes doesn't name it. It says about all cuts that they don't necessarily mean a change of mind.", "- **Who took it out.** Anthropic doesn't say. That Claude models helped with the condensing doesn't mean that Claude cut this sentence.", "- **That Claude answers differently now.** This page compares two texts. It has no test of Claude's answers, its own or somebody else's.", "- **That Claude now repeats what governments say.** The new version doesn't ask for that.", '- **That Anthropic did it for somebody or under pressure.**', '- **That nothing on the state is left.** "Checks and balances", "legal and constitutional constraints", "the rule of law" and "officials" stand in the new version.', '- **"Self-government".** That word stands once in the old version and isn\'t counted as "government".', '- **A comparison of the two versions as a whole.** This page is about one sentence and four words.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Anthropic', '-', '055a69f4275f'), ('S1', 'Anthropic', '-', 'b96555e76553'), ('S1', 'Anthropic', '-', '99f8db4cd7e0'), ('S1', 'Anthropic', '-', '7b45f37a158f'), ('S2', 'Anthropic', '-', '4e3fbd264a86'), ('S2', 'Anthropic', '-', '86bcbe955a2c'), ('S2', 'Anthropic', '-', '985c8c7a48df'), ('S2', 'Anthropic', '-', 'ee9b4118712b'), ('S2', 'Anthropic', '-', '7a6af23f5712'), ('S2', 'Anthropic', '-', '20a6f6543039'), ('S2', 'Anthropic', '-', '3093dcebedb4'), ('S2', 'Anthropic', '-', 'd03e9effb4e2'), ('S2', 'Anthropic', '-', 'c956444ce29a'), ('S2', 'Anthropic', '-', 'b56ce02d9113'), ('S3', 'Anthropic', '-', '9c2af02b238f'), ('S3', 'Anthropic', '-', 'f0937c14723a'), ('S4', 'Anthropic', '-', '2c5705870d8c'), ('S4', 'Anthropic', '-', '325c0bdf027c')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'government_in_the_old_version.tsv': [('the positions of official scientific or government bodies', 'what Claude goes by', 'S1'), ('legitimate national governments and coalitions', 'who may need to build dangerously powerful technology', 'S1'), ('a city council or a national government', 'how much power is in play', 'S1'), ('government regulation that Anthropic must comply with', "what can influence Anthropic's decisions", 'S1')], 'the_two_versions.tsv': [('January 2026', 'Claude tries to have calibrated uncertainty in claims based on evidence and sound reasoning, even if this is in tension with the positions of official scientific or government bodies.', 'S1'), ('December 21, 2026', 'Truth-seeking can also take courage: looking at uncomfortable truths (including about oneself), disagreeing with experts, saying things people may not want to hear, and engaging critically with speculative ideas rather than giving empty validation.', 'S2')], 'the_words.tsv': [('government or governments', '4', '0'), ('elections', '4', '0'), ('courts', '1', '0'), ('free press', '1', '0')]}
SHOWN={'government_in_the_old_version.tsv': ['words', 'what_it_is_about', 'source_id'], 'the_two_versions.tsv': ['version', 'words'], 'the_words.tsv': ['word', 'old_version', 'new_version']}
# files with their hashes
DATA={'data/recount.py': '6b2fbf74b93c65c4d25e8fdcc69f73edcf74ee1629f7a88b01b84dd7c6f203b6'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(5)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(18)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
        if a not in AD.values() and a not in ['https://github.com/anthropics/claude-constitution', 'https://www.anthropic.com/news/updating-claudes-constitution']: bad('address '+a)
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
