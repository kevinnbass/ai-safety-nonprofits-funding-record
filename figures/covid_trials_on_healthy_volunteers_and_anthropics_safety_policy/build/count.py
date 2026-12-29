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
README=['# 18 of 36 healthy volunteers got Covid. On purpose.', 'In March 2021 a team in London began to give 36 healthy volunteers Covid on purpose, with drops in the nose. The British government paid for the study. A campaign called 1Day Sooner had spoken up for such trials, and Open Philanthropy, now Coefficient Giving, funded the campaign. Holden Karnofsky, who once ran Open Philanthropy, works at Anthropic today and led the rewrite of its safety policy.', '## The study', '| People | What | Source |', '| 36 | healthy volunteers aged 18 to 30 got drops with the virus in the nose | Imperial College London |', '| 18 | became infected | Health Research Authority |', '| 16 | of these had symptoms | Health Research Authority |', '| 13 | of the infected lost their sense of smell for a time | Imperial College London |', "| 3 | of these didn't have it back fully within 90 days and were getting better | Imperial College London |", '| 36 | finished the study healthy | Health Research Authority |', '[Imperial College London', 'on the sense of smell:', "[Britain's Health Research Authority", 'on the result, and on what was different this time:', '[A study of 2024', 'looked at the same volunteers for a year. It says that such an infection', 'It compares 18 who were infected with 16 who weren\'t. "', '## The campaign and its funder', "By [the funder's own archive", 'of its grant pages 1Day Sooner\'s "', '". The page goes on:', '| Month | Dollars | What the page is about | Grant investigator on the page |', '| May 2020 | $500,000 | Covid trials | Holden Karnofsky |', '| November 2020 | $600,000 | Covid trials | Holden Karnofsky |', '| November 2021 | $2,000,000 | trials for several neglected diseases | not named |', '| October 2023 | $1,000,000 | trials for several diseases, clean indoor air | not named |', '| February 2025 | $3,000,000 | trials in general, rules and policy | not named |', 'The two awards of 2020 are $1,100,000. Both pages have the line "', '". Karnofsky was, by [Carnegie\'s page', ', Open Philanthropy\'s "', '". All five awards make $7,100,000, and the last three are for other diseases and other work. Others paid the campaign, too: by [their tax returns', 'the Rainwater Charitable Foundation $750,000 in 2020 and the Mercatus Center $300,000 in its year to August 2021.', 'In September 2020 1Day Sooner petitioned the government for a center where such trials could be done ([its release', ', [the petition', '). In October [the government announced', 'such studies, with 33.6 million pounds of its own. **No paper that we have says that the campaign or its funder moved the government,** and the petition got 1,138 of 10,000 signatures.', "## Anthropic's safety policy", '[Version 1.0', 'of September 19, 2023, page 4:', "That promise isn't in [version 3.0", "of February 24, 2026. It commits to a delay in two cases (page 16): when Anthropic is clearly in the lead, and when all competitors have strong safety measures and Anthropic hasn't caught up with them. [Version 3.4", 'of July 8, 2026 adds that "', 'The promise had stood in other words until then: version 3.0 says of version 2.0, of October 2024, that it changed things "', '" (page 17).', 'Holden Karnofsky [wrote on the day of version 3.0', 'that some people would be upset about "', '". Karnofsky adds that Anthropic "', '", and goes on:', 'The reason that Karnofsky gives there:', 'By [the prospectus', ', page 293, Karnofsky "', '## What speaks against a big reading', '- **They were volunteers.** "', '" ([the study', '- **Six got a drug as soon as tests had found the virus.** "', '" ([the study', '- **An ethics committee approved it,** a special one of the Health Research Authority, set up for these studies.', '- **They got money for their time.** "', '" ([the study', '- **All 36 finished the study healthy,** and the changes in memory and thinking were small.', '- **The study had a use after the vaccine, too.** Britain [approved its first vaccine', 'on December 2, 2020, three months before the first drop. The study was also to prepare tests of "', '" ([its summary', '- **Many scientists were for such trials.** There was "', '" ([Rutgers', '- **The policy and the trials are two things.** What they have in common is one person.', '## The tables and the sources', '- **The tables:** [the awards', ', [two others who paid', ', [the study in numbers', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '## How to check it', 'python3 -m pip install -r build/requirements.txt', 'python3 -IB build/count.py --check', 'It draws the card again and compares every pixel, and holds the page against its tables. The last line is `count: PASS`. With copies of the sources in a folder, `python3 -IB build/count.py --papers FOLDER` looks up every quotation and counts the awards again with [this program', '. The photographs on the card are cut from the policy by [this program', 'and from the post by [this one']
LIMITS=['# What this page does not show', '- **That the donor paid for the infections.** The British government paid for the study.', '- **That the campaign moved the government.** No paper says it.', "- **That Open Philanthropy was the campaign's only giver.** It wasn't.", '- **That anybody was forced.** All of them agreed in writing.', '- **That anybody was harmed for good.** All 36 finished the study healthy. The study of 2024 says that the clinical meaning of the small changes is unclear.', '- **That the vaccine was there for everybody in March 2021.** It was approved. Giving it out took months.', "- **That Karnofsky decided on the awards alone.** The pages name an investigator and don't say who decided.", '- **That Anthropic will never pause.** The policy has two cases for a delay, and the company says that it would consider more.', '- **That the one led to the other.** Nothing here says that the trials had to do with the policy.', "- **Who the volunteers are.** Their names don't matter here."]
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Open Philanthropy', '-', '7f78270ee4da'), ('S1', 'Open Philanthropy', '-', 'b41bb3a44a62'), ('S1', 'Open Philanthropy', '-', '8d9a520730c1'), ('S11', 'Carnegie Endowment', '-', '740de3cafb1a'), ('S3', 'Health Research Authority', '-', '33ef0c9fe907'), ('S3', 'Health Research Authority', '-', '34c2a1c58f53'), ('S2', 'Imperial College London', '-', '2d26d97c964e'), ('S4', 'the study of 2024', '-', '23b69a68286a'), ('S4', 'the study of 2024', '-', '135a1e1f70ec'), ('S4', 'the study of 2024', '-', 'b58772943207'), ('S4', 'the study of 2024', '-', '3f7974888e08'), ('S5', 'Health Research Authority', '-', '2ff7f48cf4e5'), ('S10', 'Rutgers University', '-', '0fcaee2b9520'), ('S4', 'the study of 2024', '-', '58f305fd5da8'), ('S14', 'Anthropic', '17', 'cf7042cba074'), ('S16', 'Holden Karnofsky', '-', '5e9cf7cf46d8'), ('S16', 'Holden Karnofsky', '-', '0716f0130284'), ('S13', 'Anthropic', '4', '52e3bcccad1a'), ('S15', 'Anthropic', '17', '5b206e52f7f2'), ('S16', 'Holden Karnofsky', '-', '033cb36d5120'), ('S16', 'Holden Karnofsky', '-', '491fa6bb0ef7'), ('S12', 'Anthropic', '293', '8af16c113300')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'others_who_paid.tsv': [('Rainwater Charitable Foundation', '$750,000', '2020-12-31', 'COVID RESEARCH', '202113199349104826'), ('Mercatus Center', '$300,000', '2021-08-31', 'University Research & Teaching /Education Grants', '202230409349300513')], 'the_awards.tsv': [('May 2020', '$500,000', 'Covid trials', 'Holden Karnofsky'), ('November 2020', '$600,000', 'Covid trials', 'Holden Karnofsky'), ('November 2021', '$2,000,000', 'trials for several neglected diseases', 'not named'), ('October 2023', '$1,000,000', 'trials for several diseases, clean indoor air', 'not named'), ('February 2025', '$3,000,000', 'trials in general, rules and policy', 'not named')], 'the_trial.tsv': [('36', 'healthy volunteers aged 18 to 30 got drops with the virus in the nose', 'Imperial College London'), ('18', 'became infected', 'Health Research Authority'), ('16', 'of these had symptoms', 'Health Research Authority'), ('13', 'of the infected lost their sense of smell for a time', 'Imperial College London'), ('3', "of these didn't have it back fully within 90 days and were getting better", 'Imperial College London'), ('36', 'finished the study healthy', 'Health Research Authority')]}
SHOWN={'others_who_paid.tsv': ['who', 'dollars'], 'the_awards.tsv': ['month', 'dollars', 'what_the_page_is_about', 'grant_investigator_on_the_page'], 'the_trial.tsv': ['people', 'what', 'source']}
# files with their hashes
DATA={'data/count_covid.py': 'd6576c5e02c4c44487cb83886fb4924c473a2e91cb39d87fc72864e2bc2d75a7'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(17)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(22)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
    # ---- the numbers of the page and of the card, worked out again
    ok=lambda x,w: None if x else bad(w); sys.path.insert(0,str(O/'build')); sys.path.insert(0,str(O/'data')); import draw_card,count_covid as c
    AL=(O/'ALT.txt').read_text(encoding='utf-8').strip(); v=lambda t:int(t.strip('$').replace(',',''))
    ok(T.split('\n')[0]=='# '+'18 of 36 healthy volunteers got Covid. On purpose.' and T.split('\n')[2]=='!['+AL+'](CARD.png)' and AL.startswith('Three panels under the title: '+'18 of 36 healthy volunteers got Covid. On purpose.'+' ') and ' '.join(draw_card.HEAD)=='18 of 36 healthy volunteers got Covid. On purpose.','the title, the picture line or the words under the picture')
    for n,x in {'CARD.png': '7b7c97be8933152bbda1d3f66b7206a8ba96e849264331c0b5d6557ba23bf6b8', 'build/crops/policy.png': '6a259459f01db76c4b8ae7c808e720fb9d0b71cfd9e72cc75634f8d8063f1087', 'build/crops/change.png': '563211fc8b5e25982dae901e723d11222a4ca5048bf80e138a395a059debd381', 'build/crop_passages.py': 'f62920a18e5472eab7960c4c7c65d933590e6af62439c0cb8740596e297e667e', 'build/crop_pdf.py': '808b5d906dbcc8214ac4f255ae25c7015630f4173b7d7f351664a3904bad892d', 'sources.tsv': 'ed73fc8578d091256f97d4295d505ebd7f2cec9423681ec238bccd4474244a10', 'ALT.txt': 'e1bf888b2e805f4784e84d8c33d2b45d2891233c3bd4468728d0c6cb8d280e37', 'build/draw_card.py': '9176c6dff53a20d970c7bf535ccf0cf462d8393c5ee49788f840d47f8eefc6eb', 'build/requirements.txt': 'daa2f5551b1576335b6af9b067b957bbcc40c53e08c01447b4ebc19a0141db37'}.items(): ok(hashlib.sha256((O/n).read_bytes()).hexdigest()==x,'changed: '+n)
    A,G,OT=(rows('tables/'+n+'.tsv') for n in ('the_awards','the_trial','others_who_paid')); draw_card.numbers()
    ok(len(A)==5 and sum(v(r['dollars']) for r in A)==7100000 and [r['what_the_page_is_about'] for r in A[:2]]==['Covid trials']*2 and [r['grant_investigator_on_the_page'] for r in A[2:]]==['not named']*3 and [r['month'] for r in A]==['May 2020','November 2020','November 2021','October 2023','February 2025'],'the awards')
    ok([(r['people'],r['source']) for r in G]==[('36','Imperial College London'),('18','Health Research Authority'),('16','Health Research Authority'),('13','Imperial College London'),('3','Imperial College London'),('36','Health Research Authority')],'the study')
    ok([(r['who'],r['dollars'],r['year_ends']) for r in OT]==[('Rainwater Charitable Foundation','$750,000','2020-12-31'),('Mercatus Center','$300,000','2021-08-31')] and all(r['who']+' '+r['dollars'] in T for r in OT),'the others who paid')
    ok(all(x in T for x in ('The two awards of 2020 are $1,100,000.','All five awards make $7,100,000, and the last three are for other diseases and other work.','1,138 of 10,000 signatures','33.6 million pounds of its own','compares 18 who were infected with 16 who weren\'t')) and all(x in AL for x in ('$500,000','$600,000','36 dots')),'the numbers of the page')
    # ---- the sentences of fairness
    for x in ('The British government paid for the study.','**No paper that we have says that the campaign or its funder moved the government,**','It commits to a delay in two cases (page 16)','Others paid the campaign, too:','The promise had stood in other words until then:','**They were volunteers.**','**Six got a drug as soon as tests had found the virus.**','**An ethics committee approved it,**','**They got money for their time.**','**All 36 finished the study healthy,** and the changes in memory and thinking were small.','**The study had a use after the vaccine, too.**','**Many scientists were for such trials.**','**The policy and the trials are two things.**','The reason that Karnofsky gives there:'): ok(x in T,'a sentence of fairness is missing: '+x[:60])
    for x in ('That the donor paid for the infections.','That the campaign moved the government.','That Open Philanthropy was the campaign\'s only giver.','That anybody was forced.','That anybody was harmed for good.','That the vaccine was there for everybody in March 2021.','That Karnofsky decided on the awards alone.','That Anthropic will never pause.','That the one led to the other.','Who the volunteers are.'): ok('**'+x+'**' in LI,'a limit is missing: '+x)
    for x in ('The British government paid for the study, an ethics committee approved it, and the volunteers agreed in writing.','Six got an antiviral drug once tests had found the virus.','All 36 finished it healthy.','The smell came back within 90 days for all but three, who were getting better.','No paper says that the campaign moved the government.','The new policy still has two cases in which Anthropic would delay.'): ok(x in draw_card.FOOT,'the foot of the card: '+x[:60])
    for z,n in zip(Q,[1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],strict=True): ok((Y+AL).count(z['words'])==n,'a quotation stands on the page less or more often than it was set: '+z['id'])
    # ---- words that must not stand
    ow=re.sub(r'\]\(http[^)]*\)',']',Y+AL)
    for z in sorted(Q,key=lambda z:-len(z['words'])): ow=ow.replace(z['words'],' ')
    for x in (r'\bbrain damage|guinea pig|\bvetted|\bbought\b|\billegal|\bwife\b|\bmarried|\bspouse|\bvictim|\bsacrific',r'\b(he|him|his|she|her|hers)\b'):
        m=re.search(x,ow,re.I)
        if m: bad('a word that must not stand: '+m[0])
    for p in O.rglob('*'):
        if p.is_file() and p.suffix in ('.md','.tsv','.txt'):
            t=p.read_text(encoding='utf-8')
            if re.search(r'[\w.]+@[\w-]+\.\w{2,}|\(?\b\d{3}\)?[ -]\d{3}-\d{4}\b',t): bad('a telephone number or an e-mail in '+p.name)
    n=draw_card.difference(draw_card.draw()); ok(n==0,f'the card: {n} pixels differ'); print(n,'pixels of the card differ')
    if '--papers' in sys.argv:
        PP=Path(sys.argv[sys.argv.index('--papers')+1]); have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in PP.rglob('*') if p.is_file()}; X=have[next(z['sha256_of_the_saved_file'] for z in S if z['file']=='cg_grants_archive.csv')].parent
        for n,(h,L) in c.tables(X).items(): ok([tuple(map(str,r)) for r in L]==[tuple(r.values()) for r in rows('tables/'+n)] and list(rows('tables/'+n)[0])==h,'counted again: '+n)
        w=lambda f:norm((X/f).read_text(encoding='utf-8',errors='replace'))
        for f,W in (('petition_parliament.txt',('1,138',)),('petition_release_20200929.html',('1Day Sooner Petition To Prepare COVID-19 Human Challenge Trial Facilities',)),('uk_government_20201020.txt',('33.6 million government investment',)),('imperial_release.txt',('drops up the nose','volunteers aged 18-30 years')),('uk_vaccine_approval_20201202.txt',('has today been given approval for use',)),('study_cognition_2024.txt',('Ad Hoc Specialist Ethics Committee','06 March 2021'))):
            for x in W: ok(norm(x) in w(f),'not in its paper: '+x)
        p3=subprocess.run(['pdftotext',str(X/'rsp_v3_20260224.pdf'),'-'],capture_output=True).stdout.decode('utf-8','replace'); ok(norm('We commit to pause training') not in norm(p3) and norm('we will delay AI development and deployment as needed') in norm(p3),'version 3.0')
        print('the papers read and counted again')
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
            if b[:2]==b'PK': return {'-':''}  # a zip, read by the page's own program
            if b[:4]==b'%PDF':
                r=subprocess.run(['pdftotext','-raw',str(G[i]),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace').split('\f')
                d={str(k+1):norm(x) for k,x in enumerate(r)}; d['-']=norm(''.join(r)); return d
            t=b.decode('utf-8','replace')
            if b[:1]==b'{' and b[:5]!=b'{"y" ':
                out=[]
                def walk(o):
                    if isinstance(o,dict): [out.append(v) if k in('text','description','bio','action') and isinstance(v,str) else walk(v) for k,v in o.items()]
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
