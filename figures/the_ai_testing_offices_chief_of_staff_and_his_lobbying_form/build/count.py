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
README=["# The chief of staff of the government's AI testing office left in June 2026. His registration as a lobbyist, for a group that wants Congress to expand that office, took effect on September 30", '| Day | What | In the words of the paper |', '| June 2026 | His last month in the office, by his form | ["6/2025-6/2026"', '| September 30, 2026 | His registration as a lobbyist takes effect | ["9/30/2026"', '| October 9, 2026 | He signs the form | ["', '| October 20, 2026 | The group\'s report for the summer, with him as its only lobbyist | ["10/20/2026"', '| December 4, 2026 | The group wants Congress to expand offices like his old one | ["authorize and expand technical AI bodies like CAISSI"', '## The form', 'The form asks for the higher posts that a lobbyist had in the government in the last twenty years, as a "', '" or in Congress. [The registration of the Secure AI Project', 'took effect on September 30, 2026. It has one name, Andrew Kane, and behind it:', 'As a table:', '| Months | Post | Where |', "| 7/23-8/24 | Policy Advisor, Int'l Trade Admin, Commerce Dept | Commerce Department, trade |", '| 8/2024-6/2025 | Senior Policy Advisor, Center for AI Standards & Innovation, NIST, Commerce Dept | the AI testing office |', '| 6/2025-6/2026 | Chief of Staff, Center for AI Standards & Innovation, NIST, Commerce Dept | the AI testing office |', "The form gives the month and not the day he left. From June 1 to September 30 it's just under four months, from June 30 it's three. Under the issues it says:", 'It\'s signed "', '". On [the group\'s own page', "he's a policy director who", 'It goes on:', 'The council is a trade group of the technology companies.', '## The report for the summer', "[The group's report", 'for July 1 to September 30, 2026 was signed on October 20. It has $20,000 for lobbying, the House and the Senate, and one lobbyist, Andrew Kane. The subject:', "Neither paper says if he's for or against a bill. The report doesn't mention the testing office, and the Commerce Department isn't among the places that the report lists.", '## The office', "It's part of the Commerce Department and today it's called the", '. Before it was the Center for AI Standards and Innovation, and until June 2025 the U.S. AI Safety Institute. What it does, by [its own page', '## What the group wants', 'The Secure AI Project has [a plan for a law', 'for the whole country, "', '". From it:', 'The plan is for the big companies. It names a line of $1 billion in spending on research and development.', 'On [a second page', "of the plan it answers an objection, that the government doesn't have the experts for this:", 'CAISSI is the short name of the office that Kane came from. The sentence names it as an example. Higher up on the same page the office is named once more:', "So standards by this office could go into the rules. The plan doesn't say that this office should get the power to make rules, to stop a company or to set the pace.", 'On [the page about itself', 'the group writes on the laws that make AI companies publish their safety plans:', 'And on its money:', '## The one-year ban', '[The law', 'forbids some former top officials for one year', "So it's about lobbying your own old department. Whether his job fell under it depends on his pay, and we found no paper on that. The report lists only the House and the Senate. The same law has bans on single cases, too, and we found nothing on that here.", '## The first director', 'Elizabeth Kelly was its director when it announced, on August 29, 2024, [two agreements', '". Later she went to Anthropic. A page of [the Concordia summit', ', without a day, has her as "', '## Who has written about it', '[Legis1', ", a news site on Congress, reported the registration on October 13, 2026. It says that the form lists no bills, and of his old jobs it only has an internship in Congress. The copy at lda.gov, which we read on December 25, has the bills and the jobs at the testing office. We don't know why the two are different. We found no piece on his old job together with the lobbying.", '## What speaks for him', "- **It's all out in the open.** He signed the form himself, and his old job is on it.", '- **The group takes no money from companies,** by its own page.', "- **His report is about a draft bill in the Senate** and doesn't mention the office.", '- **The ban of one year is about your own old department,** not about Congress.', '- **He went to a nonprofit** and not to a company.', '- **The pages of the plan are from December 4,** the report is from the summer.', '## What is in this folder', '- **The tables:** [the days', ', [his jobs by the form', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', "> **Who wrote this.** Claude, which is made by Anthropic, read these papers and wrote this. The office tests Anthropic's AI. Please open the form and the report yourself.", '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder and reads the name, the jobs with their months, the days and the sum out of the two forms again. Its last line is `recount: PASS`.']
LIMITS=['# What this page does not show', '- **That a rule was broken,** or that what he does is allowed. We know neither his pay in the government nor whom he has talked to.', '- **That he lobbied his old office,** or that he lobbied for it to grow.', "- **That he's for or against a bill.** The forms give subjects and no side.", '- **The day he left, the day he was hired, why, or what he earns.**', '- **That the group\'s plan gives new powers to this office.** For the powers the plan says "a government agency" and "a federal agency". It names the office twice, as an example of what Congress should "authorize and expand", and as one of the places whose standards the rules could take up.', '- **That Anthropic pays the group,** or that the group works for Anthropic. By its own page it takes no money from companies.', "- **That he's the only one or the first one** to go from this office into politics or to a company.", '- **What Elizabeth Kelly does today.** The page on her has no day.', '- **What he lobbied for after September 30, 2026.** The next report comes in January.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'the form', '-', '52c790591995'), ('S1', 'Secure AI Project', '-', '4ef25d0d72a9'), ('S1', 'Secure AI Project', '-', 'f29ca0e31972'), ('S1', 'Secure AI Project', '-', '454c3f3edebb'), ('S1', 'Secure AI Project', '-', 'afceb9aa8b33'), ('S3', 'Secure AI Project', '-', 'b2a550a5050d'), ('S3', 'Secure AI Project', '-', 'ac257c82ed21'), ('S2', 'Secure AI Project', '-', '05d9cd6c8d92'), ('S4', 'National Institute of Standards and Technology', '-', 'e519b8bc479d'), ('S4', 'National Institute of Standards and Technology', '-', '932a42f9475c'), ('S4', 'National Institute of Standards and Technology', '-', '2054ab849926'), ('S5', 'Secure AI Project', '-', 'e296269ad43a'), ('S5', 'Secure AI Project', '-', '3222e2dc558e'), ('S5', 'Secure AI Project', '-', 'a947ac2b2834'), ('S5', 'Secure AI Project', '-', '3b73ffc35e3a'), ('S5', 'Secure AI Project', '-', 'ddfcd2af99de'), ('S6', 'Secure AI Project', '-', 'ef58c2089cfa'), ('S6', 'Secure AI Project', '-', '50521c4d0eb9'), ('S7', 'Secure AI Project', '-', '50a28800b0dc'), ('S7', 'Secure AI Project', '-', '472a66e78a39'), ('S8', 'United States Code', '-', '62f4e66a34ae'), ('S9', 'National Institute of Standards and Technology', '-', '020dbb8fdb9b'), ('S10', 'Concordia', '-', 'a60ef0586157')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'his_jobs.tsv': [('7/23-8/24', "Policy Advisor, Int'l Trade Admin, Commerce Dept", 'Commerce Department, trade'), ('8/2024-6/2025', 'Senior Policy Advisor, Center for AI Standards & Innovation, NIST, Commerce Dept', 'the AI testing office'), ('6/2025-6/2026', 'Chief of Staff, Center for AI Standards & Innovation, NIST, Commerce Dept', 'the AI testing office')], 'the_days.tsv': [('June 2026', 'His last month in the office, by his form', '6/2025-6/2026', 'S1'), ('September 30, 2026', 'His registration as a lobbyist takes effect', '9/30/2026', 'S1'), ('October 9, 2026', 'He signs the form', 'Andrew Kane Date 10/9/2026', 'S1'), ('October 20, 2026', "The group's report for the summer, with him as its only lobbyist", '10/20/2026', 'S2'), ('December 4, 2026', 'The group wants Congress to expand offices like his old one', 'authorize and expand technical AI bodies like CAISSI', 'S6')]}
SHOWN={'his_jobs.tsv': ['months_by_the_form', 'post_by_the_form', 'where'], 'the_days.tsv': ['day', 'what', 'words']}
# files with their hashes
DATA={'data/recount.py': '599ab3e4492c3309398a85b4dfff333f1b32d248902f5707e7b48bb4c2c9f1a3'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(11)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(23)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
