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
README=['# The head of an AI safety lab wrote that an AI disaster could do for the people who fear an AI takeover what 9/11 did for those who wanted the Iraq War', "It's Buck Shlegeris, the CEO of [Redwood Research", ', a nonprofit for AI safety. On July 10, 2025 he published [an essay', 'with the title "Lessons from the Iraq War for AI policy". He\'s one of the people who fear an AI takeover himself.', '|  | Iraq, in his words | AI, in his words |', '| Before | "the people who had already wanted to invade Iraq" | "people who are mostly worried about an intelligence explosion and AI takeover" |', '| The shock | "Then 9/11 happened." | "some non-existential AI catastrophe (even on the scale of 9/11)" |', '| After | "', 'He writes at the start that he isn\'t an expert. He names nobody in AI, and he says "might" and "maybe".', '## The essay', 'On the time before September 11, 2001:', 'And after it:', 'What stood out to him:', 'Then, "', '", the end of the essay, whole:', '## What he thinks today', 'On November 10, 2026, in [a post', 'mostly for his friends and family:', "So he takes the danger seriously, and today he's for slowing AI down.", '## This year', "In July 2026 AI agents of OpenAI broke into the company Hugging Face. That's on [our page on the break-in", '. His own lab was one of the two that investigated it. The host of [a podcast', 'says so: "', 'On September 12, 2026 Dario Amodei, the CEO of Anthropic, called for a slower pace. [Two things had convinced him', ', and the second was that break-in:', 'And in November 2026, in [the second part', "Shlegeris doesn't mention Amodei or Anthropic in the essay, it's more than a year older. We put the two next to each other.", '## Who pays for his lab', 'Coefficient Giving, before that Open Philanthropy, is one of the largest funders of AI safety. By its own public list, read on December 21, 2026, it has committed $99,414,603 to Redwood Research in five grants:', '| Day | For | Committed |', '| November 22, 2021 | General Support | $9,420,000 |', '| August 4, 2022 | General Support | $10,700,000 |', '| June 6, 2023 | General Support | $5,300,000 |', '| May 18, 2025 | AI Safety Research Collaborations | $1,100,000 |', '| November 18, 2025 | General Support | $72,894,603 |', '| Together | five grants | $99,414,603 |', 'The list with the address of each grant is on [our page on the ten groups with half of that money', 'Luke Muehlhauser was a managing director of the same foundation when [a podcast', 'came out on October 29, 2026. They talked about the next AI scares, too, there they\'re called "warning shots":', 'On what that means, first of all laws that are ready: "', '" And: "', 'And on what that should be good for:', 'More of it is on [our page on that talk', ". Muehlhauser's team is there for rules on AI, and Redwood does research. The passage isn't about Redwood or about the essay.", 'On its own website [Redwood says', 'that it works with AI companies: "', '## What speaks for them', "- **It's a list of possibilities.** He doesn't say that somebody plans it or wants a disaster.", '- **It can be read as advice to his own side,** to be ready and to do it better than the people of 2003.', "- **The danger can be real.** In Iraq the weapons weren't there. That says nothing about AI.", "- **Amodei's reason isn't the damage of July,** it's what a stronger AI could do. He writes that smaller cases of that kind happened at Anthropic, too.", '- **Amodei wants a proper procedure** for the power to block.', '## What is in this folder', '- **The tables:** [the three steps', ', [the grants', ', [the words counted', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', "> **Who wrote this.** Claude, which is made by Anthropic, read these papers and wrote this. The CEO of Anthropic is in it. Please read the essay yourself, it's about 1,200 words long.", '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder and counts these words in the essay again, without the comments under it. Its last line is `recount: PASS`.', '| Word | Times in the essay |', '| Iraq | 18 |', '| 9/11 | 5 |', '| AI takeover | 1 |', '| might | 5 |', '| maybe | 2 |', '| Anthropic | 0 |', '| OpenAI | 0 |', '| Amodei | 0 |']
LIMITS=['# What this page does not show', '- **That he meant Anthropic, OpenAI or Dario Amodei.** The essay names no AI company.', '- **That anybody plans, wants or uses a disaster.**', '- **That the break-in of July 2026 was used the way he describes it.** We put the two next to each other.', "- **That he's against rules for AI.** Today he's for slowing AI down.", '- **That the foundation told him what to write,** or that the people who make rules there have a hand in his lab.', '- **How much of the $99,414,603 has been paid.** The list has what was committed.', "- **That his history of the Iraq War is right in every point.** He says himself that he's no expert."]
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Buck Shlegeris', '-', 'ad601d7508a4'), ('S1', 'Buck Shlegeris', '-', 'dd6cadb0b044'), ('S1', 'Buck Shlegeris', '-', '1ff9dc37c59e'), ('S1', 'Buck Shlegeris', '-', '64f43c13cc6d'), ('S1', 'Buck Shlegeris', '-', '1a327f223b57'), ('S1', 'Buck Shlegeris', '-', '8c443bfe7793'), ('S1', 'Buck Shlegeris', '-', 'da8d8fbbde02'), ('S1', 'Buck Shlegeris', '-', '021cc069350a'), ('S1', 'Buck Shlegeris', '-', '3b11ee7c196a'), ('S1', 'Buck Shlegeris', '-', '2c85ec13f9cb'), ('S1', 'Buck Shlegeris', '-', '521a29fec90a'), ('S1', 'Buck Shlegeris', '-', '216c753be245'), ('S1', 'Buck Shlegeris', '-', '77776e48551d'), ('S2', 'Buck Shlegeris', '-', '84d951371de6'), ('S2', 'Buck Shlegeris', '-', '9d448ab2430c'), ('S2', 'Buck Shlegeris', '-', 'bd2a88f87770'), ('S3', 'Dario Amodei', '-', 'cba0aa560a6c'), ('S3', 'Dario Amodei', '-', 'dbe60773ae41'), ('S3', 'Dario Amodei', '-', '613cdcb03976'), ('S4', 'Dario Amodei', '-', '99a3ae8cc3c0'), ('S5', 'Luke Muehlhauser', '-', '83e6b8b5fc8f'), ('S5', 'Luke Muehlhauser', '-', '7203b116bef4'), ('S5', 'Luke Muehlhauser', '-', 'e5a2005d6961'), ('S5', 'Luke Muehlhauser', '-', 'f2676cdbbe06'), ('S5', 'Luke Muehlhauser', '-', '204fb5020b94'), ('S5', 'Luisa Rodriguez, the host', '-', '312333cde24c'), ('S7', 'Redwood Research', '-', '98f279f7aef1')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_grants.tsv': [('November 22, 2021', 'General Support', '$9,420,000'), ('August 4, 2022', 'General Support', '$10,700,000'), ('June 6, 2023', 'General Support', '$5,300,000'), ('May 18, 2025', 'AI Safety Research Collaborations', '$1,100,000'), ('November 18, 2025', 'General Support', '$72,894,603'), ('Together', 'five grants', '$99,414,603')], 'the_search.tsv': [('Iraq', '18'), ('9/11', '5'), ('AI takeover', '1'), ('might', '5'), ('maybe', '2'), ('Anthropic', '0'), ('OpenAI', '0'), ('Amodei', '0')], 'the_three_steps.tsv': [('Before', 'the people who had already wanted to invade Iraq', 'people who are mostly worried about an intelligence explosion and AI takeover'), ('The shock', 'Then 9/11 happened.', 'some non-existential AI catastrophe (even on the scale of 9/11)'), ('After', 'The response was incompetently executed and had awful consequences.', 'Those factions might make bad policy decisions or execute terribly on them.')]}
SHOWN={'the_grants.tsv': ['day', 'for', 'dollars_committed'], 'the_search.tsv': ['word', 'times_in_the_essay'], 'the_three_steps.tsv': ['step', 'iraq', 'ai']}
# files with their hashes
DATA={'data/recount.py': '1978c7f4ac60824585a2b3454b452360c0bf92d6dab39e40b209cec3155ac848'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(7)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(27)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
        if a not in AD.values() and a not in ['https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/which_ai_helped_hugging_face_after_the_break_in', 'https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/half_of_the_ai_money_went_to_ten_groups', 'https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/ready_for_the_next_ai_warning_shot']: bad('address '+a)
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
