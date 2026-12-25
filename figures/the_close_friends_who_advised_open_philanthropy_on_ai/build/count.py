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
README=['# In 2016 the head of Open Philanthropy wrote that the advisers he\'d talked to the most about AI were his "close friends". Two of the three went on to found Anthropic', '| Friend | Then | Now | Committed by the donor to his research |', "| Dario Amodei | [housemate of Karnofsky, paid for work for GiveWell's priorities", '| [co-founder of Anthropic, runs it', '| Chris Olah | [adviser and close friend', '| [co-founder of Anthropic', '| Jacob Steinhardt | [scientific adviser of Open Philanthropy', '| [professor at Berkeley, head of Transluce, a nonprofit AI lab', '| $3,928,634 |', '| What | Number |', '| [chance of an AI as big as the industrial revolution within 20 years, his view of May 2016', '| at least 10% |', '| [grant to OpenAI, March 27, 2017', '| $30,000,000 |', "| [committed under the donor's AI label, 640 grants, list of December 21, 2026", '| $1,170,554,275 |', 'Open Philanthropy is one of the biggest donors of AI safety and is called Coefficient Giving now. Its head in 2016 was Holden Karnofsky.', '## What he wrote in 2016', 'On May 6, 2016 he put [a long post on its website', 'about advanced AI. It begins with a plan:', 'In it stands who had advised him, and this is the passage in full:', "A bit further on he writes about other people he'd asked:", '## What he thought', '"Transformative AI" is his word for this:', 'And this is how likely he thought it was:', "His friends' own guesses counted in that:", '## How close the friends were', 'On January 7, 2014 he had written about Dario Amodei, [on the same website', 'And in a footnote:', 'In 2015 he spoke with all three about AI, and [the notes', 'are public. Two of them are listed with a role at the donor:', '## What came after', 'On March 27, 2017 the donor committed money to OpenAI, [the maker of ChatGPT', 'The same page has a part called "Relationship disclosures":', 'In January 2021 Dario Amodei and Chris Olah founded Anthropic with five others. Its [prospectus', 'names the seven on page 255, and on page 256 it says about Amodei:', 'In May 2021 Anthropic told the world [who its first investors were', "That's Dustin Moskovitz himself, and not the donor. The donor gives away mostly his and his wife's money, by [its own page", 'And since January 2025 Karnofsky works there, by page 293 of the prospectus:', '## The third friend', "Jacob Steinhardt didn't go to Anthropic. [His website", "The donor's list has [four grants", 'for his research, together $3,928,634:', '| Day | To | Title | Dollars |', '| December 31, 2019 | University of California, Berkeley | AI Safety Research (Jacob Steinhardt) | $1,111,000 |', '| November 17, 2022 | Jacob Steinhardt | AI Alignment Research | $100,000 |', '| May 13, 2025 | University of California, Berkeley | Compute Resources for AI Safety Research (Jacob Steinhardt) | $2,587,634 |', '| February 13, 2026 | Jacob Steinhardt | Compute Funds for AI Safety Research | $130,000 |', "A contract of 2018 over $2,351 with him and three others isn't in it.", '## The money for AI', "The donor's public list of December 21, 2026 has [640 grants under its AI label", ", together $1,170,554,275. That's [counted on another page", ". There's no grant to Anthropic in it, and none to Transluce.", '## What speaks for Karnofsky', "- **It all stands on the donor's own website,** the friendship, the house, the pay and the engagement.", '- **He named the risk himself,** and he asked other researchers.', '- **He said why he asked them:** he found all three "clearly on the cutting edge".', '- **AI did get big, and they saw it early.**', '## What is in this folder', '- **The tables:** [his two sentences', ', [the three friends', ', [the numbers', ', [the four grants', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read these pages and wrote this. Two of the three friends founded the company that made it. Please read the pages yourself.', '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder, adds up the 640 grants again and looks up both sentences of 2016. Its last line is `recount: PASS`.']
LIMITS=['# What this page does not show', "- **That the money came because of the three friends.** He writes that their guesses were important to his view. How much they counted in a grant, he doesn't say here.", '- **That he only asked friends.** He writes that he spoke with a significant number of others.', '- **That the friends had a plan to found a company.** Anthropic was founded five years later.', "- **That the donor paid for Anthropic.** Its list has no grant to it. Anthropic's announcement names Dustin Moskovitz himself as an investor.", '- **That they said AI was dangerous to get money.**', "- **That he hid the friendship.** It stands on the donor's own website.", '- **What has been paid out.** The list has commitments.', "- **What the donor's pages say today.** Its website is closed to programs. Our copies are from November 24 and 25, 2026, the page on OpenAI is a copy in the Internet Archive."]
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Holden Karnofsky', '-', '27d8846bfed0'), ('S1', 'Holden Karnofsky', '-', '93bd134c1275'), ('S1', 'Holden Karnofsky', '-', 'a06143b26c98'), ('S1', 'Holden Karnofsky', '-', '539fa1eb26e6'), ('S1', 'Holden Karnofsky', '-', '4b69c5fbe05f'), ('S1', 'Holden Karnofsky', '-', 'adc3a4c758cb'), ('S1', 'Holden Karnofsky', '-', '3928a1c77971'), ('S1', 'Holden Karnofsky', '-', 'bd431e7a5580'), ('S2', 'Holden Karnofsky', '-', '92bb61102484'), ('S2', 'Holden Karnofsky', '-', '70299a348aa5'), ('S3', 'Open Philanthropy', '-', '2558f53df487'), ('S3', 'Open Philanthropy', '-', '6182785f1948'), ('S4', 'Open Philanthropy', '-', 'c9a925055906'), ('S4', 'Open Philanthropy', '-', '3fa94d5d94d2'), ('S5', 'Anthropic', '-', '1c0edf1e9505'), ('S6', 'Coefficient Giving', '-', '1ce06b89243a'), ('S7', 'Jacob Steinhardt', '-', 'cc2bbc3d433a'), ('S7', 'Jacob Steinhardt', '-', '7bf215862ace'), ('S8', 'Anthropic', '255', '42c2b3633e86'), ('S8', 'Anthropic', '256', '53c62aa759ba'), ('S8', 'Anthropic', '293', '672b751a1416')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_four_grants.tsv': [('December 31, 2019', 'University of California, Berkeley', 'AI Safety Research (Jacob Steinhardt)', '$1,111,000', 'S9'), ('November 17, 2022', 'Jacob Steinhardt', 'AI Alignment Research', '$100,000', 'S9'), ('May 13, 2025', 'University of California, Berkeley', 'Compute Resources for AI Safety Research (Jacob Steinhardt)', '$2,587,634', 'S9'), ('February 13, 2026', 'Jacob Steinhardt', 'Compute Funds for AI Safety Research', '$130,000', 'S9')], 'the_numbers.tsv': [('chance of an AI as big as the industrial revolution within 20 years, his view of May 2016', 'at least 10%', 'With that said, I am comfortable saying that I think there is a nontrivial likelihood (at least 10% with moderate robustness, and at least 1% with high robustness) of transformative AI within the next 20 years.', 'S1'), ('grant to OpenAI, March 27, 2017', '$30,000,000', 'The Open Philanthropy Project recommended a grant of $30 million ($10 million per year for 3 years) in general support to OpenAI.', 'S4'), ("committed under the donor's AI label, 640 grants, list of December 21, 2026", '$1,170,554,275', 'the sum of the 640 rows', 'S9')], 'the_three_friends.tsv': [('Dario Amodei', "housemate of Karnofsky, paid for work for GiveWell's priorities", 'S2', 'co-founder of Anthropic, runs it', 'S8', '-'), ('Chris Olah', 'adviser and close friend', 'S1', 'co-founder of Anthropic', 'S8', '-'), ('Jacob Steinhardt', 'scientific adviser of Open Philanthropy', 'S3', 'professor at Berkeley, head of Transluce, a nonprofit AI lab', 'S7', '$3,928,634')], 'what_he_wrote.tsv': [('May 6, 2016', 'Holden Karnofsky', 'website of Open Philanthropy', "The technical advisors I have spoken with the most on this topic are close friends I've met through GiveWell and effective altruism: Dario Amodei, Chris Olah and Jacob Steinhardt.", 'S1'), ('May 6, 2016', 'Holden Karnofsky', 'website of Open Philanthropy, the next sentence', 'They are all relatively junior (as opposed to late-career) researchers; they do not constitute a representative sample of researchers; there are therefore risks in leaning too heavily on their thinking.', 'S1')]}
SHOWN={'the_four_grants.tsv': ['day', 'to', 'title', 'dollars'], 'the_numbers.tsv': ['what', 'number'], 'the_three_friends.tsv': ['friend', 'then', 'now'], 'what_he_wrote.tsv': ['day', 'who', 'words', 'source_id']}
# files with their hashes
DATA={'data/recount.py': 'c9f66b5d74919731333eb5dc90fe9d168013cacccbfdfe3e2d5a69936637e775'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(9)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(21)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
        if a not in AD.values() and a not in ['https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/half_of_the_ai_money_went_to_ten_groups']: bad('address '+a)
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
