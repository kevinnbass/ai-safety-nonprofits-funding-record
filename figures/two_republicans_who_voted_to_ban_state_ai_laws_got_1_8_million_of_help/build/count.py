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
README=['# $1.8 million for two Republicans who voted to ban state AI laws.', "On May 22, 2025 the House passed H.R. 1, President Trump's tax bill, by [215 to 214", '. One part of it was a ten-year ban on state AI laws: "', '" ([the bill as the House passed it', ', section 43201(c), with exceptions).', 'Celeste Maloy, a Republican from Utah, and Kevin Hern, a Republican from Oklahoma, voted yes. In May and June 2026 Defending Our Values PAC, the Republican super PAC of a group that wants safeguards on AI, spent [$998,739 and $808,341', "to help them. The group's other super PAC, Jobs and Democracy PAC, spent $599,445 against Gabe Evans, a Republican from Colorado who had voted the same way.", 'The group is Public First Action, a nonprofit. [93.7 percent', 'of what Defending Our Values PAC was given through November 23, 2026 came from it, and 77.0 percent of what Jobs and Democracy PAC was given.', 'Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its money can\'t be used to influence elections: the gifts "', '" ([July 21, 2026', ', and the first one [here', '). No filing says whose money paid for the ads.', '## The votes', '| Member | State | Where | Day | On | Vote | Result, yes to no |', '| Celeste Maloy | Utah | House, roll call 145 | May 22, 2025 | H.R. 1 with the ten-year ban, on passage | Yea | 215 to 214 |', '| Kevin Hern | Oklahoma | House, roll call 145 | May 22, 2025 | H.R. 1 with the ten-year ban, on passage | Yea | 215 to 214 |', '| Gabe Evans | Colorado | House, roll call 145 | May 22, 2025 | H.R. 1 with the ten-year ban, on passage | Yea | 215 to 214 |', '| Gabe Evans | Colorado | Energy and Commerce Committee, vote 14 | May 13, 2025 | an amendment to strike the ban | Nay | 24 to 29 |', 'The committee vote was on the ban alone. Frank Pallone, a Democrat, had offered an [amendment', "to strike it from the committee's [text", ', and it failed. The [vote sheet', 'has Evans among the 29 who voted against striking it, and the [transcript', 'has the "No". Maloy and Hern don\'t sit on that committee.', '| The House on May 22, 2025 | Yes | No | Present | Not voting |', '| Republicans | 215 | 2 | 1 | 2 |', '| Democrats | 0 | 212 | 0 | 0 |', 'On July 1, 2025 the Senate voted [99 to 1', 'for an amendment "', '" By then the Senate\'s own version tied the pause to federal money for broadband. The version that both houses passed in the end has no ban.', '## The money', '| Member | Super PAC |  | Dollars | First day | Last day | In November |', '| Celeste Maloy | Defending Our Values PAC | for | $998,739 | May 28, 2026 | June 16, 2026 | won |', '| Kevin Hern | Defending Our Values PAC | for | $808,341 | May 12, 2026 | May 12, 2026 | won |', '| Gabe Evans | Jobs and Democracy PAC | against | $599,445 | October 21, 2026 | October 21, 2026 | lost |', 'The dollars are what each super PAC reported to the Federal Election Commission for or against the candidate.', '## What the group says about state AI laws', '- On its website: "', '" and "', '" ([Issues', '- Brad Carson, one of its two founders, to Politico: it uses', 'to weigh whether to go into a race. One is "', '" ([September 17, 2026, as printed by Yahoo', '). Preemption means that federal law overrules state law.', '- In its [release', 'of November 4, 2026, on its winners: "', '" On the two members it says: "', '" and "', '" It doesn\'t mention their votes on H.R. 1.', '## The ad against Evans', '[The ad', 'shows "', '" with the words "H.R. 1, Roll Call 145, 5/22/25", see [the picture', '. That\'s the vote on the bill with the ban. It speaks of Medicaid, of health insurance premiums and of tax breaks. It says neither AI nor state laws. The same release says of Evans\'s opponent: "', '## What Anthropic says', 'Dario Amodei, its chief executive, on X: "', '" ([December 6, 2026', ', Central time).', '## What speaks against a big reading', '- **It was one section of a very long bill.** Whoever voted yes voted for the whole bill. Nothing that we found shows what the two thought of the ban that day.', "- **Almost every Republican voted yes,** 215 of 220. A super PAC that wants to help a Republican in the House hardly finds one who didn't.", '- **Maloy spoke up for the states later.** In a debate in June 2026, when the ads were running, Maloy said: "', '" ([Deseret News, June 16, 2026', '). The paper also wrote: "', '" ([June 23, 2026', '- **The group asks before it helps.** By the paper\'s account Chris Stewart, its other founder, said that Maloy "', '" ([KSL, June 11, 2026', "- **State laws aren't the only thing it looks at.** Its other test is the control of AI chips.", '- **We know one film against Evans.** Google shows one. TV and mail were not seen.', '- **Super PACs make their ads on their own.** Nothing here says that a candidate asked for one or knew of it.', '## The tables and the sources', '- **The tables:** [the votes', ', [the House by party', ', [the money', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '## How to check it', 'python3 -m pip install -r build/requirements.txt', 'python3 -IB build/count.py --check', 'It draws the card again and compares every pixel, and holds the page against its tables. The last line is `count: PASS`. With copies of the sources in a folder, `python3 -IB build/count.py --papers FOLDER` looks up every quotation and makes the tables again with [this program', '. The passages on the card are saved copies of the pages, set in a plain font, and the picture of the ad is one frame of the film.']
LIMITS=['# What this page does not show', "- **Whose money paid for the ads.** Whose money Public First Action passed on is on no public page. Nothing here says that it was Anthropic's.", '- **That Maloy or Hern wanted the ban.** They voted for a bill that had it.', '- **Why the group backed the two.** Its release gives no reason for either one. For Maloy a newspaper names the stance on state laws, for Hern we found no reason.', "- **Why the group attacked Evans.** The ad gives Medicaid, premiums and tax breaks. The release names the AI law of Evans's opponent.", '- **That a candidate asked for an ad or knew of one.** We found nothing that says so.', '- **That the ads decided an election.** We only say who won.', '- **What Hern says about state AI laws.** We found nothing.', "- **Every ad.** An ad that we haven't seen may speak of the ban.", '- **That a rule was broken.** Nothing here says so.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S2', 'House of Representatives', '-', '7fdf034456af'), ('S12', 'Anthropic', '-', 'a6dfc3e63a01'), ('S7', 'Senate', '-', '8bd8ff5ef080'), ('S13', 'Public First Action', '-', 'ab66fc0def88'), ('S13', 'Public First Action', '-', '3debace11b45'), ('S14', 'Politico', '-', '39441373bcbf'), ('S14', 'Brad Carson', '-', '174906d5e8fa'), ('S15', 'Public First Action', '-', 'c1729bd22c07'), ('S15', 'Public First Action', '-', 'abd514ceb445'), ('S15', 'Public First Action', '-', 'fce56b3a0d66'), ('S15', 'Public First Action', '-', '192cd1d5266d'), ('S10', 'Jobs and Democracy PAC', '-', '5bfb3a4e418a'), ('S16', 'Dario Amodei', '-', 'adf646329607'), ('S17', 'Celeste Maloy', '-', 'c49bbf0a8181'), ('S18', 'Deseret News', '-', '2860c02175d8'), ('S19', 'Deseret News', '-', 'b96a2b0ef4ac')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_house_by_party.tsv': [('Republicans', '215', '2', '1', '2'), ('Democrats', '0', '212', '0', '0')], 'the_money.tsv': [('Celeste Maloy', 'Defending Our Values PAC', 'for', '$998,739', 'May 28, 2026', 'June 16, 2026', 'won'), ('Kevin Hern', 'Defending Our Values PAC', 'for', '$808,341', 'May 12, 2026', 'May 12, 2026', 'won'), ('Gabe Evans', 'Jobs and Democracy PAC', 'against', '$599,445', 'October 21, 2026', 'October 21, 2026', 'lost')], 'the_votes.tsv': [('Celeste Maloy', 'Utah', 'House, roll call 145', 'May 22, 2025', 'H.R. 1 with the ten-year ban, on passage', 'Yea', '215 to 214'), ('Kevin Hern', 'Oklahoma', 'House, roll call 145', 'May 22, 2025', 'H.R. 1 with the ten-year ban, on passage', 'Yea', '215 to 214'), ('Gabe Evans', 'Colorado', 'House, roll call 145', 'May 22, 2025', 'H.R. 1 with the ten-year ban, on passage', 'Yea', '215 to 214'), ('Gabe Evans', 'Colorado', 'Energy and Commerce Committee, vote 14', 'May 13, 2025', 'an amendment to strike the ban', 'Nay', '24 to 29')]}
SHOWN={'the_house_by_party.tsv': ['party', 'yes', 'no', 'present', 'not_voting'], 'the_money.tsv': ['member', 'super_pac', 'for_or_against', 'dollars', 'first_report', 'last_report', 'in_november'], 'the_votes.tsv': ['member', 'state', 'where', 'day', 'on', 'vote', 'result']}
# files with their hashes
DATA={'data/count_ban.py': 'b95317d9a5f37e4d1ef7027851fec6314dffb6688255e7487c08307de3b53b83'}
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
    # ---- the numbers of the page and of the card, worked out again
    ok=lambda x,w: None if x else bad(w); sys.path.insert(0,str(O/'build')); sys.path.insert(0,str(O/'data')); import draw_card,csv,count_ban as c
    AL=(O/'ALT.txt').read_text(encoding='utf-8').strip(); FT=draw_card.FOOT.translate(fix)
    ok(T.split('\n')[0]=='# '+'$1.8 million for two Republicans who voted to ban state AI laws.' and T.split('\n')[2]=='!['+AL+'](CARD.png)' and AL.startswith('A card with a picture out of an ad and four photographed passages, under the title: '+'$1.8 million for two Republicans who voted to ban state AI laws.'+' Below the title: '+draw_card.SUB+' ') and ' '.join(draw_card.HEAD)=='$1.8 million for two Republicans who voted to ban state AI laws.','the title, the picture line or the words under the picture')
    ok(AL.endswith('At the foot: '+FT),'the foot of the card stands in other words under the picture')
    for n,x in {'CARD.png': 'bf48791c003ac8cacf242e54cbd884ff32e03f6d642be1d8493ee4c2b6d57b49', 'build/crops/bill.png': '4c67efc6d4cc1a8b17d119510a495ef061004ff8f38013f21422c7c036029131', 'build/crops/issues.png': 'bba28415b4fdc616c4a8dcaf09e80d79406f7aa0121fb91f4cf88e228635c4ea', 'build/crops/markey.png': '18c2caef8cafd8126dba417cf2144de3469b4174fdb8c0d3e657f376a234c37e', 'build/crops/winners.png': 'c0bd034d3d0c6095f8522ddccf4f01035feebf40f602d3cd3a106eb2fd3606a8', 'build/stills/evans_deciding.jpg': '84d236b4853f334cc8fbcbde1c0f135ade423de5d684a78c6c1d40e09858959b', 'sources.tsv': 'e3f63fdf7bad5ab5b19f4adc70367cbbb5ff8f4c9cb41ff6db4007e157b22e1c', 'ALT.txt': '3c43d4e543e934482d2028c51bc141a8e8c3c8e4ee4a4ece3c4ce85903a6a2bb', 'build/draw_card.py': 'f783b9d4980aa734094c8e6a3ec44c97357c0061bbaf6d59b82a645e46706a82', 'build/requirements.txt': 'daa2f5551b1576335b6af9b067b957bbcc40c53e08c01447b4ebc19a0141db37'}.items(): ok(hashlib.sha256((O/n).read_bytes()).hexdigest()==x,'changed: '+n)
    VO,HO,MO=(rows('tables/'+n+'.tsv') for n in ('the_votes','the_house_by_party','the_money')); m=draw_card.numbers(); v=lambda s:int(s.strip('$').replace(',',''))
    ok([(r['member'],r['vote'],r['result'],r['day']) for r in VO]==[('Celeste Maloy','Yea','215 to 214','May 22, 2025'),('Kevin Hern','Yea','215 to 214','May 22, 2025'),('Gabe Evans','Yea','215 to 214','May 22, 2025'),('Gabe Evans','Nay','24 to 29','May 13, 2025')],'the votes')
    ok([tuple(r.values()) for r in HO]==[('Republicans','215','2','1','2'),('Democrats','0','212','0','0')] and '215 of 220' in T and '215 to 214' in T,'the House')
    ok([(r['member'],r['super_pac'],r['for_or_against'],r['dollars'],r['in_november']) for r in MO]==[('Celeste Maloy','Defending Our Values PAC','for','$998,739','won'),('Kevin Hern','Defending Our Values PAC','for','$808,341','won'),('Gabe Evans','Jobs and Democracy PAC','against','$599,445','lost')] and round((v(MO[0]['dollars'])+v(MO[1]['dollars']))/1e5)==18,'the money')
    for n,(w,d) in m.items(): ok(n in AL and d in AL and d in T,'not under the picture or not on the page: '+n)
    # ---- the sentences of fairness
    for x in ('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its money can\'t be used to influence elections','No filing says whose money paid for the ads.','**It was one section of a very long bill.** Whoever voted yes voted for the whole bill.','**Almost every Republican voted yes,**','**Maloy spoke up for the states later.**','**The group asks before it helps.**','**State laws aren\'t the only thing it looks at.**','**We know one film against Evans.**','**Super PACs make their ads on their own.** Nothing here says that a candidate asked for one or knew of it.','has no ban','By then the Senate\'s own version tied the pause to federal money for broadband.','with exceptions','Maloy and Hern don\'t sit on that committee.'): ok(x in T,'a sentence of fairness: '+x[:60])
    for x in ('Whose money paid for the ads.','That Maloy or Hern wanted the ban.','Why the group backed the two.','Why the group attacked Evans.','That a candidate asked for an ad or knew of one.','That the ads decided an election.','What Hern says about state AI laws.','Every ad.','That a rule was broken.'): ok('**'+x+'**' in LI,'a limit: '+x)
    for x in ('Almost every Republican in the House voted yes on that bill. The Senate then took the ban out, 99 to 1.','In June 2026 Maloy said: "I\'ve worked to make sure that the states can keep regulating".','Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its money can\'t be used to influence elections. No filing says whose money paid for the ads.'): ok(x in FT,'the foot of the card: '+x[:60])
    for z,n in zip(Q,[1, 1, 1, 3, 1, 1, 3, 3, 1, 1, 1, 3, 1, 1, 1, 1],strict=True): ok((Y+AL).count(z['words'])==n,'a quotation stands on the page less or more often than it was set: '+z['id'])
    # ---- words that must not stand
    ow=re.sub(r'\]\(http[^)]*\)',']',Y+AL)
    for z in sorted(Q,key=lambda z:-len(z['words'])): ow=ow.replace(z['words'],' ')
    w=re.search(r'\bbought\b|\bcoordinat|\bhypocri|\bsecret|\billegal|\blied?\b|\bAnthropic\'s ads?\b|\b(he|him|his|she|her|hers)\b',ow,re.I)
    if w: bad('a word that must not stand: '+w[0])
    n=draw_card.difference(draw_card.draw()); ok(n==0,f'the card: {n} pixels differ'); print(n,'pixels of the card differ')
    if '--papers' in sys.argv:
        PP=Path(sys.argv[sys.argv.index('--papers')+1]); have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in PP.rglob('*') if p.is_file()}; X=have[next(z['sha256_of_the_saved_file'] for z in S if z['file']=='our_films.tsv')].parent
        for n,(hd,L) in c.tables(X).items(): ok([tuple(map(str,r)) for r in L]==[tuple(r.values()) for r in rows('tables/'+n)] and list(rows('tables/'+n)[0])==hd,'made again: '+n)
        lay=lambda f:re.sub(r'\s+',' ',subprocess.run(['pdftotext','-layout',str(X/f),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace')); tr=re.sub(r' \d{4,5} ',' ',lay('ec_transcript_20250513.pdf'))
        ok('Page 6, strike line 4 and all that follows through line 4 on page 8.' in lay('ec_amendment_098.pdf') and "Pallone's amendment to strike the moratorium on artificial" in tr.translate(fix) and 'COMM19, offered by Rep. Pallone' in lay('ec_vote_14.pdf') and 'M ORATORIUM' in lay('ec_print_subtitle_c.pdf').replace('MORATORIUM','M ORATORIUM'),'the committee')
        ev=[r for r in csv.DictReader(open(X/'our_films.tsv',encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE) if r['candidate']=='Gabe Evans']; ok(len(ev)==1 and ev[0]['says_ai']=='no' and not re.search(r'\bAI\b|artificial|state laws?\b',ev[0]['words_spoken']+ev[0]['words_on_screen']),'the ad')
        ww=list(csv.DictReader(open(X/'our_who_funds.tsv',encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE)); pc=lambda p:round(100*sum(float(r['dollars']) for r in ww if r['pac']==p and r['counted_as_given']=='yes' and r['from'].startswith('Public First Action'))/sum(float(r['dollars']) for r in ww if r['pac']==p and r['counted_as_given']=='yes'),1); ok((pc('Jobs and Democracy PAC'),pc('Defending Our Values PAC'))==(77.0,93.7),'the two shares')
        rl=re.sub(r'<[^>]+>',' ',(X/'pfa_after_election.html').read_text(encoding='utf-8')); rl=rl[rl.find('Written by'):rl.find('For more information, please contact')]; ok(len(re.findall('moratorium',rl))==1 and not re.search(r'H\.R\. ?1|preempt',rl),'the release and the votes')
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
