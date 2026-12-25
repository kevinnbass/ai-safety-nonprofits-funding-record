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
README=['# The biggest funder of AI safety can renew a grant for $80 million after five to 15 hours of checking in, one of its managing directors said. The foundation that most of the money comes from doesn\'t "even know most of the grants" until they go up on the website', '| Question | Who | In their own words |', '| The hours | Luke Muehlhauser, podcast | ["it took us like five to 15 hours to check in"', '| Who signs a new grant | Luke Muehlhauser, podcast | ["the approver, which sometimes is just me"', '| How fast it can go for somebody new | Coefficient Giving, post of September 9, 2026 | ["the grant was approved 12 days after we had the first conversation"', '| What the donor does | Coefficient Giving, website | ["conducts its own due diligence and formally approves the grant"', '| What the donor knows | Luke Muehlhauser, podcast | ["They don\'t even know most of the grants they\'ve made until they go up on the website."', '## The talk', 'Luke Muehlhauser was a guest on [the podcast of 80,000 Hours', ', which came out on October 29, 2026 and was recorded in August. The show calls Muehlhauser', 'Coefficient Giving gives money for AI safety and other things. 80,000 Hours has [a page on that kind of work', ', and there it says of Coefficient Giving and of the year 2026:', 'The podcast gets money from Coefficient Giving, too, and says so in the show:', "**How a renewal goes,** by the show's own print of the talk:", "Later in the talk, on renewals that aren't very exciting for the one who does them:", 'The numbers are rough. Eighty million dollars for five to 15 hours is between 5.3 and 16 million an hour.', '**Who has to say yes to a new grant.** First there are calls, advisers, people who have worked with the group, and a written report. Then:', "That's said about new applications. Who signs a renewal, Muehlhauser doesn't say in the talk.", '**Do the groups ask for that much?**', 'In the sound it\'s "for more money", the print leaves out the one word.', '**What the donor knows:**', 'And the next sentence:', 'So Muehlhauser counts it as a strength.', '## What the website says', 'Coefficient Giving on [how a grant is made', 'Further down it says that "over 99.5%" of the grants that it had approved under conditions got their money in the end.', 'On September 9, 2026 it wrote [a post on giving faster', '## A new group, 12 days', 'In the same post stands a grant for somebody new:', 'The 12 days are the time between the first talk and the approval. They aren\'t the work that went into it, and the post doesn\'t say how much that was or who signed. "Initial" says that it\'s a first step. The Fields Medal is the top prize in mathematics.', 'The post has a much bigger one, too, without any days or hours:', '## Whose money it is', '[Good Ventures', 'is "the foundation of Cari Tuna and Dustin Moskovitz". The two are Coefficient Giving\'s ["main funders"', ', and by our copy of November 24, 2026 both sit on [its board', '. In [the post on its new name', 'it says:', 'In 2025 the second sum had more than doubled, it says there. Moskovitz co-founded Facebook. Anthropic [named him among its investors', 'in May 2021:', '## The grant for Epoch AI', 'Epoch AI keeps track of how fast AI is moving. In the post of September 9 stands:', 'Nothing here says how many hours went into that one. And [Epoch AI', 'says of itself:', '## What speaks for them', "- **It's a check-in on a group that they've known for years.** The hours aren't all the work that was ever spent on it.", '- **It was an example,** with "sometimes" in front of it and "or something like that" behind it.', '- **As a rule new groups go through more:** calls, advisers, people who have worked with them, and a written report. And some renewals take longer, Muehlhauser says.', "- **There's a formal approval behind it,** with a legal check by the one who gives the money.", '- **They say no, too.** In the post of September 9 it says, "This means we expect to keep saying no to many proposals, even good ones".', "- **It's private money.** A donor who leaves the single grants to the staff is nothing unusual.", '## What is in this folder', '- **The tables:** [the talk and the website side by side', ', [every quotation', '- **The sources:** [sources.tsv', ", with addresses, the day of our copy and SHA-256. Coefficient Giving's website lets no programs in today, so we read its pages in our copies of November 24, 2026.", '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read these papers and wrote this. Moskovitz was an early investor in Anthropic. Please read them yourself.', '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder, works out the money per hour again, and looks if the sentence on what the donor knows stands right behind the name Good Ventures. Its last line is `recount: PASS`.']
LIMITS=['# What this page does not show', "- **That a grant of $80 million was really renewed after five to 15 hours.** It's Muehlhauser's own example, and no group is named with it.", '- **How long anybody looked at Epoch AI,** or at any other group.', "- **How much work went into the $10 million,** or that Muehlhauser had anything to do with it. The post doesn't say.", "- **That nobody checks.** There's the check-in, a second person who signs, a team for the formal part and an approval by the one who gives the money.", "- **That Moskovitz and Tuna in person don't know the grants.** It's said of Good Ventures, and of most of the grants, not of all.", "- **That the money buys anybody's opinion.**", '- **What the website of Coefficient Giving says today.** Our copies are from November 24, 2026.', "- **That Muehlhauser has the same job today.** The show's page is from October 2026.", "- **All of the talk.** It's more than two and a half hours long, and we only took the parts on grants."]
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', '80,000 Hours', '-', 'b15fb208ecad'), ('S2', '80,000 Hours', '-', 'f749a887976f'), ('S1', 'Luisa Rodriguez', '-', 'd43aeb42de82'), ('S1', 'Luke Muehlhauser', '-', 'a5a617e11e9c'), ('S1', 'Luke Muehlhauser', '-', '291c62afdec4'), ('S1', 'Luke Muehlhauser', '-', 'b1662625f709'), ('S1', 'Luke Muehlhauser', '-', '74a840e47a0e'), ('S1', 'Luke Muehlhauser', '-', '8f26eef1c7bb'), ('S7', 'Coefficient Giving', '-', '5d881df85856'), ('S7', 'Coefficient Giving', '-', 'c63109bf404c'), ('S1', 'Luke Muehlhauser', '-', '391f941837d1'), ('S1', 'Luke Muehlhauser', '-', 'c36b5baf34bf'), ('S1', 'Luke Muehlhauser', '-', '92fb0def885e'), ('S3', 'Coefficient Giving', '-', 'ba6dc6288e99'), ('S3', 'Coefficient Giving', '-', '8671de955bad'), ('S4', 'Coefficient Giving', '-', '19cf6b79c56b'), ('S4', 'Coefficient Giving', '-', '036b8cd894f3'), ('S4', 'Coefficient Giving', '-', 'b9e3dad2df74'), ('S4', 'Coefficient Giving', '-', '6012bbcee817'), ('S8', 'Anthropic', '-', 'cd9b0b6d811a'), ('S4', 'Coefficient Giving', '-', 'c230605e7a5a'), ('S9', 'Epoch AI', '-', '089c236a9365')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_two.tsv': [('The hours', 'Luke Muehlhauser, podcast', 'it took us like five to 15 hours to check in', 'S1'), ('Who signs a new grant', 'Luke Muehlhauser, podcast', 'the approver, which sometimes is just me', 'S1'), ('How fast it can go for somebody new', 'Coefficient Giving, post of September 9, 2026', 'the grant was approved 12 days after we had the first conversation', 'S4'), ('What the donor does', 'Coefficient Giving, website', 'conducts its own due diligence and formally approves the grant', 'S3'), ('What the donor knows', 'Luke Muehlhauser, podcast', "They don't even know most of the grants they've made until they go up on the website.", 'S1')]}
SHOWN={'the_two.tsv': ['question', 'who', 'words']}
# files with their hashes
DATA={'data/recount.py': 'bdeae4951d2cb116ff8b329260b947c9c446f53e533d670de134762ad1f57310'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(9)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(22)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
