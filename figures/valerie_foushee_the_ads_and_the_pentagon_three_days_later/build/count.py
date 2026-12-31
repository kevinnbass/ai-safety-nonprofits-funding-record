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
README=['# On February 23, 2026 a super PAC paid the last million for ads for Valerie Foushee. On February 26 her office put out this headline: "Foushee Slams Pentagon Pressure on Anthropic"', '| Day | What | Words or numbers |', '| February 19 to 23, 2026 | The super PAC pays for ads for her | [$1,621,658.36, the last $1,000,000.00 on February 23', '| February 26, 2026 | Her statement | ["Foushee Slams Pentagon Pressure on Anthropic"', '| March 3, 2026 | She wins the primary | [1,171 votes more than Nida Allam', '| June 23, 2026 | Her amendment to the defense bill | ["any domestic surveillance activities that would require a warrant"', '| December 16, 2026 | The plan of the commission that she leads with two others | ["will help drive the legislative agenda as it relates to AI policy"', "Three days lie between the last payment and the statement. **This page doesn't say that one led to the other.**", '## The ads', "Valerie Foushee is a Democrat in Congress for the Durham area in North Carolina. She won her primary on March 3, 2026 with 61,776 votes to 60,605, and that's [1,171 votes", "more. By [the super PAC's own report", ', as amended on October 13, 2026, Jobs and Democracy PAC paid for these ads for her:', '| Paid on | Dollars | What | In public from |', '| February 19, 2026 | $261,880.29 | ads on TV | February 20, 2026 |', '| February 19, 2026 | $9,000.00 | making the TV ads | February 20, 2026 |', '| February 20, 2026 | $337,778.07 | ads on TV | February 24, 2026 |', '| February 23, 2026 | $1,000,000.00 | ads on TV | February 24, 2026 |', '| February 23, 2026 | $9,000.00 | making the TV ads | February 20, 2026 |', '| February 23, 2026 | $4,000.00 | making the radio ads | February 24, 2026 |', '| together | $1,621,658.36 | - | - |', 'The million of February 23 is for ads on TV that ran from February 24 on.', '[The Nation', 'on what the ads said, in an opinion piece by somebody who works with a group that was for her opponent:', '## Who paid the super PAC', 'What it was given up to the day of the primary, by the same report:', '| Who | Gifts up to March 3, 2026 | Dollars |', '| Public First Action, a nonprofit | $650,000.00 on February 17, $1,500,000.00 on February 23, $500,000.00 on February 24 | $2,650,000.00 |', '| Public First, another super PAC of the same network | $100,000.00 on February 11, $40,000.00 on February 17, $9,000.00 on February 19 | $149,000.00 |', '| two people, one of them does research at Anthropic | $75,000.00 on February 17, $100,000.00 on February 23 | $175,000.00 |', '| together | - | $2,974,000.00 |', 'Anthropic announced $20 million for Public First Action on [Feb. 12, 2026', ', and another $20 million on [July 21', ". It says that its money can't be used to influence elections:", 'No filing says whose money the group passed on. On February 23, the day of the last million, the super PAC got $1,500,000 from Public First Action and $100,000 from a private person who does research at Anthropic. More on all of this money stands on [our older page', '## Her statement of February 26', '[Her office', ', the headline: "', '". The statement, whole:', 'So she scolds the Pentagon, and Anthropic, too.', "On the same day [Anthropic's CEO wrote", 'which two uses the company didn\'t want in its contracts, "', '" and "', '", and that it wouldn\'t give in.', '## Others said it, too', '[Senator Chris Coons', ', February 27:', '[Representative George Whitesides', ', whose office wrote on February 27:', 'Neither of the two is among the [16 candidates', "that Public First Action's super PACs ran ads for or against in 2026.", '## June 23', 'For the defense bill Foushee filed [an amendment', 'of 11 pages. From [its ban', ', pages 5 and 6, no money for:', "A ban on weapons that pick their targets alone isn't in it. That's only in the part on what the Pentagon should look into. On [the list of the Rules Committee", 'it\'s number 1143, and its status there is "Revised". It isn\'t among those with "Made in Order", the ones that were let through to the House floor.', '## The commission', "Since December 2025 Foushee leads the House Democrats' commission on AI, together with Ted Lieu and Josh Gottheimer. Zoe Lofgren and Frank Pallone are in it by their office. [Its release of December 16, 2026", '## What speaks for her', '- **She was on AI before the ads.** A bill of hers, the Expanding AI Voices Act, is from [August 23, 2024', ', and she filed it again on [January 20, 2026', '. The commission started in December 2025. The first ad was paid on February 19, 2026.', '- **She scolds Anthropic, too,** for giving up some of its own promises.', '- **The day came from the news.** The Pentagon [had given Anthropic a deadline', ', and other members spoke up on the next day.', '- **Others said the same** without ads from this super PAC.', "- **A candidate can't send ads back.** A super PAC isn't allowed to plan them with the candidate.", '- **Other groups ran ads for her opponent,** [our older page', 'has them.', '## What is in this folder', '- **The tables:** [the days', ', [the ads', ', [who gave', ', [every quotation', "- **The report's lines:** [report_lines.tsv", ', without the streets.', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', "> **Who wrote this.** Claude, which is made by Anthropic, read these papers and wrote this. It's about a statement for Anthropic, and about a group that Anthropic gives money to. Please read them yourself.", '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py', "The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources (it needs pdftotext). The second one adds up the ads and the gifts again out of the report's lines in this folder. Its last line is `recount: PASS`."]
LIMITS=['# What this page does not show', '- **That she said it because of the ads.** It shows the days. Nothing here says why.', "- **That Anthropic paid for the ads.** Anthropic says that its money can't be used to influence elections. No filing says whose money Public First Action passed on.", '- **That she asked for the ads or knew when they were paid.** The report came out weeks later.', '- **That the ads decided the race.**', "- **That the ads said nothing on AI.** That's what The Nation wrote. The ads themselves aren't on record here.", "- **That the $100,000 was Anthropic's.** A person who works there gave them.", '- **That she was alone.** We quote two others from that week. There were more.', "- **That her amendment is what Anthropic asked for.** One part is close to one of its two points. The other one isn't in the ban.", "- **Why the amendment didn't get a vote.**", '- **What the commission will put into a law.**']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S3', 'Valerie Foushee', '-', '097efe612c7c'), ('S3', 'Valerie Foushee', '-', 'b576072d70c9'), ('S3', 'Valerie Foushee', '-', 'eb16284ea65b'), ('S3', 'Valerie Foushee', '-', 'd6ee67811317'), ('S4', 'Dario Amodei', '-', '7d872951b949'), ('S4', 'Dario Amodei', '-', '823ab3238736'), ('S5', 'Chris Coons', '-', '6e5fe853bc6c'), ('S6', 'the office of George Whitesides', '-', 'f6ae6b0c9919'), ('S7', 'Usamah Andrabi', '-', '85d181268aca'), ('S13', 'Anthropic', '-', '0df39fa9cfdb'), ('S9', 'Valerie Foushee', '-', '4cea844cb391'), ('S9', 'Valerie Foushee', '-', 'bf0b6b8bd697'), ('S11', 'the commission', '-', '6e0b436ddbd6'), ('S11', 'the commission', '-', '4063c9a376f7')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_ads.tsv': [('February 19, 2026', '$261,880.29', 'ads on TV', 'February 20, 2026', 'SE.4112'), ('February 19, 2026', '$9,000.00', 'making the TV ads', 'February 20, 2026', 'SE.4109'), ('February 20, 2026', '$337,778.07', 'ads on TV', 'February 24, 2026', 'SE.4116'), ('February 23, 2026', '$1,000,000.00', 'ads on TV', 'February 24, 2026', 'SE.4117'), ('February 23, 2026', '$9,000.00', 'making the TV ads', 'February 20, 2026', 'SE.4578'), ('February 23, 2026', '$4,000.00', 'making the radio ads', 'February 24, 2026', 'SE.4118'), ('together', '$1,621,658.36', '-', '-', '-')], 'the_days.tsv': [('February 19 to 23, 2026', 'The super PAC pays for ads for her', '$1,621,658.36, the last $1,000,000.00 on February 23', 'S1'), ('February 26, 2026', 'Her statement', 'Foushee Slams Pentagon Pressure on Anthropic', 'S3'), ('March 3, 2026', 'She wins the primary', '1,171 votes more than Nida Allam', 'S2'), ('June 23, 2026', 'Her amendment to the defense bill', 'any domestic surveillance activities that would require a warrant', 'S9'), ('December 16, 2026', 'The plan of the commission that she leads with two others', 'will help drive the legislative agenda as it relates to AI policy', 'S11')], 'who_gave.tsv': [('Public First Action, a nonprofit', '$650,000.00 on February 17, $1,500,000.00 on February 23, $500,000.00 on February 24', '$2,650,000.00'), ('Public First, another super PAC of the same network', '$100,000.00 on February 11, $40,000.00 on February 17, $9,000.00 on February 19', '$149,000.00'), ('two people, one of them does research at Anthropic', '$75,000.00 on February 17, $100,000.00 on February 23', '$175,000.00'), ('together', '-', '$2,974,000.00')]}
SHOWN={'the_ads.tsv': ['paid_on', 'dollars'], 'the_days.tsv': ['day', 'what', 'words_or_numbers'], 'who_gave.tsv': ['who', 'dollars']}
# files with their hashes
DATA={'data/recount.py': 'c8900781faeae18f86a6c6a8e25ae4b6ee01c0abe03523c137a19e608645cb01', 'data/report_lines.tsv': 'd41566ddbc92622496a2b1b86d2813b7dc832ebf9014e2bc59043550a5d64d85'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(15)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(14)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
        if a not in AD.values() and a not in ['https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/two_super_pacs_for_valerie_foushee_in_2022_and_2026_and_who_paid_for_them', '--own', 'https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/public_first_ads_16_candidates']: bad('address '+a)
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
