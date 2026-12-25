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
README=["# On June 10, 2026 Alex Bores asked his supporters for another $34,055, because a super PAC had spent $6.3 million against him. On the same day the biggest super PAC on his side got $3,285,000 from a nonprofit that doesn't name its donors", '| Day | What | In the words of the paper |', '| May 7, 2026 | An interviewer tells Bores about the money for him | ["it exceeds the spending against you"', '| June 10, 2026 | His email to supporters | ["That\'s an obscene amount of money."', '| September 15, 2026 | His new group starts | ["a new $30 million political effort"', "Alex Bores is a state lawmaker in New York and stands behind the state's AI safety law, the RAISE Act. In 2026 he ran for Congress in Manhattan. The vote in his party was on June 23, and he lost. Since September he leads a new group, Who Decides.", '## The email of June 10', 'It went out [at 3:44 PM', ', signed "Alex". It opens:', 'We read the whole email. It says nothing on what super PACs had spent for him.', '## What both sides had spent', "These are the ads for him and against him by the groups' full reports, added up by the day on which the public first saw them. All 226 rows are in [our table", ', and [the page behind it', 'has the reports.', '| By the end of | For Bores | Against Bores | What |', '| June 3, 2026 | $7,483,126.29 | $6,301,020.87 | "last week" in the email |', '| June 10, 2026 | $9,225,166.54 | $6,681,220.30 | the email goes out |', '| June 23, 2026 | $21,140,240.83 | $8,155,897.68 | the vote |', 'His $6.3 million is right for "last week". By June 10 these groups had spent:', '| Super PAC | For or against him | Dollars | Who pays it |', "| Jobs and Democracy PAC | for | $4,356,217.97 | mostly Public First Action, a nonprofit that doesn't name its donors |", '| You Can Push Back | for | $3,028,530.00 | one man from the crypto business, by name |', '| Dream NYC | for | $1,840,418.57 | a group, Elevate America, and people by name, the biggest of them a researcher at Anthropic |', '| Think Big | against | $6,681,220.30 | mostly Leading the Future, a super PAC that names its donors |', '## The gift of the same day', 'Jobs and Democracy PAC was the biggest one on his side, on June 10 and in the end. In [its report', 'stands who gave to it. From June 9 to June 16:', '| Day | Who gave | Dollars | Line of the report |', '| June 9, 2026 | Public First Action | $415,000.00 | SA17.4531 |', '| June 10, 2026 | Public First Action | $3,285,000.00 | SA17.4532 |', '| June 12, 2026 | Public First | $2,000,000.00 | SA11C.4534 |', '| June 12, 2026 | Public First Action | $3,000,000.00 | SA17.4533 |', '| June 16, 2026 | Public First Action | $3,000,000.00 | SA17.4535 |', 'The report covers June 4 to June 30. So it came out after the vote of June 23.', 'By June 10 the PAC had been given $11,648,500.00, 80.3 percent of it by Public First Action. In the end it was 77.0 percent ([every gift', ', [the page behind it', "). Of its ads $15,034,048.24 were for Bores, and that's 82 percent.", "**Public First Action** wants rules for AI. It's a nonprofit that doesn't have to name its donors to the public. In April [Transformer", 'asked:', 'One donor is known, because it said so itself. Anthropic announced $20 million for Public First Action [on Feb. 12, 2026', ', and another $20 million [on July 21', ". No filing says whose money the group passed on. Anthropic says that its money can't be used for elections:", '## "Dark money"', "Dark money is money for elections that comes without the name of the person who gave it. Bores uses the word for the super PAC against him. That's Think Big. It has to name its donors, and it does. By [a report on its filing", "of January 2026 it got $5 million from Leading the Future and $500,000 from the investor Ron Conway. And on Leading the Future's own donors:", 'In [an interview', 'on May 7, 2026 Bores named three men as the ones behind the campaign against him: Ben Horowitz, Marc Andreessen and Greg Brockman, the president of OpenAI.', 'In the same interview Ben Smith told him about the money on his own side:', 'Bores on that:', 'Those are "obviously" people around Anthropic, "right?", Smith asked then. Bores:', '## Who Decides', "Bores founded it with his former chief of staff, and he's the president of its board. From [its release", 'of September 15, 2026:', 'On [its front page', 'Its [job ad', 'for a head of fundraising:', '[AI Weekly', 'wrote on the day of the launch that the group had raised $10 million and wanted another $20 million in 2027.', "**Who gives the money isn't on its website.** Its [list of pages", 'has six addresses. We read all six on December 25, 2026: [the front page', ', [the team', ', [the press page', ', [the jobs', ', [the release', 'and [the privacy policy', ". None of them names a donor. The page for donations is on another website and isn't in this count. It may show names of givers.", 'Others have written it, too. [Transformer', 'wrote in December 2026 of "undisclosed donors".', '## What speaks for him', "- **A candidate can't steer a super PAC,** not for himself and not against himself. We found no paper that says that he knew of the gift of June 10.", '- **The other side began, and it had promised more.** Its first ad ran in December 2025, the first one for him in February 2026. And in the email he says that they still had more than $80 million.', '- **The sums could be looked up.** A TV station had both on May 20, and he spoke about the groups on his side to the Associated Press on June 17. The papers are on [our page on these ads', "- **In February he said that super PACs shouldn't exist.** That's on the same page.", '- **The people against him have a nonprofit like that, too.** [Transformer', "- **A watchdog has complained about Think Big,** and it's about another kind of dark. By [its complaint", 'to the election commission of May 2026 the PAC and a sister PAC', "- That's an accusation. We found no ruling on it.", '- **Who Decides promises to take nothing** from companies or from top people of the biggest AI companies.', "- **Nonprofits don't have to name their donors,** and this one is three months old. We didn't ask it.", '## What is in this folder', '- **The tables:** [the days', ', [both sides', ', [the groups by June 10', ', [the gifts', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read these papers and wrote this. Anthropic is the one donor of Public First Action that is known. Please read them yourself.', '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', "The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder, adds up the ads and the gifts again, reads the gifts of June out of the raw report, and looks in the email and on the six pages for what the page says isn't there. Its last line is `recount: PASS`."]
LIMITS=['# What this page does not show', '- **That Bores knew of the gift of June 10,** or asked for it, or steered any of this money. No paper here says so.', "- **That he hid the money for him.** The email doesn't mention it. In May he answered a question on it.", "- **Whose money the nonprofit passed on.** No filing says it. Nothing here says that Anthropic's money paid for these ads.", '- **That the gift of June 10 paid for ads for him.** The PAC had other candidates, too. In the end 82 percent of its ads were for him.', '- **What was known on June 10.** The sums are by the full reports, and some of those came later. The groups also have to send notices within a day or two. By these the picture is the same, but the sums are a little different.', '- **That "last week" means one certain day.** By the full reports the sum against him was $6.3 million from June 3 to June 8.', "- **Who gives to Who Decides.** We only say that its six pages don't name a donor. We didn't ask it, and we didn't look at the donation page on the other website.", '- **How much Who Decides has.** The $30 million is what it calls its effort. The $10 million is by one report.', "- **That the complaint about Think Big is right.** It's about who the PAC paid, and not about its donors.", '- **That the money decided the race.** He lost, although more was spent for him.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Alex Bores', '-', '53ca8b7635c4'), ('S1', 'Alex Bores', '-', '4b97b8c0f975'), ('S1', 'Alex Bores', '-', '74354ad2e169'), ('S7', 'Transformer', '-', 'e3a94254521a'), ('S9', 'Anthropic', '-', '0df39fa9cfdb'), ('S6', 'NOTUS', '-', '53ff41288c80'), ('S5', 'Ben Smith', '-', '5aef0f93b3c3'), ('S5', 'Alex Bores', '-', '3bae11e9e99c'), ('S5', 'Alex Bores', '-', 'c3ecf327164d'), ('S10', 'Who Decides', '-', '21c483008abc'), ('S10', 'Who Decides', '-', '2daf9e71ed52'), ('S10', 'Who Decides', '-', '1d3143b77f29'), ('S11', 'Who Decides', '-', 'cac943fb702d'), ('S14', 'Who Decides', '-', 'f6059045a8e8'), ('S7', 'Transformer', '-', 'f3b3733667ae'), ('S19', 'Campaign Legal Center', '1', '8cc778d23bc2')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'both_sides.tsv': [('June 3, 2026', '$7,483,126.29', '$6,301,020.87', '"last week" in the email'), ('June 10, 2026', '$9,225,166.54', '$6,681,220.30', 'the email goes out'), ('June 23, 2026', '$21,140,240.83', '$8,155,897.68', 'the vote')], 'gifts_june.tsv': [('June 9, 2026', 'Public First Action', '$415,000.00', 'SA17.4531'), ('June 10, 2026', 'Public First Action', '$3,285,000.00', 'SA17.4532'), ('June 12, 2026', 'Public First', '$2,000,000.00', 'SA11C.4534'), ('June 12, 2026', 'Public First Action', '$3,000,000.00', 'SA17.4533'), ('June 16, 2026', 'Public First Action', '$3,000,000.00', 'SA17.4535')], 'groups_by_june_10.tsv': [('Jobs and Democracy PAC', 'for', '$4,356,217.97', "mostly Public First Action, a nonprofit that doesn't name its donors"), ('You Can Push Back', 'for', '$3,028,530.00', 'one man from the crypto business, by name'), ('Dream NYC', 'for', '$1,840,418.57', 'a group, Elevate America, and people by name, the biggest of them a researcher at Anthropic'), ('Think Big', 'against', '$6,681,220.30', 'mostly Leading the Future, a super PAC that names its donors')], 'the_days.tsv': [('May 7, 2026', 'An interviewer tells Bores about the money for him', 'it exceeds the spending against you', 'S5'), ('June 10, 2026', 'His email to supporters', "That's an obscene amount of money.", 'S1'), ('September 15, 2026', 'His new group starts', 'a new $30 million political effort', 'S10')]}
SHOWN={'both_sides.tsv': ['by_the_end_of', 'for_bores', 'against_bores', 'what'], 'gifts_june.tsv': ['day', 'giver', 'dollars', 'line'], 'groups_by_june_10.tsv': ['super_pac', 'side', 'dollars', 'who_pays_it'], 'the_days.tsv': ['day', 'what', 'words']}
# files with their hashes
DATA={'data/recount.py': '410756c17933c44934f4bca7ac89d68973c2c7ef4f341d8705776ffd30d4d6bd'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(19)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(16)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
        if a not in AD.values() and a not in ['https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/alex_bores_ads_for_and_against', '--own', 'https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/where_jobs_and_democracy_pac_got_its_money']: bad('address '+a)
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
