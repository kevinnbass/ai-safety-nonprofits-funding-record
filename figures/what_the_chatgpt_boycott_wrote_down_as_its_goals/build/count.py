"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder (needs pdftotext): python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
WO,JO,Q=(rows('tables/'+n+'.tsv') for n in('the_words','the_jobs','quotations')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
def need(w,t=T,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"','\u2013':'-','\u2014':'-','\ufb01':'fi','\ufb02':'fl','\ufb00':'ff','\u200b':''}); norm=lambda t:re.sub(r'[\s-]+','',t.translate(fix)).lower()
JOBS=['Chief Operating Officer','Writer','Organizing Director','Political Director','Press Secretary','Regional Organizing Lead','Strategic Generalist','Videographer / Editor']; C=('GOP','Republican','imagination','slow','tether')
TEN=['Guardrails Action','Indivisible','American Federation of Teachers','Demand Progress Action','Irreplaceable','Who Decides','QuitGPT','Revolving Door Project','Citizens for Safe AI','Workstream Nonprofit']
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(13)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(20)] or any(z['source_id'] not in AD for z in Q): bad('ids of the sources or quotations')
    if [tuple(r[c] for c in('source_id','page')+C) for r in WO]!=[('S2','front page','0','0','0','0','0'),('S1','page with the goals','1','0','1','1','1')]: bad('the words')
    if [(r['source_id'],r['job']) for r in JO]!=[('S9',x) for x in JOBS]: bad('the jobs')
    if any(z['saved'] not in('2026-11-24','2026-11-25','2026-12-24','2026-12-03','2026-12-18') for z in S) or [z['saved'] for z in S[:3]]!=['2026-11-24','2026-11-25','2026-11-24']: bad('a day in the sources')
except (KeyError,ValueError,IndexError,TypeError) as x: bad('a cell: '+repr(x)[:90])
for z in Q:
    if T.count(z['words'])!=1: bad(f"{z['id']} stands {T.count(z['words'])} times on the page")
for w in ('# The group behind the ChatGPT boycott wrote down its goals. One of them is "tethering GOP authoritarians to AI scammers in the public imagination"\n','QuitGPT started a boycott of ChatGPT in early 2026. It says:','([front page](https://quitgpt.org/), as of November 25, 2026)','They stand on [the page for groups that want to join](','This is the whole paragraph, as of November 24, 2026:',"- **It's a secondary goal,** one of three. The main one is about OpenAI and President Trump.","- **The front page doesn't have it.** The words \"GOP\", \"Republican\", \"imagination\", \"slow\" and \"tether\" stand there 0 times. It gives the reason that set it off:",'- **Who runs it:**','At the bottom of the same page it says:','In April 2026 the organizers told [an interviewer](','And on what makes people act:','On November 13, 2026, ten days after the election, ten groups wrote to the Democratic leaders Chuck Schumer and Hakeem Jeffries ([the letter](','the day from [Common Dreams](','The second of its three demands:','- **The ten:** '+', '.join(TEN)+'.',"- **The letter doesn't speak of the goal,** and nothing shows that the other nine share it or knew it.",'- **Both men have testified since:** [Huang on December 3](','and [Lutnick on December 17](','before the Senate Banking Committee. The letter is about the new Congress, which begins on January 3, 2027.',"The group's page for [jobs](",', as of December 24, 2026:','It had eight open jobs that day: '+', '.join(JOBS[:-1])+' and '+JOBS[-1]+'.','**These are two bodies.**',"The first one is Firewall Action. It has QuitGPT's website, with the goals on it, and the jobs. The second one is Firewall Commons.",'**Firewall Commons** stands on [a list for donors](',') of December 24, 2026, by Eric Neyman, who advises donors. The list is called "Non-political AI safety donation recommendations".',"Among the groups of this kind it's the second of four, between the Shared Horizons fund and METR:",'- **"Non-political" is meant like this:** the money doesn\'t go to a candidate. The list is for people who don\'t want to make political donations.',"- **He doesn't write about the goals of QuitGPT.**",'We found nobody. We looked at these places on December 24, 2026:',"- the group's own pages: the page with the goals, the front page, about, jobs. No giver is named.","- the IRS's list of tax-exempt organizations of December 7, 2026, all 1,990,063 lines: neither Firewall Action nor Firewall Commons is on it. Both are young.","- the FEC's files of committees and of single gifts for 2025 and 2026: neither name.",'- the grants of the Survival and Flourishing Fund for 2025, and our own collection of grants to AI groups: neither name, nor QuitGPT.',"A group like this mostly doesn't have to name its givers. The list for donors says:",'on the website, March 2, 2026:','The website also spoke of Anthropic by name:','At a party of its chapter in Berkeley a student wore this sticker:',', June 15, 2026)','- **The donation is real.**',', February 10, 2026) That\'s the $25 million. Anybody may stop using a product because of it.',"- **It's older than Anthropic's fight with the Pentagon in public.** That article is of February 10. Anthropic refused the Pentagon on February 27, by the website's own words above.",'- **We found no paper that says that Anthropic had anything to do with it.** And Firewall says:','- **They wrote their goals on a public page** and say themselves that a small team runs it.','Claude, which is made by Anthropic, read the papers and wrote this page. Claude is one of the chatbots that the boycott recommended.'): need(w)
for w in ('**That the letter was written for this goal.** Ten groups signed it, and it gives other reasons.','**That the other nine groups share the goal** or knew of it.',"**What the page says today.** We have it as of November 24, 2026. The site doesn't want to be read by Claude's programs, so we haven't read it again. On December 24, 2026, a link check of ours asked for two of its pages once, by mistake. Both answered, and the check kept only that.",'**What people had in mind who canceled ChatGPT.**',"**How many people joined.** The 4 million are the group's own number.",'**Who pays for it,** or that somebody hides it.','**That Anthropic asked for the boycott, paid for it or knew of it.**','**That a charity has this goal.** The goals stand on a website of Firewall Action. Firewall Commons is the affiliated charity.','**That a rule was broken.** We know of none.'): need(w,LI)
bare=re.sub(r'\]\([^)]*\)',']',Y); D='(?:January|February|March|April|May|June|July|August|September|October|November|December)'
if set(re.findall(D+r' \d\d?(?:, 20\d\d)?\b',bare))!={'November 25, 2026','November 24, 2026','November 13, 2026','December 3','December 17','January 3, 2027','December 24, 2026','December 7, 2026','March 2, 2026','February 27','February 10, 2026','February 10','June 15, 2026'} or set(re.findall(D+r' 20\d\d\b',bare))!={'April 2026'}: bad('a day on the page')
if set(re.findall(r'\$[\d,.]*\d(?: million)?',bare))!={'$25 million','$12.5 million'}: bad('a sum on the page')
for z in S:
    if '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values(): bad('address '+a)
    elif a!='CARD.png' and not (O/a).exists(): bad('no file '+a)
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
     try:
        X={}; m=0; raw=lambda i:G[i].read_text(encoding='utf-8',errors='replace')
        def text(i,s=' '):
            if (i,s) not in X: X[i,s]=re.sub(r'\s+',' ',subprocess.run(['pdftotext','-layout',str(G[i]),'-'],capture_output=True,text=True).stdout.replace('\u200b','') if G[i].suffix=='.pdf' else html.unescape(re.sub(r'<[^>]+>',s,re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',raw(i)))))
            return X[i,s]
        def eq(what,x,y):
            global m
            m+=1
            if x!=y: bad(f'{what}: {str(x)[:90]} on the page, {str(y)[:90]} in the paper')
        k=0
        for z in Q:
            if norm(z['words']) in norm(text(z['source_id'],'')): k+=1
            else: bad(z['id']+' is not in the copy of '+z['source_id'])
        print(k,'of',len(Q),'quotations found in the papers')
        for r in WO: eq('the words on '+r['page'],tuple(r[c] for c in C),tuple(str(len(re.findall(c,raw(r['source_id']),re.I))) for c in C))
        t=text('S9'); i=t.index('some open to remote candidates).'); eq('the jobs',[r['job'] for r in JO],[x.strip() for x in t[i+32:t.index('If you don’t fit',i)].split('Apply →') if x.strip()])
        t=text('S3'); eq('the ten under the letter',' '.join(TEN),t[t.index('Respectfully,')+13:].strip()); eq('whom it was written to',True,'Dear Leaders Schumer and Jeffries' in t and 'the Megaspeed' in t); eq('the second of three demands',True,t.index('1) ')<t.index('2) Hold public hearings')<t.index('3) Issue subpoenas'))
        eq('the day of the letter',True,'Jake Johnson Nov 13, 2026' in text('S4') and 'on Friday urged Democratic lawmakers' in text('S4')); eq('the goals',True,"Let's smash" in text('S1') and text('S1').index('Mission and Values')<text('S1').index('Our secondary goals')); eq('whose website',True,all('Project of Firewall Action' in text(i) for i in('S1','S2')))
        t=text('S11'); i=t.index('My 501(c)(3) donation recommendations'); j=[t.index(w,i) for w in('Shared Horizons fund (for donors','Firewall Commons Firewall','METR METR','Nightingale Research')]; eq('the order on the list',j,sorted(j)); eq('the title and the day',True,'Non-political AI safety donation recommendations by Eric Neyman 24th Dec 2026' in t and 'I advise donors on political and 501(c)(4) giving' in t)
        eq('the two hearings',True,'Date: Thursday, December 3, 2026' in text('S12') and 'Huang' in text('S12') and 'December 17, 2026 Warren Opening Statement at Hearing with Commerce Secretary Howard Lutnick' in text('S13')); eq('the days of the articles',True,'"2026-03-02T' in raw('S6') and '"2026-02-10T' in raw('S7') and 'June 15, 2026' in text('S8') and 'Apr 27, 2026' in text('S5')); eq('the affiliated body',True,'affiliated 501(c)(3), Firewall Commons' in text('S10'))
        print(m,'entries read again in the papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,StopIteration) as x: bad('a paper: '+repr(x)[:120])
print(len(Q),'quotations,',len(S),'sources,',len(JO),'jobs')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
