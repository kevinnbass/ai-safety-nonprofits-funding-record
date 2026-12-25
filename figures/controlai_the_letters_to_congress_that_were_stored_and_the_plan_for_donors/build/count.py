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
README=['# ControlAI got people to write to Congress, and for months most of those messages were "stored but not delivered". It said sorry in July. Its front page counts over 230,000 messages, with no word on the late ones', '| Page | Messages, more than | A note on the late ones? | In the words of the page |', '| [Post of March 6, 2026', '| 160,000 | yes | "', '| [Post of March 12, 2026', '| 160,000 | yes | "', '| [Post of March 19, 2026', '| 160,000 | yes | "', '| [Post of April 2, 2026', '| 160,000 | yes | "', '| [The plan, April 20, 2026', '| 200,000 | yes | "', '| [Post of April 23, 2026', '| 200,000 | yes | "', '| [Post of November 6, 2026', '| 200,000 | no | "', '| [The page About Us, December 25, 2026', '| 200,000 | no | "', '| [The page Our Work in the US, December 25, 2026', '| 200,000 | no | "', '| [Front page, December 25, 2026', '| 230,000 | no | "', 'The front page and the posts count messages to lawmakers in all countries where ControlAI works, most of them in the US. The two pages "About Us" and "Our Work in the US" count the federal lawmakers of the US alone.', '## What happened', "ControlAI is a group that wants superintelligence banned all over the world, because it's afraid that it could lead to human extinction. It has a tool on the internet with which people can write to their lawmakers in about a minute.", 'In [its newsletter of July 9, 2026', 'it told its readers this, under the headline "An issue with our US contact-lawmaker tool":', 'The note under its old posts says that it was most of what people sent in the last few months before:', 'On December 25, 2026 we read all 212 pages that its website lists in its own [list of pages', '. Seven of them speak of the late letters: the newsletter of July 9 and the six posts with the note. No page says whether they arrived.', '## The front page', "[ControlAI's front page", 'said this on December 25, 2026:', 'There\'s no word there on the late letters. There\'s none on ["About Us"', 'and on ["Our Work in the US"', 'either, and none in [the post of November 6, 2026', '. In July ControlAI had written that it\'s updating its figures "in posts". Whether the late messages are in the numbers of today, no page says.', '## The plan', 'One of the six notes stands under [a plan for donors', 'of April 2026, "Preventing extinction from ASI on a $50M yearly budget". ASI means artificial superintelligence. It hangs on two sentences about the tool, as note [^25]:', 'It stands in [the copy on LessWrong', ', too, and it stood there on [November 25, 2026', '. The plan asks for $50 million a year:', '| What | Number | In the words of the plan |', '| budget for a year | $50 million | "', '| ads | $16 million | "', '| views of the ads in the US | 2 billion | "', '| supporters within a year | 2 million | "', '| gifts from one person, from | $100,000 | "', 'This is what it says about the ads:', 'About the people whom the ads bring in:', 'About how it measures its work. This is about everything that it does, and its own examples are the talks with lawmakers:', 'About the movement:', 'And about gifts:', '## What speaks for ControlAI', '- **It said it itself, and it said sorry.** It wrote to the people concerned, told its readers and put the note under its posts.', "- **It didn't throw the letters away.** It wrote that it's sending every one of them by mail, with a note on the delay, and that whoever wants can take theirs back.", "- **Not all messages were concerned.** It was the American tool, and it was the last few months. The letters in the United Kingdom and the older American ones aren't in it.", '- **An older number has no note and needs none.** In [a post of November 6, 2025', 'it was this one:', '- **It says openly what it believes,** that superintelligence could end humanity. Whoever believes that has a reason to buy ads.', "- **It's honest about its chances.** It gives itself about 10 percent and says how it got there:", '- **Small gifts are work for a small group.** The front page asks everybody who wants to give to get in touch and names no sum:', 'What ControlAI writes about the biggest donor of its own field is [on another page', '## What is in this folder', '- **The tables:** [the counter, page by page', ', [the plan', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read these pages and wrote this. ControlAI is against what companies like Anthropic do. Please read its pages yourself.', '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', "The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder, looks up the note and the apology, and looks in the whole file of each of the ten pages for a word on the late letters. Its last line is `recount: PASS`. Under five of the posts the note is put in by the browser: in the saved file it stands in the page's data."]
LIMITS=['# What this page does not show', '- **How many letters weren\'t delivered.** ControlAI writes "most forms submitted by supporters in the last few months" and gives no number.', "- **That the letters are lost.** ControlAI wrote that it's sending them by mail. Whether they arrived, we don't know.", '- **That the numbers of today are wrong.** They count what people sent. No page says how much of it arrived, or whether the late ones are counted.', "- **That ControlAI did it on purpose or hid it.** It calls it a technical issue, and it's the source of all of this.", '- **What stood in the email to the people concerned.** We only see the website.', "- **What stands on its other addresses,** like its older website and its newsletter by email. They don't let our programs in.", "- **That the plan came true.** It says what ControlAI would do with $50 million a year. Whether it has that much, we don't know.", '- **That it takes no small gifts today.** The sentence stands in the plan of April 2026, and the plan stood on its website on December 25, 2026.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'ControlAI', '-', '9d35d410caa9'), ('S1', 'ControlAI', '-', '8cefa5561383'), ('S1', 'ControlAI', '-', '283dbd020135'), ('S1', 'ControlAI', '-', '6d34e5ab8722'), ('S4', 'ControlAI', '-', '852954da24b9'), ('S5', 'ControlAI', '-', '49f371eea559'), ('S6', 'ControlAI', '-', 'd26a70ff5193'), ('S7', 'ControlAI', '-', '6c2bcfd13a39'), ('S7', 'ControlAI', '-', '2c723140f047'), ('S7', 'ControlAI', '-', 'f515ace308dd'), ('S7', 'ControlAI', '-', 'b82a5ed88028'), ('S8', 'ControlAI', '-', '1fd06a7c789d'), ('S9', 'ControlAI', '-', 'bf90dd8f453a'), ('S10', 'ControlAI', '-', 'fc8e7851ee0a'), ('S11', 'ControlAI', '-', '48775583e95a'), ('S12', 'ControlAI', '-', 'f53b4cf6a97c'), ('S13', 'ControlAI', '-', 'f8d027e58f4f'), ('S14', 'ControlAI', '-', '14b87e0e92cc'), ('S1', 'ControlAI', '-', '06c5ed58520c'), ('S4', 'ControlAI', '-', 'a2c8bc175c2e'), ('S1', 'ControlAI', '-', '7f91fd9c7d13'), ('S1', 'ControlAI', '-', 'a03597b188a0'), ('S1', 'ControlAI', '-', '8548df52999a'), ('S1', 'ControlAI', '-', '0071e9ac4bdc'), ('S1', 'ControlAI', '-', '802520149ca4'), ('S1', 'ControlAI', '-', '26a0f0fa9b8a'), ('S1', 'ControlAI', '-', 'b97f3c35bf78'), ('S1', 'ControlAI', '-', 'eceb8994b585'), ('S1', 'ControlAI', '-', 'cc7172028ce4'), ('S1', 'ControlAI', '-', '6be8aeb3e57e')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_counter.tsv': [('Post of March 6, 2026', '160,000', 'So far people have sent over 160,000 messages with these urging lawmakers to address the risk of extinction posed by superintelligence.', 'yes', 'S8'), ('Post of March 12, 2026', '160,000', 'So far, people have used our contact tools to send lawmakers over 160,000 messages urging them to address the risk of extinction posed by superintelligence.', 'yes', 'S9'), ('Post of March 19, 2026', '160,000', 'So far, people have sent over 160,000 messages using our tools', 'yes', 'S10'), ('Post of April 2, 2026', '160,000', 'People have sent over 160,000 messages to lawmakers through our contact tools.', 'yes', 'S6'), ('The plan, April 20, 2026', '200,000', 'We have already built the online campaigning infrastructure for this, and our 180k email subscribers have already sent over 200k messages to their lawmakers about ASI', 'yes', 'S1'), ('Post of April 23, 2026', '200,000', 'Using our tools, over 30,000 people have sent over 200,000 messages to their elected representatives about superintelligence extinction risk', 'yes', 'S11'), ('Post of November 6, 2026', '200,000', 'So far, our supporters have sent over 200,000 messages to their representatives using our contact tools.', 'no', 'S13'), ('The page About Us, December 25, 2026', '200,000', 'We have mobilized more than 50,000 supporters to send over 200,000 messages to their federal lawmakers in the U.S.', 'no', 'S5'), ('The page Our Work in the US, December 25, 2026', '200,000', 'ControlAI has helped citizens send over 200,000 messages to their federal lawmakers urging them to support legislation to ban the development of runaway machine intelligence.', 'no', 'S12'), ('Front page, December 25, 2026', '230,000', 'We have helped a community of 300,000 people to send over 230,000 messages to their lawmakers, most of them in the US, asking them to pass legislation to ban Runaway Machine Intelligence.', 'no', 'S4')], 'the_plan.tsv': [('budget for a year', '$50 million', 'We estimate that it would take approximately a $50 million yearly budget in funding to give us a concrete chance at achieving this in the next few years.', 'S1'), ('ads', '$16 million', "Using this as a reference, and assuming we allocate $16 million to raw ad spend, we'd get somewhere between 700 million and 5.3 billion impressions.", 'S1'), ('views of the ads in the US', '2 billion', 'Within a budget of $50 million, we expect that we can achieve on the order of magnitude of 2 billion ad impressions in the US,', 'S1'), ('supporters within a year', '2 million', 'At this $50 million budget, we estimate that we could grow this base of supporters to 2 million citizens within 1 year.', 'S1'), ('gifts from one person, from', '$100,000', "If you're an individual donor who is considering a gift of $100k or more, please reach out at the same address.", 'S1')]}
SHOWN={'the_counter.tsv': ['page', 'messages', 'words', 'note'], 'the_plan.tsv': ['what', 'number', 'words', 'source_id']}
# files with their hashes
DATA={'data/recount.py': 'e83ff5dfb5438f653f2cc73acc2d0ac465cea184065c7e888ef5f9701956d395'}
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
        if a not in AD.values() and a not in ['https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/what_an_ai_safety_group_wrote_about_open_philanthropys_plan', 'https://controlai.org/sitemap.xml']: bad('address '+a)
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
