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
README=['# A man at Anthropic wrote that if he had a magic button that stops all progress toward human-level AI for 50 years, he\'d "absolutely press that button"', '| Day | Who | Where | Words |', '| October 25, 2023 | Evan Hubinger | [LessWrong, the button', '| October 2024 | Dario Amodei | [his essay Machines of Loving Grace, the century of medicine', '| September 9, 2026 | Evan Hubinger | [X, the danger', '| December 13, 2026 | Dario Amodei | [to CBS, asked if there is a 10% chance that AI kills all humans in the next decade', '## The button', 'In October 2023 [an essay on LessWrong', 'asked people in the field to say openly that AI should be stopped, if that\'s what they think. Its title is "Lying is Cowardice, not Strategy". Evan Hubinger [answered under it', ', on October 25, 2023, 02:53 UTC. This is the whole answer:', 'AGI is short for artificial general intelligence, an AI that can do about everything a person can.', 'Further down in the same discussion he wrote:', 'And he used a magic button once more, for the climate:', '## Who he is', 'In January 2023 he announced [his new job', 'On December 25, 2026 [his profile', "had him as the head of Alignment Stress-Testing at Anthropic, that's one of its safety teams. It also says:", '## The century of medicine', 'A year after the button Dario Amodei, the CEO of Anthropic, wrote [an essay on how much good AI could do', "It's a prediction, and he says so. In another place of the same essay:", 'On the list of what might come:', 'He speaks of "powerful AI". The word AGI he doesn\'t like, he writes there.', '## What they say about the danger in 2026', "[Hubinger's post on X", "of September 9, 2026, 01:27 UTC, that's the evening of September 8 in the US. It had 43,396,309 views on December 25, 2026, 10:29 AM Central:", '"Jacob" is Jacob Coxon, who left Anthropic in September 2026. CBS asked Amodei about it in [an interview', 'that it put online on December 13, 2026:', 'Amodei answered:', '## What speaks for both of them', "- **There is no such button.** Hubinger wrote what he'd do if there were one.", "- **He's against an order to stop.** He doesn't think that a general pause by governments would be good policy.", '- **He speaks for himself,** not for Anthropic, and he says so in his profile.', '- **He says that Anthropic is trying its best.**', '- **Amodei says that he sees the danger, too,** and puts it "much lower".', '- **All of it is public.** They wrote it themselves.', '## What is in this folder', '- **The tables:** [the four passages', 'and [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256. CBS has the transcript in the data of its page, and [a small program', 'takes it out.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read these pages and wrote this. Both men work at the company that made it. Please read the pages yourself.', '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder, looks up the four passages with the words right before and behind them, and reads the days of the two posts and the number of views. Its last line is `recount: PASS`.']
LIMITS=['# What this page does not show', '- **That he would still press it today.** He wrote it in October 2023. His post of 2026 is about the danger, not about the button.', '- **That he works against his company,** or that he slows anything down there.', '- **That Anthropic wants to stop AI.**', '- **That he said it about every kind of AI.** He wrote "all AGI progress". AGI is the kind of AI that can do about everything a person can.', '- **That medicine would stand still without AI.** Amodei compares 50 to 100 years of work by people with 5 to 10 years with AI.', "- **That the century of medicine will come.** It's a prediction.", "- **How big the danger is.** The two men disagree on that, and this page doesn't decide it.", '- **How fast AI gets better, or that it goes on after 50 years as it was before.** The line on the card is our drawing. It has no measure upward, and he gave no numbers but the 50 years.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Evan Hubinger', '-', '027eed1945c9'), ('S1', 'Evan Hubinger', '-', '6929f025486d'), ('S1', 'Evan Hubinger', '-', '0558e0517fd6'), ('S1', 'Evan Hubinger', '-', '048042dd4d63'), ('S1', 'Evan Hubinger', '-', 'd4f3550e078b'), ('S3', 'Evan Hubinger', '-', 'd49f6564f056'), ('S4', 'Evan Hubinger', '-', 'd452fc9f4507'), ('S5', 'Dario Amodei', '-', '6c46a2f8685a'), ('S5', 'Dario Amodei', '-', 'bc0cfd2a2e44'), ('S5', 'Dario Amodei', '-', '0a5465ad2b9a'), ('S5', 'Dario Amodei', '-', 'dbac3e1bbefe'), ('S6', 'Evan Hubinger', '-', '6869ec18622c'), ('S6', 'Evan Hubinger', '-', '509239bf721d'), ('S6', 'Evan Hubinger', '-', 'd30f00b60699'), ('S7', 'Ross Douthat for CBS', '-', '902ce34094dc'), ('S7', 'Ross Douthat for CBS', '-', '62b3339fb232'), ('S7', 'Dario Amodei', '-', '41f428a0f8a4')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'what_they_wrote.tsv': [('October 25, 2023', 'Evan Hubinger', 'LessWrong, the button', "I'm happy to state on the record that, if I had a magic button that I could press that would stop all AGI progress for 50 years, I would absolutely press that button.", 'S1'), ('October 2024', 'Dario Amodei', 'his essay Machines of Loving Grace, the century of medicine', 'To summarize the above, my basic prediction is that AI-enabled biology and medicine will allow us to compress the progress that human biologists would have achieved over the next 50-100 years into 5-10 years.', 'S5'), ('September 9, 2026', 'Evan Hubinger', 'X, the danger', 'Jacob is correct here—we really do earnestly believe AI could kill all humans!', 'S6'), ('December 13, 2026', 'Dario Amodei', 'to CBS, asked if there is a 10% chance that AI kills all humans in the next decade', "No. My view is two things. One, my view is the chance is much lower than that. And two, I don't think probabilities are the right way to think about this.", 'S7')]}
SHOWN={'what_they_wrote.tsv': ['day', 'who', 'where', 'words']}
# files with their hashes
DATA={'data/cbs_transcript.py': '3c41d69a342fb833b8a6c6914cba964e3641f85a878b93614bf6324a0d197099', 'data/recount.py': 'f6d7b07e15f0e8a47262356f228d3008422432d8096cea64ceae300834e7c3b5'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(7)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(17)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
