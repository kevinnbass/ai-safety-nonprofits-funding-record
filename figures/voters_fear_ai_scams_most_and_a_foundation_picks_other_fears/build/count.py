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
README=['# American voters told a foundation what worries them most about AI: scams. The foundation wrote that stopping them "does nothing for the wider fight for responsible AI" and picked three other worries', "This is about one article. Two people of the Seismic Foundation, Philip Trippenbach and Isabella Scala, wrote it on December 15, 2026, on [the foundation's own blog", '. In summer 2026 the foundation had asked voters all over the country what worries them about AI, in "', '". The foundation says about itself: "', '" ([its page', '## The poll', '| Place | The worry | Number | Picked |', '| 1 | AI being used to deceive, manipulate, or scam people | 41 | no |', "| 2 | AI eroding people's ability to think critically or deeply | 29 | **yes** |", "| 3 | AI upending the economy and taking a large number of people's jobs | 28 | no |", '| 4 | That we lose control of AI with a catastrophic impact on humanity | 23 | no |', '| 5 | AI exposing children to predators, surveillance, and apps built to manipulate | 22 | **yes** |', '| 6 | AI making important decisions about my money, my healthcare, or my benefits | 22 | no |', '| 7 | AI making the rich richer at the expense of the rest of us | 18 | **yes** |', '| 8 | AI replacing and endangering real connection in families and relationships | 18 | no |', "The words of the eight worries are the foundation's. They and the numbers stand in a chart that is a picture ([the chart", '). Claude read it by eye, and a program measured the bars. The chart doesn\'t say what the numbers are a share of. "Picked" is ours: these are the three that the article goes on with.', '## How three were picked', 'The article asks a question and answers it:', 'On scams:', 'On jobs and on losing control of AI:', 'And on the three:', 'Right behind it: "', 'For the sixth and the eighth worry, decisions on money and care and connection in families, the article gives no reason of their own. It only says: "', '## Why parents come first', 'One of the four is that somebody listens to you. The article has an example:', 'Then it says about the parents: "', '" That\'s a sentence on what these parents worry about. It doesn\'t say that the foundation wants something else than what it tells them.', '## The raw material', 'The three groups are parents, mostly young people, often in low-prestige jobs, whom the article calls the Precariat, and educated professionals. The article says what fits each of them, too. For the second group: "', '## The ads in Utah', 'On December 10, 2026, five days before the article, [a release', 'came out: "', '" The subtitle says who\'s behind it: "', '". And the website for the parents: "', '". We have [a page on that campaign', 'and on an older test of the foundation.', '## What speaks for the foundation', '- **It gives its reason,** and it stands in the same sentence: fraud is already illegal.', "- **The article says all of this in the open,** on the foundation's own blog.", "- **Two of the three aren't small worries.** Clear thinking came second. Children came fifth, one point behind losing control of AI.", "- **It left out the end of the world, too.** Losing control of AI isn't one of the three.", '- **Most people it asked want rules.** "', '- **Every campaign looks for the words that work.** After the survey, more people were for rules. The article says: "', '- **The tables:** [the eight worries', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read the article and wrote this page. Rules for AI companies would be rules for Anthropic. Please read the article yourself, it takes five minutes.', '## Check it', 'python3 -IB build/count.py --check', 'It holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The chart is a picture, so please look at that one yourself.']
LIMITS=['# What this page does not show', "- **That the foundation doesn't care about scams or about children.** It doesn't say that. It says what it can build a movement on.", "- **That the article is a plan for the ads in Utah.** It doesn't mention them. We only have the days and the names.", '- **That the ads came out of this poll.** No paper that we have says so.', '- **That "raw material" was meant as an insult.** That\'s the article\'s word for three groups of voters.', "- **Who paid for the poll.** The article doesn't say.", "- **What the numbers are a share of.** The chart doesn't print it.", "- **What's in the full report.** It has more pages than the article, and we haven't used it. The foundation gives it away on [its page", "- **That stopping scams is easy or that the law is enough.** That's what the argument is about, and this page doesn't settle it.", "- **The cloned voice in our post** is an example of ours for the first worry on the list. It's no case out of the article.", "- **That Anthropic pays for this foundation.** We haven't found a paper that says so."]
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', "the Seismic Foundation's article", '-', 'd321d4d57cbe'), ('S1', "the Seismic Foundation's article", '-', '3789b442f4e2'), ('S1', "the Seismic Foundation's article", '-', '5edb7413e358'), ('S1', "the Seismic Foundation's article", '-', 'e38b770afa8a'), ('S1', "the Seismic Foundation's article", '-', 'de4afc3a474c'), ('S1', "the Seismic Foundation's article", '-', 'c23f32172d22'), ('S1', "the Seismic Foundation's article", '-', 'ea3175039981'), ('S1', "the Seismic Foundation's article", '-', '92b03a8f5ea3'), ('S1', "the Seismic Foundation's article", '-', '0919e5487241'), ('S1', "the Seismic Foundation's article", '-', '1aab6d6121c1'), ('S1', "the Seismic Foundation's article", '-', 'f49c7c23675b'), ('S1', "the Seismic Foundation's article", '-', '32e6b8ebf385'), ('S1', "the Seismic Foundation's article", '-', '8eaba367767e'), ('S1', "the Seismic Foundation's article", '-', '18e3457c4620'), ('S3', 'the Seismic Foundation on itself', '-', 'e7c26447239a'), ('S4', 'the release of December 10, 2026', '-', 'e6e0ea3f51f5'), ('S4', 'the release of December 10, 2026', '-', 'cb45f3736186'), ('S4', 'the release of December 10, 2026', '-', '6846eaab283d')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_eight_worries.tsv': [('1', 'AI being used to deceive, manipulate, or scam people', '41', 'no'), ('2', "AI eroding people's ability to think critically or deeply", '29', 'yes'), ('3', "AI upending the economy and taking a large number of people's jobs", '28', 'no'), ('4', 'That we lose control of AI with a catastrophic impact on humanity', '23', 'no'), ('5', 'AI exposing children to predators, surveillance, and apps built to manipulate', '22', 'yes'), ('6', 'AI making important decisions about my money, my healthcare, or my benefits', '22', 'no'), ('7', 'AI making the rich richer at the expense of the rest of us', '18', 'yes'), ('8', 'AI replacing and endangering real connection in families and relationships', '18', 'no')]}
SHOWN={'the_eight_worries.tsv': ['place', 'worry', 'number', 'picked']}
# files with their hashes
DATA={}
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
        if a not in AD.values() and a not in ['https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/they_tested_which_ai_fear_moves_people_and_the_end_of_the_world_came_in_last']: bad('address '+a)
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
