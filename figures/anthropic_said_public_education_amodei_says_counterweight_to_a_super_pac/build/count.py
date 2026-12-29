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
README=['# Anthropic said "public education". Amodei says "counterweight" to a super PAC.', 'Dario Amodei, the chief executive of Anthropic, wrote on X on December 6, 2026 (Central time) what the company did in 2025 and 2026: "', '" ([the post', "Leading the Future is a super PAC. It reported $75,000,000 from Andreessen Horowitz, from Greg Brockman, the president of OpenAI, and from Anna Brockman, Greg Brockman's wife: [$50,000,000 in 2025", 'and [$25,000,000 in 2026', ". The post doesn't say who the counterweight is, and it gives no sum.", 'One group has used the same words about itself. "', '", its spokesperson told [The Intercept', 'in an article of October 29, 2026.', 'Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its money can\'t be used to influence elections: "', '" ([July 21, 2026', "So in July the company's words were public education and policy, and in December its chief executive's word is counterweight. It reads as the giver's own word on what the money was for. More than that the post doesn't say.", '## The words, day by day', '| Day | Who | Words |', '| November 25, 2025 | [Public First, when it was announced', '| February 12, 2026 | [Anthropic, on its first $20 million', '| June 30, 2026 | [Public First Action, on why it was founded', '| July 21, 2026 | [Anthropic, on both gifts', '| October 9, 2026 | [Brad Carson, co-founder of Public First', '| October 29, 2026 | [the spokesperson of Public First', '| December 6, 2026 | [Dario Amodei, on 2025 and 2026', 'The election was on November 3, 2026. Public First is the name under which the group was announced: a nonprofit, which is Public First Action today, and two super PACs. A third super PAC bears the name Public First.', '## Who gave to Leading the Future', '| Giver | Dollars |', '| Andreessen Horowitz, as A16Z Capital Management | $50,000,000 |', '| Anna Brockman, wife of Greg Brockman | $12,500,000 |', '| Greg Brockman, president of OpenAI | $12,500,000 |', '| Perplexity, as Perplex AI | $100,000 |', "That's every gift with a giver's name in its [first", '[reports', ', August 15, 2025 to November 23, 2026. The rest of its $76,021,919 is interest and other receipts.', '## What speaks against a big reading', "- **Amodei doesn't name Public First Action.** The post doesn't name the $40 million, either. That the two belong together is the reading of this page.", '- **A counterweight doesn\'t have to be about elections.** A nonprofit can answer a super PAC with ads on AI rules, with polls and with talks in Congress. The group\'s first release also says that it\'s "', '- **There is a second group like that.** The Intercept names Guardrails Alliance, too. No paper that we opened shows a gift from Anthropic to it.', '- **Anthropic said a part of this in February 2026.** The page of the first gift says that "', 'oppose these efforts" and that "', '" ([February 12, 2026', '). So the rivalry was no secret.', '- **"We" can be more than the company.** Amodei gave [$1,000,000 of personal money', 'to the super PAC Public First on May 4, 2026, and people who work at Anthropic gave, too.', "- **Brad Carson speaks of the group's goal, not of Anthropic's.** By the same article the first donors had promised about $30 million before Anthropic came. Carson also said there that Anthropic has no say in how the group is run.", '- **"Defeat" is explained by Carson in the next sentence:** "', '## The tables and the sources', '- **The tables:** [the words by day', ', [who gave to Leading the Future', ', [its six reports', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '## How to check it', 'python3 -m pip install -r build/requirements.txt', 'python3 -IB build/count.py --check', 'It draws the card again and compares every pixel, and holds the page against its tables. The last line is `count: PASS`. With copies of the sources in a folder, `python3 -IB build/count.py --papers FOLDER` looks up every quotation and makes the table of givers again with [this program', '. The two passages on the card are the words of saved copies of the post and of the page, set in a plain font and marked by us.']
LIMITS=['# What this page does not show', "- **That Anthropic's money went to a super PAC.** Nothing here says so. Anthropic says that it can't be used to influence elections.", '- **That the money paid for an ad.** Whose money Public First Action passed on is on no public page.', '- **Whom Amodei means.** The post names no group and gives no sum.', '- **What the gift agreements say.** We found no public copy.', '- **That a promise or a rule was broken.** Nothing here says so. A company may pay for one side of a debate on its own rules.', '- **That Anthropic hid the rivalry.** It wrote about the political organizations on the other side on the day of the first gift.', '- **Every word on it.** Other talks and interviews may say more.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Dario Amodei', '-', 'e2920e48b04f'), ('S1', 'Dario Amodei', '-', '704609d1ff7a'), ('S2', 'a spokesperson of Public First', '-', 'caa72ed2f495'), ('S3', 'Brad Carson', '-', '94f535e05131'), ('S3', 'Brad Carson', '-', '23601defa88d'), ('S4', 'Public First Action', '-', 'f01d89ca06e0'), ('S5', 'Public First Action', '-', 'eaaee3a8613a'), ('S5', 'Public First Action', '-', 'ccb3aef2a83d'), ('S6', 'Anthropic', '-', 'b042aaf9b3f3'), ('S6', 'Anthropic', '-', '4ab4df5f398b'), ('S7', 'Anthropic', '-', '0df39fa9cfdb')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'its_reports.tsv': [('1939734', 'August 15 to December 31, 2025', '$50,100,000'), ('1963186', 'January 1 to March 31, 2026', '$25,000,000'), ('1993396', 'April 1 to June 30, 2026', '$0'), ('2022785', 'July 1 to September 30, 2026', '$0'), ('2035844', 'October 1 to 14, 2026', '$0'), ('2057215', 'October 15 to November 23, 2026', '$0')], 'the_words_by_day.tsv': [('November 25, 2025', 'Public First, when it was announced', 'countering anti-safeguard super PACs in 2026', 'S5'), ('February 12, 2026', 'Anthropic, on its first $20 million', 'Public First Action is working to fill that gap', 'S6'), ('June 30, 2026', 'Public First Action, on why it was founded', "as a counterweight to the AI industry's political machine", 'S4'), ('July 21, 2026', 'Anthropic, on both gifts', "Both of our donations were made exclusively to support Public First Action's public education and policy mission, and cannot be used to influence the election of any candidate for federal, state, or local office.", 'S7'), ('October 9, 2026', 'Brad Carson, co-founder of Public First', 'The goal when we started was to defeat Leading the Future', 'S3'), ('October 29, 2026', 'the spokesperson of Public First', 'Public First was founded as a counterweight to Leading the Future', 'S2'), ('December 6, 2026', 'Dario Amodei, on 2025 and 2026', 'funding a counterweight to Leading the Future', 'S1')], 'who_gave_to_leading_the_future.tsv': [('Andreessen Horowitz, as A16Z Capital Management', '$50,000,000', 'yes'), ('Anna Brockman, wife of Greg Brockman', '$12,500,000', 'yes'), ('Greg Brockman, president of OpenAI', '$12,500,000', 'yes'), ('Perplexity, as Perplex AI', '$100,000', 'no')]}
SHOWN={'its_reports.tsv': ['report'], 'the_words_by_day.tsv': ['day', 'who', 'words'], 'who_gave_to_leading_the_future.tsv': ['giver', 'dollars']}
# files with their hashes
DATA={'data/count_words.py': '902e55edf050d7316b07f86b93246012ae1ce3b2c8fc1a0d4c0fd4f54557286b'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(14)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(11)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
    ok=lambda x,w: None if x else bad(w); sys.path.insert(0,str(O/'build')); sys.path.insert(0,str(O/'data')); import draw_card,csv,count_words as c
    AL=(O/'ALT.txt').read_text(encoding='utf-8').strip(); FT=draw_card.FOOT.translate(fix)
    ok(T.split('\n')[0]=='# '+'Anthropic said "public education". Amodei says "counterweight" to a super PAC.' and T.split('\n')[2]=='!['+AL+'](CARD.png)' and AL.startswith('A card with two photographed passages side by side, under the title: '+'Anthropic said "public education". Amodei says "counterweight" to a super PAC.'+' ') and ' '.join(draw_card.HEAD).translate(fix)=='Anthropic said "public education". Amodei says "counterweight" to a super PAC.','the title, the picture line or the words under the picture')
    ok(AL.endswith('At the foot: '+FT),'the foot of the card stands in other words under the picture')
    for n,x in {'CARD.png': 'c6819eed27d69c6bb1094e12b6dcabac5ead9085c580ed2665a12ef8e2b481cf', 'build/crops/december.png': '4e6426b1c64351f44ca842b3de4c958a5ae1e4c44293f63b6e4d54d191a85047', 'build/crops/july.png': '750d973a139445db4deb5aa3ad0627aac9126b3ca67f857db6c54ca9151d2795', 'sources.tsv': '494a36a646553e4aff61fd4cddaa8f4fc31dc2e6ad67e0c44ad03fbf992f79b6', 'ALT.txt': '06c24fa905b97940355a9418212efa47038b19acce4fc3fbcef2ef92b7e35cb2', 'build/draw_card.py': '62c5f58c26bacd01547b88c47c17c582782dd3cea85a1488d096a6c099792728', 'build/requirements.txt': 'daa2f5551b1576335b6af9b067b957bbcc40c53e08c01447b4ebc19a0141db37'}.items(): ok(hashlib.sha256((O/n).read_bytes()).hexdigest()==x,'changed: '+n)
    GI,RE,WO=(rows('tables/'+n+'.tsv') for n in ('who_gave_to_leading_the_future','its_reports','the_words_by_day')); v=lambda s:int(s.strip('$').replace(',',''))
    ok([(r['giver'].split(',')[0],r['dollars'],r['on_the_card']) for r in GI]==[('Andreessen Horowitz','$50,000,000','yes'),('Anna Brockman','$12,500,000','yes'),('Greg Brockman','$12,500,000','yes'),('Perplexity','$100,000','no')],'the givers')
    ok(sum(v(r['dollars']) for r in GI)==sum(v(r['gifts']) for r in RE)==75100000 and len(RE)==6,'the givers and the reports'); ok(draw_card.rival()=='$75 million' and '$75 million' in AL and 'It reported $75,000,000 from' in T and '[$50,000,000 in 2025]' in T and '[$25,000,000 in 2026]' in T,'the sum on the card')
    ok([r['day'] for r in WO]==['November 25, 2025','February 12, 2026','June 30, 2026','July 21, 2026','October 9, 2026','October 29, 2026','December 6, 2026'],'the days')
    ok(all('| '+r['day']+' | ['+r['who']+']('+AD[r['source_id']]+') | "'+r['words']+'" |' in T for r in WO) and {r['words'] for r in WO}<={z['words'] for z in Q},'the words by day')
    ok('The election was on November 3, 2026.' in T and [p[0] for p in draw_card.PANELS]==['JULY 21, 2026','DECEMBER 6, 2026'],'the two days')
    ok(draw_card.GOAL.translate(fix)=='"The goal when we started was to defeat Leading the Future."' and draw_card.WHO=='Brad Carson, October 9, 2026','the sentence of the co-founder')
    # ---- the sentences of fairness
    for x in ('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its money can\'t be used to influence elections','The post doesn\'t say who the counterweight is, and it gives no sum.','More than that the post doesn\'t say.','**Amodei doesn\'t name Public First Action.**','**A counterweight doesn\'t have to be about elections.**','**There is a second group like that.**','No paper that we opened shows a gift from Anthropic to it.','**Anthropic said a part of this in February 2026.**','So the rivalry was no secret.','**"We" can be more than the company.**','of personal money','**Brad Carson speaks of the group\'s goal, not of Anthropic\'s.**','has no say in how the group is run','**"Defeat" is explained by Carson in the next sentence:**'): ok(x in T,'a sentence of fairness: '+x[:60])
    for x in ('That Anthropic\'s money went to a super PAC.','That the money paid for an ad.','Whom Amodei means.','What the gift agreements say.','That a promise or a rule was broken.','That Anthropic hid the rivalry.','Every word on it.'): ok('**'+x+'**' in LI,'a limit: '+x)
    ok(FT=="Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its money can't be used to influence elections. Amodei's post doesn't name the group and gives no sum.",'the foot of the card')
    for z,n in zip(Q,[1, 4, 2, 3, 1, 1, 1, 1, 1, 2, 2],strict=True): ok((Y+AL).count(z['words'])==n,'a quotation stands on the page less or more often than it was set: '+z['id'])
    # ---- words that must not stand
    ow=re.sub(r'\]\(http[^)]*\)',']',Y+AL)
    for z in sorted(Q,key=lambda z:-len(z['words'])): ow=ow.replace(z['words'],' ')
    w=re.search(r'\bbought\b|\bcoordinat|\bhypocri|\billegal|\blied?\b|\badmit|\bAnthropic\'s ads?\b|\b(he|him|his|she|her|hers)\b',ow,re.I)
    if w: bad('a word that must not stand: '+w[0])
    n=draw_card.difference(draw_card.draw()); ok(n==0,f'the card: {n} pixels differ'); print(n,'pixels of the card differ')
    if '--papers' in sys.argv:
        PP=Path(sys.argv[sys.argv.index('--papers')+1]); have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in PP.rglob('*') if p.is_file()}; X=have[next(z['sha256_of_the_saved_file'] for z in S if z['file']=='ltf_1939734.fec')].parent
        for n,(hd,L) in c.tables(X).items(): ok([tuple(map(str,r)) for r in L]==[tuple(r.values()) for r in rows('tables/'+n)] and list(rows('tables/'+n)[0])==hd,'made again: '+n)
        tot=0
        for r in RE:
            hd=next(l for l in (X/f"ltf_{r['report']}.fec").read_text(encoding='utf-8',errors='replace').split('\n') if l.startswith('F3X')).replace('"','').split('\x1c'); i=next(k for k,x in enumerate(hd) if x.count('.')==1 and x.replace('.','').isdigit()); tot+=round(100*float(hd[i+1]))
        ok(tot==7602191908 and '$76,021,919' in T,'all receipts')
        ok('2026-05-04\t1000000.00\tDario Amodei' in (X/'our_public_first.tsv').read_text(encoding='utf-8'),'the personal gift')
        am=(X/'amodei_20261207.json').read_text(encoding='utf-8'); ok('Public First' not in am and 'Mon Dec 07 05:42:52 +0000 2026' in am,'the post and its day')
        ip=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',(X/'ipm_oct9.html').read_text(encoding='utf-8'))); ok('early donors committed about $30 million to the effort, and that was before Jack Clark' in ip and 'No one has any say in the governance' in ip.translate(fix),'the interview'); ok('Guardrails Alliance, another new super PAC set up to counter Leading the Future' in re.sub(r'<[^>]+>','',(X/'intercept_20261029.html').read_text(encoding='utf-8')).translate(fix),'the second group')
        print('the papers read and the tables made again')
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
