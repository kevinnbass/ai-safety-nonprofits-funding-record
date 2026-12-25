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
README=['# A list for AI safety donors calls a "', '" "arguably the most important organization to fund in this space". It doesn\'t say which one', '| Day | What | In the words of the paper |', '| November 25, 2026 | The list comes out | "', '| November 26, 2026 | Our copy of the whole list | "arguably the most important organization to fund in this space" |', '| December 25, 2026 | The forum has it no longer | "Please read the rest of this post" |', '| December 25, 2026 | The Google Doc has it, still without a name | "', '## The list', 'On November 25, 2026 [a list of groups', 'came out on the forum of the effective altruists. Its title is "AI safety grassroots work needs funding and volunteers", and it stood there under "Funding Strategy Week" and "Giving Season (2026)". It says who made it:', "What it's for:", 'What it means by grassroots:', '## The first line', 'The part with the groups begins with this:', 'Right behind it, on top of the "Larger-scale US grassroots orgs", stands this line, whole and with its brackets:', 'And under it this, whole. "Vael" is Vael Gates, who made the list:', 'The next group on the list is Humans in Control.', '## All the others have a name', '| Part of the list | Group | What it says it could use |', '| Larger, United States | [no name] | - |', '| Larger, United States | Humans in Control | about $14 million in 2027 |', '| Larger, United States | Irreplaceable | - |', '| Larger, United States | Firewall | - |', '| Larger, United States | Eko | - |', '| Larger, United States | PauseAI US | - |', '| Larger, United States | Stop the AI Race | - |', '| Larger, United States | ControlAI | $50 million a year |', '| Larger, United States | Torchbearer Community | - |', '| Larger, United States | AI Safety Awareness Project | - |', '| Smaller, United States | American Shield | $20 million a year |', '| Smaller, United States | People for a Pause | at least $2 million in nine months |', '| Smaller, United States | Massachusetts AI Action Network | $533,000 for 2027 |', '| Smaller, United States | Sapiens First | $2.5 million in 2027, up to $9.3 million |', '| Smaller, United States | Evitable | $2 million in 2027, up to $10 million |', '| Outside the United States | PauseAI UK | - |', '| Outside the United States | PauseAI Global | - |', 'The sums are what the groups say themselves. The list doesn\'t say that the unnamed group gets money already or that it has asked for any. It says that it\'s worth it. It also doesn\'t say what the "AI safety priorities" are that this group supports.', "One more group on the list has leaders on the right. That's American Shield in Texas, and it stands there with its name:", '## Who gets to know', 'Donors can ask, by the line above. The list says it a second time, for all groups:', 'Nothing here says whether the group tells its own members.', '## Where the list is now', "It isn't on the forum anymore. [The page there", 'now has the beginning of the text and this line:', 'The reason stands in a footnote:', 'So the lawyers were worried about the links to other websites. The footnote says nothing about the unnamed group. [LessWrong', 'has the same short version.', 'In [the Google Doc', 'the list was public on December 25, 2026, and the line was still there without a name:', 'Our copy of the list as it stood on the forum is from November 26, 2026, the day after it came out.', '## Who made it', 'Vael Gates founded Humans in Control, a group that wants [the most powerful AI frozen', "By the list Gates doesn't work there anymore, but is still on its board. The list says that, too. The second author has no name.", '## What speaks for them', '- **The list is public.** Everybody could read that there is such a group, and the list now has a link for everybody.', '- **They give a reason.** AI safety needs both parties, and so they want groups on both sides.', '- **Donors and groups often want to stay unnamed.** Maybe this group asked for it. Maybe it tells its members everything.', "- **Conservatives worry about AI, too.** They don't need anybody's money for that.", "- **The lawyers' worry was about links.**", '## What is in this folder', '- **The tables:** [the groups', ', [the days', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read these papers and wrote this. Many groups on the list are against what companies like Anthropic do. Please read them yourself.', '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder, looks up what stands first on the list and counts the groups with a name again. Its last line is `recount: PASS`.']
LIMITS=['# What this page does not show', "- **Which group it is.** We don't know, and we don't guess. Please don't put a name on it without a paper.", "- **That the group takes money from AI safety donors.** The list says that they should give. It doesn't say that somebody has.", "- **That the group knows that it's on the list,** or that it asked to stay unnamed.", "- **That its members don't know.** Maybe it tells them.", '- **That the lawyers acted because of this line.** They were worried about links.', '- **That the list was hidden.** It moved to a Google Doc with a public link. We read that one on December 25, 2026. It may change.', '- **What "AI safety priorities" means there.** The list doesn\'t say.', '- **That all of it is checked.** The list says that most groups wrote their own entries and that nobody has verified them.', '- **That a conservative who worries about AI is paid for it.**']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'the list', '-', '0c9ff4ab9b1a'), ('S1', 'the list', '-', '614be030c261'), ('S1', 'the list', '-', '5e893cedeb6e'), ('S1', 'Vael Gates', '-', '047a380eb36c'), ('S1', 'Vael Gates', '-', 'a07927ee92cf'), ('S1', 'the list', '-', 'c5be8ee9f417'), ('S1', 'the list', '-', '6c020969bf63'), ('S1', 'the list', '-', '9bcd0594e7f9'), ('S1', 'Vael Gates', '-', '2fad460ac58c'), ('S1', 'Vael Gates', '-', 'e74beb3359d1'), ('S1', 'Vael Gates', '-', 'd533e125af27'), ('S2', 'Vael Gates', '-', 'a05730c620ca'), ('S2', 'Vael Gates', '-', '8ce1c3dc2edb'), ('S3', 'the list', '-', '9bcd0594e7f9'), ('S3', 'Vael Gates', '-', '7978b576164b'), ('S5', 'Humans in Control', '-', '801b4c52d5c4')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_days.tsv': [('November 25, 2026', 'The list comes out', '[Large conservative grassroots organization supporting AI safety priorities]', 'S1'), ('November 26, 2026', 'Our copy of the whole list', 'arguably the most important organization to fund in this space', 'S1'), ('December 25, 2026', 'The forum has it no longer', 'Please read the rest of this post', 'S2'), ('December 25, 2026', 'The Google Doc has it, still without a name', '[Large conservative grassroots organization supporting AI safety priorities]', 'S3')], 'the_groups.tsv': [('Larger, United States', '[no name]', '-'), ('Larger, United States', 'Humans in Control', 'about $14 million in 2027'), ('Larger, United States', 'Irreplaceable', '-'), ('Larger, United States', 'Firewall', '-'), ('Larger, United States', 'Eko', '-'), ('Larger, United States', 'PauseAI US', '-'), ('Larger, United States', 'Stop the AI Race', '-'), ('Larger, United States', 'ControlAI', '$50 million a year'), ('Larger, United States', 'Torchbearer Community', '-'), ('Larger, United States', 'AI Safety Awareness Project', '-'), ('Smaller, United States', 'American Shield', '$20 million a year'), ('Smaller, United States', 'People for a Pause', 'at least $2 million in nine months'), ('Smaller, United States', 'Massachusetts AI Action Network', '$533,000 for 2027'), ('Smaller, United States', 'Sapiens First', '$2.5 million in 2027, up to $9.3 million'), ('Smaller, United States', 'Evitable', '$2 million in 2027, up to $10 million'), ('Outside the United States', 'PauseAI UK', '-'), ('Outside the United States', 'PauseAI Global', '-')]}
SHOWN={'the_days.tsv': ['day', 'what', 'words'], 'the_groups.tsv': ['part_of_the_list', 'group']}
# files with their hashes
DATA={'data/recount.py': '2014482f06fbbe3f40aa62b20d61fdebd9b376db84ca430ea4368f9eb325b628'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(5)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(16)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
