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
README=['# Joe Carlsmith of Anthropic wants us to be able to slow AI down, and he wrote that the people with that power could use it "to pursue their self interest or their ideological agendas under the guise of safety"', '| Day | Who | Where | Words |', '| March 19, 2026 | Joe Carlsmith | [his website, on the powers for it', '| March 19, 2026 | Joe Carlsmith | [his website, the next sentence', '| March 19, 2026 | Joe Carlsmith | [his website, on what it takes to be sure', '| November 30, 2026 | Dario Amodei | [his website, on what the government should be able to do', "| December 21, 2026 | Anthropic | [Claude's constitution, on who wrote it", '## What he wrote on the powers', 'On March 19, 2026 Joe Carlsmith put [a long essay on his website', ', "On restraining AI development for the sake of safety". At the beginning he says:', '"Capability restraint" is his word for slowing AI down or stopping it:', 'In a list of ways in which that could do harm stands a point called "Abuse". This is all of it:', '## What worries him more, and what less', 'What worries him most is power in one place:', 'Rules at home worry him less. He names the offices that test planes, food and drugs, and he writes:', "He'd even want a law like that himself:", '## On watching it', 'Watching the chips could hold for some years, he thinks:', 'For decades it may not be enough, because the programs get better and need fewer chips:', 'On what it would take to be sure that nobody works on it in secret, he writes:', '## On the movements', 'He believes that most of these people mean what they say:', '## What he wants', "He's for it, with his eyes open:", 'Against the abuse he names a few things that could help:', 'And AI without any restraint is dangerous to him, too:', '## What the head of Anthropic asks for', 'On November 30, 2026 [Dario Amodei', ', who runs Anthropic, wrote:', "That's a power for the government at home, the kind that worries Carlsmith less and that he'd want himself. Carlsmith wrote his essay eight months before.", "Amodei doesn't want to stop AI. In the same essay he writes:", '## Who he is', '[His website', 'says today:', 'And [the acknowledgments', "to Claude's new rules say:", 'What he wrote about Anthropic before he started there is [on another page', '## What is in this folder', '- **The tables:** [the five passages', 'and [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read these pages and wrote this. Please read them yourself.', '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder and looks up the five passages with the words right before and behind them. Its last line is `recount: PASS`.']
LIMITS=['# What this page does not show', '- **That somebody is abusing such a power.** He writes about what could happen.', "- **That he means Anthropic, Dario Amodei or a certain group.** In the passage on abuse he names nobody. In another part of the essay he speaks of an older plan of Amodei's, from 2024.", "- **That he's against slowing AI down.** He wants us to be able to do it.", "- **That he answers Amodei's essay of November 2026.** His own is older. This page put the two next to each other.", "- **That he's against rules at home.** He wants some, and they worry him less than power in one place or a regime for the whole world.", '- **That he wants the surveillance that he describes.** It scares him.', '- **What he thinks about it today.** The essay stood on his website on December 25, 2026.', '- **What he reads aloud in his podcast.** This page goes by the printed essay.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Joe Carlsmith', '-', '941e1eff730f'), ('S1', 'Joe Carlsmith', '-', '808ceba65827'), ('S1', 'Joe Carlsmith', '-', 'abd0675e927d'), ('S1', 'Joe Carlsmith', '-', '5554a44775b1'), ('S1', 'Joe Carlsmith', '-', '8e27bee0d139'), ('S1', 'Joe Carlsmith', '-', '776c1c5ba11b'), ('S1', 'Joe Carlsmith', '-', 'a202dd24eecf'), ('S1', 'Joe Carlsmith', '-', 'd8d882084b18'), ('S1', 'Joe Carlsmith', '-', 'ca0d23a61f4e'), ('S1', 'Joe Carlsmith', '-', '00c27674d040'), ('S1', 'Joe Carlsmith', '-', '1d8bab07c5f3'), ('S1', 'Joe Carlsmith', '-', 'c79b61375498'), ('S1', 'Joe Carlsmith', '-', '3411b800cc0f'), ('S1', 'Joe Carlsmith', '-', '1c2348bbe633'), ('S1', 'Joe Carlsmith', '-', 'c9fcb8b49e5e'), ('S1', 'Joe Carlsmith', '-', 'dc744adf3270'), ('S1', 'Joe Carlsmith', '-', 'd32e7e1b9d85'), ('S1', 'Joe Carlsmith', '-', 'db7d7f99d91f'), ('S1', 'Joe Carlsmith', '-', '4f3c1ad69a7c'), ('S1', 'Joe Carlsmith', '-', '8e74a4ab3fc2'), ('S1', 'Joe Carlsmith', '-', '939b7f074ce6'), ('S1', 'Joe Carlsmith', '-', '850133778a7f'), ('S1', 'Joe Carlsmith', '-', '552dad430b17'), ('S2', 'Dario Amodei', '-', 'abaca4c11305'), ('S2', 'Dario Amodei', '-', 'f6ee939d5fe2'), ('S2', 'Dario Amodei', '-', '99a3ae8cc3c0'), ('S3', 'Anthropic', '-', '2c5705870d8c'), ('S4', 'Joe Carlsmith', '-', '30ce108c9c8e')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'what_he_wrote.tsv': [('March 19, 2026', 'Joe Carlsmith', 'his website, on the powers for it', 'A related concern is that the powers vested in a given restraint regime will be extremely ripe for abuse.', 'S1'), ('March 19, 2026', 'Joe Carlsmith', 'his website, the next sentence', 'This is closely connected to the concerns about concentrations of power I described above, but abuse can take other forms as well – e.g., the actors so empowered using the relevant power to pursue their self interest or their ideological agendas under the guise of safety, without the relevant abuse tipping over into something that looks more like paradigm authoritarianism.', 'S1'), ('March 19, 2026', 'Joe Carlsmith', 'his website, on what it takes to be sure', "What's more, if we try to actually imagine the sorts of approaches to monitoring and enforcement that would be required to become highly confident that no such illicit projects are occurring (even within some domestic sphere, let alone in the context of a foreign adversary or all around the world) the required surveillance apparatus (even modulo AI-powered privacy preservation) quickly becomes extremely scary in itself – much scarier, indeed, than the sorts of (already at-least-somewhat scary) mechanisms required for effective compute governance.", 'S1'), ('November 30, 2026', 'Dario Amodei', 'his website, on what the government should be able to do', 'The government should have the ability to block both commercial model releases and internal frontier training/deployments if they present an unacceptable risk to the public, although such decisions should be subject to a well-defined administrative process to avoid arbitrary, secretive judgement calls.', 'S2'), ('December 21, 2026', 'Anthropic', "Claude's constitution, on who wrote it", 'Joe Carlsmith led the writing and revision of the December 2026 version.', 'S3')]}
SHOWN={'what_he_wrote.tsv': ['day', 'who', 'where', 'words']}
# files with their hashes
DATA={'data/recount.py': '9b9d28769aa44ad60714e20e7cd4b1724d5ff1840a9cd5e2d5b28b649b76eaf9'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(4)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(28)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
