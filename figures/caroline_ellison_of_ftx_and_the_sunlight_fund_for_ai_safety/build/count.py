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
README=["# Caroline Ellison went to prison for her part in the FTX fraud. Now she's one of two people who run a fund for AI safety grants, and 8 of its first 16 grants are on her word", '| Day | What | In the words of the paper |', '| February 28, 2022 | FTX\'s own fund starts, with safe AI on its list | ["major contributions from Caroline Ellison, Gary Wang, and Nishad Singh"', '| September 24, 2024 | She is sentenced to two years in prison | ["a fraud that stole billions of dollars from investors and customers"', '| September 11, 2026 | Manifund tells who "Carol" is | ["I apologize for our minor deception, in using a pseudonym over the last couple months."', '| November 2026 | The Sunlight Fund, run by Austin Chen and Caroline Ellison | ["to see what we\'re doing rather than needing to blindly trust us"', '| December 16, 2026 | The fund after four weeks | ["we\'ve given out $122k across 13 grants"', '## FTX and its fund for AI safety', "FTX was Sam Bankman-Fried's crypto exchange, and Caroline Ellison ran his trading firm, Alameda Research. On February 28, 2022 FTX's foundation [started a fund of its own", ', the Future Fund. It planned to give away "at least $100M this year". What it wanted to pay for:', "Safe AI stands first in that list. The fund wrote in the comments that the list isn't in order of priority. Under the question where the money comes from:", 'FTX collapsed in November 2022. Ellison pleaded guilty and testified against Bankman-Fried. On [September 24, 2024', 'she was sentenced to two years in prison for her part in', 'She came out in [January 2026', '## Manifund and "Carol"', 'Manifund is a nonprofit that hands out grants. On September 11, 2026 its head, Austin Chen, [wrote that Ellison works there', "On his own tie to FTX's fund:", 'Ellison in the same post:', '## The Sunlight Fund', 'In November 2026 the two started [a fund', '. By its page it\'s "Run by" Austin Chen and Caroline Ellison. [The announcement', "of November 30 has both names on it. From the fund's page:", 'Under "I\'m excited about grants funding:" Ellison has a list. These are two of its points:', '[After four weeks', 'they wrote:', 'And Chen on where the two of them differ:', "**The grants on the fund's page on December 25, 2026.** The page prints a name with each one, the name of the one who recommended it and the reasons. We leave out the people who got the money:", '| For what, as the page prints it | Recommended by | Dollars |', '| Digital Minds Introductory Course by Koalia | Austin Chen | $2,000 |', '| Analyzing paths to state action reducing risks from frontier AI acceleration | Caroline Ellison | $10,000 |', '| Long-form AI safety videos for Germany: hire an editor for 4 YouTube explainers | Caroline Ellison | $1,960 |', '| Temptandum Est | Caroline Ellison | $10,000 |', '| Transitioning back into AI safety after AIS startups: writing and RSI policy | Caroline Ellison | $10,000 |', '| Immanentize the eS-Corporaton | Austin Chen | $1,500 |', '| AI Safety Career Fair & Founder Summit | Austin Chen | $10,000 |', '| The AI Girls Club: Bringing AI risk to women outside tech | Austin Chen | $10,000 |', '| Model genealogy hackathon | Austin Chen | $10,000 |', '| Robustifying Alignment Techniques to Survive RLVR and Continual Learning | Caroline Ellison | $10,000 |', '| Forward Pass Institute - start-up costs | Austin Chen | $10,000 |', '| How Far Do Instilled Values Generalise? Scaling Laws for SDF | Caroline Ellison | $10,000 |', '| PauseAI Canada: national expansion & core operations | Caroline Ellison | $10,000 |', '| Mindscapes: World Building for AI Safety | Austin Chen | $10,000 |', '| Many Members, One Body | Austin Chen | $10,000 |', '| Principled Agents | Caroline Ellison | $10,000 |', "$71,960 of $135,460 went out on Ellison's word, 8 grants, and $63,500 on Chen's.", '**Pausing AI.** $10,000 went to PauseAI Canada. [The group', 'on itself:', "**State laws.** $10,000 went to somebody who works on state AI laws. From Ellison's reasons:", '## The lawsuit', 'This part is from a news site, [Protos', ", September 15, 2026. We don't have the court papers. FTX's fund had put money into Chen's company Manifold Markets, and the people who clean up after FTX want it back:", "What happened after that we don't know.", '## Who turned away', 'The head of the Centre for Effective Altruism wrote in September that Ellison "hasn\'t done the work" to earn back the trust, by [Protos', '. And on Manifund:', 'In December the fund wanted to give $20,000 to PauseAI UK. Ellison [on the page of that group', 'No reason stands there.', '## What speaks for her and for the fund', '- **She pleaded guilty, testified and served her time.** The judge called her cooperation "very, very substantial", and he said:', '- **She\'s sorry.** At the sentence she said "I\'m deeply ashamed with what I\'ve done".', '- **Everything about the grants is public,** the money, the names and the reasons.', '- **$10,000 in the fund is her own,** by the list of donations on its page.', '- **The two decide together.** Chen writes that they usually talk about each grant.', '- **The grants are small, and most of them are for research and events.**', '- **Her boss had a reason for the hire.** "I believe in redemption", he wrote, and that she had already found mistakes in the books.', "- **It wasn't kept secret for long.** After two months they told it themselves.", '- **In August 2026 she got a five-year trading ban,** and with it [the case of the trading regulator was closed', '## What is in this folder', '- **The tables:** [the days', ', [the grants', ', [the grants by who recommended them', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read these papers and wrote this. Some of the grants are for groups that want to slow Anthropic down, too. Please read them yourself.', '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', "The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder, reads the grants off the fund's page again and adds them up. Its last line is `recount: PASS`."]
LIMITS=['# What this page does not show', "- **That there's money of FTX or of its customers in this fund.** The fund has a public list of its donors.", '- **That Ellison takes anything for herself,** or that she did anything wrong in this job.', "- **Where her own $10,000 comes from.** The page doesn't say it, and neither do we.", '- **That she decides alone.** "On her word" means that her name stands above the reasons for the grant.', '- **That the fund is big.** It had raised about $166,000 by December 25, 2026.', '- **That it was secret after September 11, 2026.** They told it themselves.', '- **That the AI safety world took her back.** One of its big groups turned away from Manifund because of her.', '- **That the march in London has money from her.** The group said no.', '- **How the lawsuit stands today.** We only have a news report of September 2026.', '- **What the list of 2022 was worth.** "Major contributions" is what the fund wrote. It names no sum for her.', "- **Anything about her private life.** That doesn't belong here."]
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'FTX Foundation', '-', '8bc664a67097'), ('S1', 'FTX Foundation', '-', '92c1273d95d6'), ('S2', 'Scripps News', '-', '3f455d0f2a17'), ('S3', 'Austin Chen', '-', '9e19a09c03e8'), ('S3', 'Austin Chen', '-', '22bca190aa1f'), ('S3', 'Austin Chen', '-', '239faa3b634a'), ('S3', 'Austin Chen', '-', 'fbf8f52efffb'), ('S3', 'Caroline Ellison', '-', 'b68c4303eb3c'), ('S4', 'The Sunlight Fund', '-', '99f770cce1a1'), ('S4', 'The Sunlight Fund', '-', '465b998b3cc0'), ('S4', 'Caroline Ellison', '-', '0a3f67ddbb9c'), ('S4', 'Caroline Ellison', '-', '5aaaa3346a9f'), ('S6', 'Austin Chen and Caroline Ellison', '-', '192b8ea5a1a4'), ('S6', 'Austin Chen', '-', 'a00557b962ef'), ('S7', 'PauseAI Canada', '-', '7683f6b4f6af'), ('S4', 'Caroline Ellison', '-', '1c75454236f6'), ('S9', 'Protos', '-', 'e3053cf22a80'), ('S9', 'Protos', '-', '905a5af98f8c'), ('S10', 'Zachary Robinson of the Centre for Effective Altruism', '-', '667916df7258'), ('S8', 'Caroline Ellison', '-', '0f5f0129417e'), ('S2', 'Judge Lewis A. Kaplan', '-', '38709c58b5cd')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'grants.tsv': [('Digital Minds Introductory Course by Koalia', 'Austin Chen', '$2,000'), ('Analyzing paths to state action reducing risks from frontier AI acceleration', 'Caroline Ellison', '$10,000'), ('Long-form AI safety videos for Germany: hire an editor for 4 YouTube explainers', 'Caroline Ellison', '$1,960'), ('Temptandum Est', 'Caroline Ellison', '$10,000'), ('Transitioning back into AI safety after AIS startups: writing and RSI policy', 'Caroline Ellison', '$10,000'), ('Immanentize the eS-Corporaton', 'Austin Chen', '$1,500'), ('AI Safety Career Fair & Founder Summit', 'Austin Chen', '$10,000'), ('The AI Girls Club: Bringing AI risk to women outside tech', 'Austin Chen', '$10,000'), ('Model genealogy hackathon', 'Austin Chen', '$10,000'), ('Robustifying Alignment Techniques to Survive RLVR and Continual Learning', 'Caroline Ellison', '$10,000'), ('Forward Pass Institute - start-up costs', 'Austin Chen', '$10,000'), ('How Far Do Instilled Values Generalise? Scaling Laws for SDF', 'Caroline Ellison', '$10,000'), ('PauseAI Canada: national expansion & core operations', 'Caroline Ellison', '$10,000'), ('Mindscapes: World Building for AI Safety', 'Austin Chen', '$10,000'), ('Many Members, One Body', 'Austin Chen', '$10,000'), ('Principled Agents', 'Caroline Ellison', '$10,000')], 'on_whose_word.tsv': [('Caroline Ellison', '8', '$71,960'), ('Austin Chen', '8', '$63,500'), ('together', '16', '$135,460')], 'the_days.tsv': [('February 28, 2022', "FTX's own fund starts, with safe AI on its list", 'major contributions from Caroline Ellison, Gary Wang, and Nishad Singh', 'S1'), ('September 24, 2024', 'She is sentenced to two years in prison', 'a fraud that stole billions of dollars from investors and customers', 'S2'), ('September 11, 2026', 'Manifund tells who "Carol" is', 'I apologize for our minor deception, in using a pseudonym over the last couple months.', 'S3'), ('November 2026', 'The Sunlight Fund, run by Austin Chen and Caroline Ellison', "to see what we're doing rather than needing to blindly trust us", 'S4'), ('December 16, 2026', 'The fund after four weeks', "we've given out $122k across 13 grants", 'S6')]}
SHOWN={'grants.tsv': ['for_what', 'recommended_by', 'dollars'], 'on_whose_word.tsv': ['recommended_by', 'grants', 'dollars'], 'the_days.tsv': ['day', 'what', 'words']}
# files with their hashes
DATA={'data/recount.py': '22b25b46ca7172a34d6536e40faec7326834f3956360a7a64f321b4426ae960b'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(11)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(21)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
