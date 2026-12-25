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
README=['# The man who runs LessWrong, the forum of the AI safety world, wrote that "the world would be better off if the U.S. was behind in the global race"', '| Day | Who | Where | Words |', '| November 3, 2026 | Oliver Habryka | [LessWrong, on America in the AI race', '| November 3, 2026 | Oliver Habryka | [the same comment, on what America should do first', '| November 3, 2026 | Oliver Habryka | [the same comment, footnote, on other countries', '| November 2, 2026 | Oliver Habryka | [LessWrong, on nuclear war', '## Who he is', 'Oliver Habryka writes on LessWrong as "habryka". On [his profile', 'stands:', '## The debate', 'On October 31, 2026 the writer Scott Alexander put a post on LessWrong, "Against SURA". On November 3 Geoffrey Irving put up "Against strawmanning unilateral pauses". Both are about whether an AI company, or America, should stop building stronger AI alone. Habryka wrote under both. His long comment of November 3 he [put under the other post, too', 'Scott Alexander had [asked him', 'if he thinks that a company that wants to do the right thing should leave the race for good.', '## The long comment', '[On November 3, 2026, 08:00 UTC', 'he answered. It begins:', 'On America:', 'A footnote hangs on that sentence. This is all of it:', 'If it fails:', 'How America should stop:', "Why it wouldn't be bad to be behind:", 'And then the sentence in the title, whole:', 'In the first line of it "better" stands in italics.', '## Nuclear war', "On November 2, 2026 Josh Snider [wrote under Scott Alexander's post", 'By "shoggoths" he means AI. Thirteen minutes later [Habryka answered', '. This is his whole comment:', 'He gives no source for the number. In people: by [the United Nations', '". 20 percent of that is 1.6 billion.', 'The day before [he had written', '"ASI" is an AI that\'s better than people at everything.', '## He and Scott Alexander', 'On November 2, 2026 Habryka [copied an exchange between the two', 'onto the forum. In it he writes:', 'Scott Alexander answered him:', 'And later:', '"Plan C+" is a plan of Alexander\'s. "p(doom)" is how likely somebody thinks a catastrophe is.', 'So not everybody in that world agrees with him, and the man who disagrees here is afraid of AI, too.', '## Who gives for his organization', 'The Survival and Flourishing Fund prints [what it recommends for 2026', ', with the givers:', '| Giver | Dollars | To |', '| Dustin Moskovitz | $3,011,000 | Lightcone Infrastructure, which runs LessWrong |', '| Jaan Tallinn | $671,000 | Lightcone Infrastructure, which runs LessWrong |', '| Together | $3,682,000 | Lightcone Infrastructure, which runs LessWrong |', 'The line itself:', "The first number is the sum. $493,000 of Tallinn's part is a promise that only counts if others give, too:", 'And about the whole list the fund writes:', "The page doesn't say on which day it was made.", 'Both men put money into Anthropic in [its first big round', ', in May 2021:', "The givers have both started a well-known company. Tallinn is a co-founder of Skype, as it says there, and on Dustin Moskovitz stands on [his foundation's page", '## What speaks for him', "- **He gives his reason.** An America that's behind would slow everybody down, and it could do that better than any other country.", "- **He doesn't want America to lose.** If the plan fails, it should start again and try to get ahead.", '- **He doesn\'t want a nuclear war.** He writes about a threat, as the last thing left, and "god forbid". A war "of course would be a really big fucking deal".', '- **He thinks that AI could kill everybody.** Next to that he weighs all the rest.', '- **He writes for himself,** under his own name, where everybody can read it.', "- **The givers didn't write any of it.** Nothing here shows that they agree, or that the money has to do with these sentences.", '## What is in this folder', '- **The tables:** [the four passages', ', [the money of 2026', 'and [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read these papers and wrote this. The two givers named here put money into the company that made it. Please read the papers yourself.', '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', "The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder. It holds the writer and the minute of each comment against sources.tsv, looks up the four passages with the words right before and behind them, and adds up the two givers out of the fund's own page. Its last line is `recount: PASS`."]
LIMITS=['# What this page does not show', '- **That Oliver Habryka wants a nuclear war,** or that anybody should use nuclear weapons. He writes of a threat, when nothing else is left.', "- **That he's against America.** He writes that America should stop AI and then make the others stop.", '- **That he calls on anybody to do violence.** He writes about what countries should do.', '- **That the AI safety world thinks like him.** Scott Alexander argues against him on the same page.', '- **That Dustin Moskovitz or Jaan Tallinn agree with him,** or that they gave because of these comments.', "- **That all of the $3,682,000 has been paid.** It's what the fund recommends, and $493,000 of it only counts if others give, too.", "- **That Anthropic has a part in it.** The two men were investors in 2021. What they hold today isn't on this page.", '- **That his number on nuclear war is right.** He gives no source for it.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Oliver Habryka', '-', '088ff03a84f5'), ('S1', 'Oliver Habryka', '-', 'da34aff7d090'), ('S1', 'Oliver Habryka', '-', 'ea3178cbd817'), ('S1', 'Oliver Habryka', '-', '0cfc164169dc'), ('S1', 'Oliver Habryka', '-', 'aae13485de35'), ('S1', 'Oliver Habryka', '-', '70854dc6a659'), ('S1', 'Oliver Habryka', '-', '1bb17ac59515'), ('S1', 'Oliver Habryka', '-', 'f4c1ae8e2c21'), ('S6', 'Josh Snider', '-', '40c08f0d0524'), ('S2', 'Oliver Habryka', '-', 'c46be7324be3'), ('S2', 'Oliver Habryka', '-', '32c1c28783e2'), ('S3', 'Oliver Habryka', '-', '5b468c301ac3'), ('S4', 'Oliver Habryka', '-', '8c4885a0780a'), ('S4', 'Scott Alexander', '-', '28db7d49e9d6'), ('S4', 'Scott Alexander', '-', '79effb5024b9'), ('S4', 'Scott Alexander', '-', '31fa3410f372'), ('S12', 'United Nations', '-', '5e12a5d77922'), ('S5', 'Oliver Habryka', '-', 'f92e50f32d17'), ('S8', 'Oliver Habryka', '-', 'c565993bd200'), ('S9', 'Survival and Flourishing Fund', '-', 'afa1bf295320'), ('S9', 'Survival and Flourishing Fund', '-', '4bda2499813f'), ('S9', 'Survival and Flourishing Fund', '-', 'b1b83861c836'), ('S11', 'Coefficient Giving', '-', '44b848c0f0a9'), ('S10', 'Anthropic', '-', '1c0edf1e9505')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_money_of_2026.tsv': [('Dustin Moskovitz', '$3,011,000', 'Lightcone Infrastructure, which runs LessWrong', 'S9'), ('Jaan Tallinn', '$671,000', 'Lightcone Infrastructure, which runs LessWrong', 'S9'), ('Together', '$3,682,000', 'Lightcone Infrastructure, which runs LessWrong', 'S9')], 'what_he_wrote.tsv': [('November 3, 2026', 'Oliver Habryka', 'LessWrong, on America in the AI race', 'My current best guess is that the world would be better off if the U.S. was behind in the global race due to dynamics like this, since it would spur the U.S. to action to drive a global slowdown, for which it is by far the best positioned actor in the world (and it would be very marginally, but almost imperceptibly better if Anthropic was leading in the U.S. over other companies in a way that would make that consideration largely irrelevant for plans here).', 'S1'), ('November 3, 2026', 'Oliver Habryka', 'the same comment, on what America should do first', 'The U.S. should unilaterally stop, then use conventional methods to force other countries to do the same.', 'S1'), ('November 3, 2026', 'Oliver Habryka', 'the same comment, footnote, on other countries', 'Similarly, other countries including middle powers should stop and then threaten escalation using the tools they have to cause things to slow down (e.g. the Netherlands should use their leverage over ASML to slow things down, and the European union should threaten sabotage of foreign datacenters, and god forbid, if there is truly no other choice and all other options have been exhausted, Europe should invoke the threat of nuclear weapons)', 'S1'), ('November 2, 2026', 'Oliver Habryka', 'LessWrong, on nuclear war', 'Nuclear war does not involve "being nuked back to monkeys". In practically all nuclear war scenarios less than 20% of humanity dies. The vast majority of global supply chains would probably continue to exist. It of course would be a really big fucking deal, but the catastrophization of WWIII and nuclear war has been kind of frustrating. Of course there are many things worse than WWIII.', 'S2')]}
SHOWN={'the_money_of_2026.tsv': ['giver', 'dollars', 'to'], 'what_he_wrote.tsv': ['day', 'who', 'where', 'words']}
# files with their hashes
DATA={'data/recount.py': '7843dfc2aca073a5bf997a090b25523a13a13048b2469f8d3168af26c4646d59'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(12)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(24)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
