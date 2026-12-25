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
README=['# An AI safety group wrote that most plans on AI focus on "accumulating power into the hands of a small elite", and its example is Open Philanthropy', '| Place | Who | When | In the words of the paper |', '| OpenAI | Holden Karnofsky, who ran Open Philanthropy, on the board; two researchers there, Dario Amodei and Paul Christiano, were its advisors | March 2017 | ["live in the same house as Holden"', '| Anthropic | Holden Karnofsky, husband of its president Daniela Amodei | since January 2025 | ["has been employed by us since January 2025"', '| Biden\'s White House | Jason Matheny, founding director of CSET, later one of the first trustees of Anthropic | March 2021 | ["CSET Founding Director Jason Matheny now serves as the Deputy Assistant to the President for Technology and National Security"', '| Biden\'s Commerce Department | two people of CSET with the title "Commerce Department Fellow" | pages of August 2023 and November 2024 | ["at the U.S. Department of Commerce"', '| Congress | the fellows of the Horizon Institute | December 2026 | ["places fully-funded fellows at federal agencies, congressional offices, and think tanks"', '## What they wrote', 'ControlAI is a group that wants superintelligence banned all over the world. On [its website', 'stands a long page, "Designing the DIP". DIP is its own plan. Before that it says what\'s wrong with the plans of the others:', 'Then it gives an example. "EA" means effective altruism, and "EAs" are the people in it:', 'And this is its judgment:', "Open Philanthropy has been called Coefficient Giving since November 2025. No author stands on ControlAI's page. The words were the same in [our copy of November 25", 'and on December 25, 2026.', '## Step by step, against the papers', 'ControlAI says how it went. This is each step with a paper of its own.', '### OpenAI', "[Open Philanthropy's own page on the grant", ', as the Internet Archive had it on November 13, 2025:', 'It says why it did that:', 'And it says who already knew whom. This is the whole part with the title "Relationship disclosures":', "The grant stands on [the donor's list", 'under March 27, 2017.', "Karnofsky isn't on that board anymore. [Fortune", 'wrote in February 2025:', '### Anthropic', "One part of that doesn't fit the dates. Anthropic was founded in January 2021, and the FTX Future Fund [began in February 2022", ". So the fund can't have helped to start it.", "These two things stand in [Anthropic's prospectus", ', on pages 256 and 293:', '### Washington', 'CSET is the Center for Security and Emerging Technology at Georgetown University. [Founders Pledge', ', which recommended it to donors, writes:', "By [the donor's own list", "it's four grants for AI from 2019 to 2026, $104,420,000 together. That makes it the biggest name on [that list", 'Its founding director is Jason Matheny. [CSET wrote', "when he left for Joe Biden's White House:", 'Later, in 2023, he was one of [the first trustees of Anthropic', '. The trust picks most of its board:', 'He left the trust in December 2023.', 'Two people of CSET had the title "Commerce Department Fellow". This is what CSET\'s pages say about [the first', ', last changed on November 22, 2024, and [the second', ', last changed on August 28, 2023. Joe Biden was president on both days:', '### Congress', 'ControlAI writes about the Horizon Institute:', '[Horizon says', 'what it does:', '[Good Ventures', ', the foundation of Dustin Moskovitz and Cari Tuna, stands behind Open Philanthropy:', 'On its tax return it reported [$11,837,990 for Horizon', ', for the year until June 30, 2023. [Horizon says', 'that it has many donors:', '## Who says that', "ControlAI isn't neutral. It's a rival with a plan of its own, and that plan is a worldwide ban. The same page says:", 'It looks for donors for that, too.', "We looked for ControlAI's own donors on 50 saved pages of its websites and in the lists of the Survival and Flourishing Fund from 2019 to 2026, and found no name. In [the lobby register of the German parliament", 'its American arm names one giver, and that\'s "Secure Future Research". That\'s [its own British company', 'under an older name.', '## What speaks for Open Philanthropy', '- **It put this on its own page.** The board seat, the house and the engagement stand on the page about the grant.', '- **"Placing" is ControlAI\'s word.** The papers show grants and jobs. None of them shows that Open Philanthropy sent somebody into a job.', '- **People change jobs.** Experts on AI are few, and the government needs them.', '- **Holden Karnofsky wrote his view down for everybody.** In [the post that ControlAI links to', 'he hopes for companies and governments that move with caution:', "- **No answer found.** We looked for an answer of Open Philanthropy or Karnofsky to ControlAI's page and found none. That doesn't mean that there isn't one.", '## What is in this folder', '- **The tables:** [the five places', ', [the money', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read these papers and wrote this. The page is about Anthropic, too. Please read them yourself.', '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', "The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder, adds up the grants again and looks up ControlAI's sentences in both copies of its page. Its last line is `recount: PASS`."]
LIMITS=['# What this page does not show', '- **That Open Philanthropy sent, steered or planted anybody.** "Placing" is ControlAI\'s word. The papers show grants, a seat on a board and jobs.', "- **That ControlAI speaks for all of AI safety.** It's one group, and it's a rival of the others.", "- **That every sentence of ControlAI is right.** One isn't by the dates that we have: the FTX Future Fund began after Anthropic did.", '- **That Open Philanthropy or FTX founded Anthropic.**', "- **Who else lived in the house.** The page of the grant names three people. It doesn't say since when or until when.", '- **That the house or the engagement was the reason for the grant.** Open Philanthropy gives other reasons, and it told its readers about the house itself.', '- **That anybody broke a rule.**', '- **That Horizon belongs to one donor.** It says that nobody provides a majority of its money.', '- **Who pays ControlAI.** We found no list.', "- **How long the page has been there.** It quotes an essay of March 2025, so it's younger than that. Our first copy is from November 25, 2026.", '- **That the people named agreed with each other,** or with their former employers, on what the government should do.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'ControlAI', '-', '03513c63134a'), ('S1', 'ControlAI', '-', 'cffbd641ef5c'), ('S1', 'ControlAI', '-', '52619a362cad'), ('S1', 'ControlAI', '-', '6aebf3c6858f'), ('S1', 'ControlAI', '-', '0ca3c0664d1a'), ('S1', 'ControlAI', '-', 'edc2bc7efe05'), ('S1', 'ControlAI', '-', '9595c5017272'), ('S1', 'ControlAI', '-', '186a5506a375'), ('S1', 'ControlAI', '-', '9f45873bbf3e'), ('S1', 'ControlAI', '-', '06b511c7a325'), ('S1', 'ControlAI', '-', 'e7de1c436d7c'), ('S1', 'ControlAI', '-', 'a19a174e74aa'), ('S3', 'Open Philanthropy', '-', 'c9a925055906'), ('S3', 'Open Philanthropy', '-', '2a9aa91e15b8'), ('S3', 'Open Philanthropy', '-', '530306191a59'), ('S3', 'Open Philanthropy', '-', '3fa94d5d94d2'), ('S5', 'Fortune', '-', 'a13a691d4e4f'), ('S4', 'Anthropic', '256', '599d100c58dd'), ('S4', 'Anthropic', '293', '672b751a1416'), ('S6', 'Founders Pledge', '-', 'f1d884d03237'), ('S8', 'CSET', '-', 'e9511e76438a'), ('S9', 'Anthropic', '-', '6fc6c3039f31'), ('S10', 'CSET', '-', '5b2ed47eff15'), ('S11', 'CSET', '-', 'a737ebadd1d7'), ('S12', 'Horizon', '-', 'e03b83e6cc55'), ('S17', 'Horizon', '-', '3875734e6626'), ('S13', 'Good Ventures', '-', '9e179703fd60'), ('S16', 'Holden Karnofsky', '-', '36499812b406')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_five_places.tsv': [('OpenAI', 'Holden Karnofsky, who ran Open Philanthropy, on the board; two researchers there, Dario Amodei and Paul Christiano, were its advisors', 'March 2017', 'live in the same house as Holden', 'S3'), ('Anthropic', 'Holden Karnofsky, husband of its president Daniela Amodei', 'since January 2025', 'has been employed by us since January 2025', 'S4'), ("Biden's White House", 'Jason Matheny, founding director of CSET, later one of the first trustees of Anthropic', 'March 2021', 'CSET Founding Director Jason Matheny now serves as the Deputy Assistant to the President for Technology and National Security', 'S8'), ("Biden's Commerce Department", 'two people of CSET with the title "Commerce Department Fellow"', 'pages of August 2023 and November 2024', 'at the U.S. Department of Commerce', 'S11'), ('Congress', 'the fellows of the Horizon Institute', 'December 2026', 'places fully-funded fellows at federal agencies, congressional offices, and think tanks', 'S12')], 'the_money.tsv': [('OpenAI', '$30,000,000', 'grant of March 27, 2017, for three years', 'S7'), ('CSET', '$104,420,000', 'four grants for AI, January 25, 2019 to April 2, 2026', 'S7'), ('Horizon Institute, from Good Ventures', '$11,837,990', 'July 1, 2022 to June 30, 2023', 'S14')]}
SHOWN={'the_five_places.tsv': ['place', 'who', 'when', 'what_the_paper_says'], 'the_money.tsv': []}
# files with their hashes
DATA={'data/recount.py': 'feb4eff62141f41d8c68bc05c9e36077376ae9ff5a200762a841041922d39edf'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(18)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(28)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
        if a not in AD.values() and a not in ['https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/the_five_who_quit_the_ftx_future_fund', 'https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/half_of_the_ai_money_went_to_ten_groups']: bad('address '+a)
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
