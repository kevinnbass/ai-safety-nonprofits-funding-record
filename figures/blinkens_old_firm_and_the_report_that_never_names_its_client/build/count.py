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
README=["# $540,000 for Blinken's firm. The report never names its client.", 'In February 2020 Open Philanthropy, today Coefficient Giving, hired WestExec Advisors for a report on how the Pentagon should test its AI. Antony Blinken had founded WestExec with three others in 2017. The report came out in October 2020. It has 36 pages and three authors, and it never names the client. In January 2021 one of the authors, Avril Haines, was Director of National Intelligence, and Blinken was Secretary of State.', 'The donor is the biggest one of AI safety. [80,000 Hours', 'writes of it: "', 'The donor\'s own page put the contract at "up to $310,000" first, then at $390,000, and since May 2021 at $540,000.', '**What speaks against a big reading:**', '- **The donor printed the contract itself, before the report was out.** The first copy that we have is of [September 24, 2020', '. The donor says that it doesn\'t do that for most contracts: "', '- **The contract was for writing the report and for getting it out.** So money after October 2020 can be for getting it out.', '- **No paper that we have says why the sum went up.** The donor only says: "', "- **No paper that we have says that Blinken worked on the report,** or that the contract had anything to do with a job in the government. The first author, Michèle Flournoy, had been named in the press for the top job at the Pentagon and didn't get it.", "- **It wasn't the only firm of people from the top of the government.** In September 2020 the same donor hired [the firm of Condoleezza Rice, Stephen Hadley and Robert Gates", ", too, for $25,000 ([the donor's list", '- **Haines worked little for the firm.** Haines to the Senate: "', '" The pay was $68,706 in three years. The $540,000 is the firm\'s contract, not Haines\'s.', "- **The client's name wasn't unknown.** It stood on the donor's own page before the report was out, and since January 2021 it stands in Haines's answers to the Senate. What we add, as far as our searches go, is how the sum grew, beside a report that names no client.", '- **In 2020 there was no Anthropic.**', "## The price on the donor's page", '| Day of the copy | What the page says |', '| [September 24, 2020', '| up to $310,000 |', '| [November 27, 2020', '| $390,000 |', '| [March 4, 2021', '| $390,000 |', '| [December 23, 2026', '| $540,000 |', 'The first three are copies in the Internet Archive. The sentence on the first, with the purpose:', 'The same sentence on the second and the third has "', '" The donor\'s list today has "', '## The report', '[Building Trust through Testing', ', by Michèle Flournoy, Avril Haines and Gabrielle Chefitz, October 2020. The words "Open Philanthropy", "client" and "donor" stand in it 0 times. On page 2 it says where its advice comes from: "', 'It asks for money, too. On the Pentagon: "', '" On Congress: "', "It was presented on October 6, 2020 at [Georgetown's Center for Security and Emerging Technology", ". The page on the event doesn't name the donor. The same donor had recommended $55,000,000 over five years for [that center", "in January 2019. [WestExec's own page", "on the report, of October 2020, doesn't name the donor either. Nor does [FedScoop", ', which wrote about the report the next day.', '## The answer to the Senate', 'Before the vote on Haines, Senator John Cornyn asked in writing: "', '" [The answer', 'One of the subjects of the work was "', '" Haines didn\'t say which client the report was for.', '## The people', '| Who | At the time | Later |', '| Antony Blinken | co-founder of [WestExec', ', 2017 | Secretary of State from January 26, 2021 ([Wikipedia', '; on November 30, 2026 the firm [announced the return', ' as a partner |', '| Avril Haines | consultant for WestExec to July 2020, co-author of the report | Director of National Intelligence from January 21, 2021 ([Wikipedia', '| Luke Muehlhauser | handled the contract at Open Philanthropy | in April 2023 [on the Effective Altruism Forum', "| Dustin Moskovitz and Cari Tuna | [the donor's report on 2024", '" | Moskovitz was in [Anthropic\'s first big round', 'of money in May 2021. Moskovitz on [Bluesky', ', March 30, 2026: "', '## The tables and the sources', '- **The tables:** [the price by day', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '## How to check it', 'python3 -m pip install -r build/requirements.txt', 'python3 -IB build/count.py --check', 'It draws the card again and compares every pixel, and holds the page against its tables. The last line is `count: PASS`. With copies of the sources in a folder, `python3 -IB build/count.py --papers FOLDER` counts the words in the report again and looks up every quotation. It knows the files by their SHA-256.']
LIMITS=['# What this page does not show', '- **Why the contract grew.** No paper that we have says so. It was for writing the report and for getting it out.', '- **That the money was paid.** The page speaks of a contract that was recommended, and we have no bill.', '- **That Blinken worked on the report,** or knew who the client was.', "- **That the contract had to do with a job in the government.** The days stand beside each other, and that's all.", "- **That anybody kept the donor's name back on purpose.** The donor printed the contract on its own site.", '- **That Haines told the Senate who the client for the report was.** Haines named four clients.', "- **That the report's advice was wrong,** or that the Pentagon took it.", '- **Whose idea the report was.**', "- **What other clients hired WestExec for.** The firm doesn't print a list."]
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Open Philanthropy', '-', '86920ea7076a'), ('S2', 'Open Philanthropy', '-', '021d71c41cfa'), ('S4', 'Coefficient Giving', '-', '5863d02019fb'), ('S4', 'Coefficient Giving', '-', '478e7b669b20'), ('S4', 'Coefficient Giving', '-', 'ff7368c8e74f'), ('S6', 'the report', '6', 'db6262b8a9fe'), ('S6', 'the report', '18', 'c1dcd0cdcedc'), ('S6', 'the report', '28', '16916863e852'), ('S7', 'Senator John Cornyn', '2', 'ac6404b3b628'), ('S7', 'Avril Haines', '2', '1c2f229c59ad'), ('S7', 'Avril Haines', '2', '3d101316a320'), ('S7', 'Avril Haines', '2', 'f5e0e4f12e67'), ('S16', 'Luke Muehlhauser', '-', 'd4ce261a4a15'), ('S17', 'Coefficient Giving', '-', '8e88c34f211a'), ('S20', '80,000 Hours', '-', '89b7dbc40981'), ('S19', 'Dustin Moskovitz', '-', '3425456a469c')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_price.tsv': [('2020-09-24', 'up to $310,000', '310000', 'S1'), ('2020-11-27', '$390,000', '390000', 'S2'), ('2021-03-04', '$390,000', '390000', 'S3'), ('2026-12-23', '$540,000', '540000', 'S4')]}
SHOWN={'the_price.tsv': ['the_donors_page_says', 'dollars']}
# files with their hashes
DATA={}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(21)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(16)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
    ok=lambda x,w: None if x else bad(w); sys.path.insert(0,str(O/'build')); import draw_card,datetime
    AL=(O/'ALT.txt').read_text(encoding='utf-8').strip()
    ok(T.split('\n')[0]=='# '+"$540,000 for Blinken's firm. The report never names its client." and T.split('\n')[2]=='!['+AL+'](CARD.png)' and AL.startswith('Three panels under the title: '+"$540,000 for Blinken's firm. The report never names its client."+' ') and ' '.join(draw_card.HEAD)=="$540,000 for Blinken's firm. The report never names its client.",'the title, the picture line or the words under the picture')
    for n,x in {'CARD.png': '58a90e712e4d77df29d64d38667e1e15a906dc3065d00fced4e525c25b7d2327', 'sources.tsv': 'e3c3c52d87941f26b9f3d6a2922aa6f3e0d7252ea90ccc77d4f9312d9bb94e77', 'ALT.txt': '0fc5f8a75509c19b58dbc2910ef6f60a0d5251c68fb868ac5dba222c00c9b480', 'build/draw_card.py': '028c79edeeda8d15ad4eb2aac0c4fd94bb7227fbdb9ef4a2e31b58a1eb8a775b', 'build/requirements.txt': 'daa2f5551b1576335b6af9b067b957bbcc40c53e08c01447b4ebc19a0141db37', 'build/crops/cover.png': 'fa3335ab554f38561a3e354f48698268851541870b53b8493ab2736ddf3a51e7', 'build/crops/senate.png': '383d6bd6ad2fdb54c03f66c051c67c75b72777baa4acbf991ae56ef84217c656', 'build/crops/advice.png': '11dc6be3a48f46a25c9816cea795c60a3bef3b6a9c4d44a8b1d77ce65b555eb9'}.items(): ok(hashlib.sha256((O/n).read_bytes()).hexdigest()==x,'changed: '+n)
    PR=rows('tables/the_price.tsv'); d=draw_card.numbers()
    ok([(r['day'],r['the_donors_page_says'],r['dollars'],r['source_id']) for r in PR]==[('2020-09-24','up to $310,000','310000','S1'),('2020-11-27','$390,000','390000','S2'),('2021-03-04','$390,000','390000','S3'),('2026-12-23','$540,000','540000','S4')],'the price by day')
    for r in PR: ok(f"]({AD[r['source_id']]}) | {r['the_donors_page_says']} |" in T,'the row of '+r['day'])
    ok(int(PR[3]['dollars'])-int(PR[0]['dollars'])==230000 and 'at "up to $310,000" first, then at $390,000, and since May 2021 at $540,000' in T,'the three sums in the text')
    ok((datetime.date(2021,1,21)-datetime.date(2020,10,6)).days==107 and dict(draw_card.EVENTS).keys()=={'2020-10-06','2021-01-21','2021-01-26'} and 'from January 26, 2021' in T and 'from January 21, 2021' in T and 'presented on October 6, 2020' in T,'the days')
    # ---- the sentences of fairness
    for x in ('**The donor printed the contract itself, before the report was out.**','**The contract was for writing the report and for getting it out.** So money after October 2020 can be for getting it out.','**No paper that we have says why the sum went up.**','**No paper that we have says that Blinken worked on the report,**',"**It wasn't the only firm of people from the top of the government.**",'too, for $25,000','**Haines worked little for the firm.**','$68,706 in three years',"The $540,000 is the firm's contract, not Haines's.","**The client's name wasn't unknown.** It stood on the donor's own page before the report was out",'**In 2020 there was no Anthropic.**',"Haines didn't say which client the report was for."): ok(x in T,'a sentence of fairness is missing: '+x[:60])
    for x in ('Why the contract grew.','That the money was paid.','That Blinken worked on the report,','That the contract had to do with a job in the government.',"That anybody kept the donor's name back on purpose.",'That Haines told the Senate who the client for the report was.','Whose idea the report was.'): ok('**'+x+'**' in LI,'a limit is missing: '+x)
    for x in ('The contract was for writing the report and for getting it out. The donor had it on its own website before the report was out.','No paper that we have says why the price went up, that Blinken worked on the report, or that the contract had to do with a job in the government','less than a day a month for the firm, for $68,706 in three years','the firm of Condoleezza Rice, Stephen Hadley and Robert Gates in 2020, too, for $25,000','In 2020 there was no Anthropic yet.'): ok(x in draw_card.FOOT,'the foot of the card: '+x)
    for z,n in zip(Q,[1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],strict=True): ok((Y+AL).count(z['words'])==n,'a quotation stands on the page less or more often than it was set: '+z['id'])
    # ---- words that must not stand
    ow=re.sub(r'\]\(http[^)]*\)',']',Y+AL)
    for z in sorted(Q,key=lambda z:-len(z['words'])): ow=ow.replace(z['words'],' ')
    for x in (r'\b(he|she|him|her|hers|his|himself|herself)\b',r'\bsecret(ly)?\b|\bhid\b|\bhidden\b|\billegal|\breward|\badmitted|\bbribe|\bin return\b',r"Anthropic's investor|Anthropic (paid|hired)",r'because they took office|after they took office',r'was paid \$540,000',r'\border(ed|s|ing)?\b',r'firm of Democrats|\bpayer\b'):
        m=re.search(x,ow,re.I)
        if m and m[0].lower()!='secret': bad('a word that must not stand: '+m[0])
    for p in O.rglob('*'):
        if p.is_file() and p.suffix in ('.md','.tsv','.txt'):
            t=p.read_text(encoding='utf-8')
            if re.search(r'[\w.]+@[\w-]+\.\w{2,}|\(?\b\d{3}\)?[ -]\d{3}-\d{4}\b',t): bad('a telephone number or an e-mail in '+p.name)
    n=draw_card.difference(draw_card.draw()); ok(n==0,f'the card: {n} pixels differ'); print(n,'pixels of the card differ')
    if '--papers' in sys.argv:
        have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; pdf=have[next(z['sha256_of_the_saved_file'] for z in S if z['source_id']=='S6')]
        t=subprocess.run(['pdftotext',str(pdf),'-'],capture_output=True).stdout.decode('utf-8','replace'); c={w:len(re.findall(w,t,re.I)) for w in ('open philanthropy','client','donor','coefficient giving')}; ok(not any(c.values()) and t.count('\f')==36,'the words in the report: '+repr(c)); ok('Avril Haines' in t and 'WestExec Advisors' in t,'the report names its author and its firm')
        L=[l.split('\t') for l in have[next(z['sha256_of_the_saved_file'] for z in S if z['source_id']=='S5')].read_text(encoding='utf-8').split('\n')]; m={(r[1],r[3],r[4]) for r in L if len(r)>4}; ok({('Rice, Hadley, Gates & Manuel LLC','25000','2020-09-18'),('WestExec','540000','2020-02-20'),('Center for Security and Emerging Technology','55000000','2019-01-25')}<=m,"the donor's list"); print('words counted in the report again',c)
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
