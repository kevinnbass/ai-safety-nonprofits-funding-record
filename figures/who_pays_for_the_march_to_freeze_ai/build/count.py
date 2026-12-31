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
README=['# The group behind London\'s March to Freeze AI writes that a large part of the money it could get today is "only available on the condition of public anonymity". Its first reason why: "They work for an AI company"', '| Day | What | In the words of the paper |', '| July 24, 2026 | The director, on money from people at AI companies | ["I\'m not going to stop them from helping our cause."', '| November 2026 | The prospectus for donors, on the past few months | ["donations or donation commitments totally around £550,000"', '| December 22, 2026 | The privacy policy of the march, on London | ["your details go to PauseAI UK and not to us"', '| December 25, 2026 | The governance page of PauseAI UK | ["only available on the condition of public anonymity"', '## The march', '"March to Freeze AI" is on March 13, 2027, in [San Francisco, New York and London', '. They want it to be the biggest demonstration for AI safety ever. By the page 1,264 people had signed up at 8:13 AM CST on December 25, 2026, 1,055 for London and 209 for San Francisco. New York came later.', "Two groups run it. The part in the United States belongs to a project of a group with the name Ban RSI. London's is run by PauseAI UK. A new [privacy policy", 'of December 30, 2026 still sends the names from the United Kingdom there. The one of December 22, 2026 said:', 'PauseAI UK [on its marches so far', ': 60 people in June 2025, 300 in February 2026, 1,300 on November 21, 2026.', '## What the group writes about its donors', 'From [its page on governance', ', whole:', 'And these are the reasons:', "The group doesn't say that it has donors from AI companies. It says why a donor may not want to be named.", '**The rules that go with it.** Above £1,000 the group asks for name, email and country. Above £10,000 it also asks where the money comes from, about big interests in AI, and this:', "The board has to approve every donor above £10,000 a year. What it hears from them isn't published:", '## What its director writes', 'Joseph Miller is the director. On July 24, 2026 Miller [explained the rules', ". First, what somebody might suspect who doesn't trust the group:", 'Then why a donor may want to stay anonymous, with the same five reasons. The first one has a footnote:', 'And at the end:', '## The money', "From [the group's prospectus for donors", 'of November 2026:', '| What | Dollars | Pounds |', '| all of 2025, what the group cost, page 21 | $34,500 | £26,100 |', '| January to June 2026, what it cost, page 21 | $51,500 | £38,400 |', '| the past few months, donations and promises, page 22 | $725,000 | £550,000 |', "The first two numbers are the group's own careful estimates of what it cost, with the time that the head office's staff put in. Page 22:", 'On [another page', "the group writes that this is $725,000. Until the summer of 2026 PauseAI's head office [paid the bills", '## The $800,000 that everybody talks about', 'The Future of Life Institute, a big funder in AI safety, had [a call for grants', 'with a list of examples. One of them:', 'Three of the picks:', '| Group | Dollars | For what, in our words |', '| Stichting PauseAI, the head office in the Netherlands | $500,000 | training students and workers to organize |', '| PauseAI US | $200,000 | public awareness and community |', '| Evitable | $100,000 | against superintelligence, for an international moratorium |', "That's $800,000 together, and it's public. The $500,000 are for a training project, by the institute's page. Nothing here shows that this money paid for the march in London.", '## The plan', 'The prospectus has two scenarios "where PauseAI UK has a positive impact". The first one, page 16, is a lobby:', 'Its last paragraph is on page 17:', 'The second one, page 17, whole:', 'So in both plans something goes wrong with AI, a "warning shot" in the first one and a catastrophe in the second one. It\'s something they want to stop. The protests after it are in the plan.', '## What speaks for them', '- **They say all of this themselves,** on their own pages.', "- **They'd rather have every donation in public.** They write it twice.", '- **The board knows the big donors,** asks about foreign powers and sends the money back if somebody wants to steer the group with it.', '- **The group thanks some of its donors by name** [on its page for donations', ', 61 of them on December 25, 2026, without sums.', '- **They turned down $20,000** from a fund for AI safety grants, [the Sunlight Fund', '- **The people who march are real.** Most of them will never be paid for it, Miller writes.', "- **The institute's grants are public.**", '## What is in this folder', '- **The tables:** [the days', ", [the group's money", ', [the picks of the institute', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read these papers and wrote this. The march is against companies like Anthropic. Please read them yourself.', '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder and looks up the reasons, the money, the sign-ups and the picks again. Its last line is `recount: PASS`.']
LIMITS=['# What this page does not show', "- **That somebody at an AI company pays for the march.** The group writes why a donor may want to stay anonymous. It doesn't say that it has such donors.", '- **That Anthropic, OpenAI or another company pays for it.** Nothing here says that.', "- **That nobody knows the donors.** The group's board knows those who give more than £10,000 a year, and the group knows the names above £1,000.", "- **That all donors stay unnamed.** Some are thanked by name on the group's website.", '- **That they want a catastrophe.** One of their two scenarios has a catastrophe in it, the other one a "warning shot", and they want to stop both.', "- **That the institute's money paid for the march in London.** It went to other groups and for other projects.", '- **How much of the £550,000 has arrived.** The group writes "donations or donation commitments".', "- **Who pays for San Francisco and New York.** That's another group, and this page doesn't look into it.", "- **Who really comes.** The numbers of the marches are the group's own."]
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S8', 'March to Freeze AI', '-', '99a9bcdb0194'), ('S1', 'PauseAI UK', '-', 'f103f2d37178'), ('S1', 'PauseAI UK', '-', 'aabf1a0cfefd'), ('S1', 'PauseAI UK', '-', '03592fae3350'), ('S1', 'PauseAI UK', '-', 'aeb92a21dee0'), ('S1', 'PauseAI UK', '-', 'bff42a850783'), ('S1', 'PauseAI UK', '-', 'a45393eeccd6'), ('S1', 'PauseAI UK', '-', 'aeb74eab9096'), ('S1', 'PauseAI UK', '-', '05a6159fac3f'), ('S1', 'PauseAI UK', '-', 'af57b7e9413d'), ('S2', 'Joseph Miller', '-', '8cb25aec0f1b'), ('S2', 'Joseph Miller', '-', '18a3c2740c1a'), ('S2', 'Joseph Miller', '-', '655a8fda95be'), ('S2', 'Joseph Miller', '-', '5c98e18a13b9'), ('S2', 'Joseph Miller', '-', '56d68cbbf4ba'), ('S2', 'Joseph Miller', '-', '558c3eecc20f'), ('S2', 'Joseph Miller', '-', 'c0f734bbdfc3'), ('S2', 'Joseph Miller', '-', 'e5a0c1a75dcf'), ('S2', 'Joseph Miller', '-', '1fe9a1d82266'), ('S3', 'PauseAI UK', '22', '49ecc8d32512'), ('S9', 'Future of Life Institute', '-', '8251de65f103'), ('S3', 'PauseAI UK', '16', '6d255f67ccef'), ('S3', 'PauseAI UK', '17', '8da87a010c39'), ('S3', 'PauseAI UK', '17', 'f96baf53e8e8'), ('S3', 'PauseAI UK', '17', 'aeb8db36d453'), ('S3', 'PauseAI UK', '17', 'f5337e57b348'), ('S3', 'PauseAI UK', '17', '9b913681a088')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_days.tsv': [('July 24, 2026', 'The director, on money from people at AI companies', "I'm not going to stop them from helping our cause.", 'S2'), ('November 2026', 'The prospectus for donors, on the past few months', 'donations or donation commitments totally around £550,000', 'S3'), ('December 22, 2026', 'The privacy policy of the march, on London', 'your details go to PauseAI UK and not to us', 'S8'), ('December 25, 2026', 'The governance page of PauseAI UK', 'only available on the condition of public anonymity', 'S1')], 'the_money.tsv': [('costs_2025', 'all of 2025, what the group cost, page 21', '34500', '26100', 'S3'), ('costs_first_half_2026', 'January to June 2026, what it cost, page 21', '51500', '38400', 'S3'), ('money_2026', 'the past few months, donations and promises, page 22', '725000', '550000', 'S3, S5')], 'the_picks.tsv': [('Stichting PauseAI, the head office in the Netherlands', '$500,000', 'training students and workers to organize'), ('PauseAI US', '$200,000', 'public awareness and community'), ('Evitable', '$100,000', 'against superintelligence, for an international moratorium')]}
SHOWN={'the_days.tsv': ['day', 'what', 'words'], 'the_money.tsv': ['what', 'dollars', 'pounds'], 'the_picks.tsv': ['group', 'dollars', 'for_what']}
# files with their hashes
DATA={'data/recount.py': '7e0c8c4e740c185f7405d161b0d6766250461889ef88b2a7eb37bbab5ac0813f'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(9)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(27)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
