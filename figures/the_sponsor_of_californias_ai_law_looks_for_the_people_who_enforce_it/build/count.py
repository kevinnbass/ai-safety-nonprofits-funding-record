"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder (needs pdftotext): python3 -IB build/count.py --papers FOLDER"""
import csv,hashlib,html,json,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
JO,LO,Q,ST=(rows('tables/'+n+'.tsv') for n in('jobs','lobbying','quotations','the_four_steps')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
def need(w,t=T,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
norm=lambda t:re.sub(r'[\s\u200b\u2060-]+','',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')).lower()
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(19)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(27)] or any(z['source_id'] not in AD for z in Q+LO): bad('ids of the sources or quotations')
    if [(r['job'],r['office'],r['law'],r['pay'],r['closes']) for r in JO]!=[('technical advisor','Attorney General of California','SB 53','$114-153k','April 7'),('technology attorney','Attorney General of California','SB 53','$144-193k','May 11'),('deputy director','New York Department of Financial Services','RAISE Act','$172,787 - $213,995','April 7')]: bad('the three jobs')
    for r in JO: need(f"| {r['job']} | {r['office']} | {r['pay']} | \"{r['words_of_the_ad']}\" |\n")
    M='January February March April May June July August September October November December'.split(); L=[l.split(' | ') for l in T.split('\n') if re.match(r'\| [A-Z][a-z]+ to [A-Z][a-z]+ 20\d\d \|',l)]
    if len(L)!=len(LO) or len(LO)!=7: bad('the lines of lobbying')
    for r,l in zip(LO,L):
        a=f"[{r['report']}]({AD[r['source_id']]})"+(', by its lobbying firm' if r['who_reported']=='a lobbying firm for the Secure AI Project' else '')
        if l[0]!=f"| {M[int(r['from_day'][5:7])-1]} to {M[int(r['to_day'][5:7])-1]} {r['from_day'][:4]}" or l[1]!=r['state'] or l[2]!=a or l[3].strip('*')!=r['office'] or l[4]!='"'+r['subject']+'" |': bad('lobbying, report '+r['report'])
        if r['who_reported'] not in('Secure AI Project','a lobbying firm for the Secure AI Project') or r['from_day'][8:]!='01' or r['to_day'][5:] not in('12-31','03-31','06-30','09-30') or r['from_day'][:4]!=r['to_day'][:4]: bad('days or names, report '+r['report'])
        if ('Justice' in r['office'])!=('DEPARTMENT OF JUSTICE' in r['subject']) or ('data.ny.gov' in AD[r['source_id']])!=(r['state']=='New York') or r['state']=='New York' and not AD[r['source_id']].endswith('='+r['report']): bad('office or register, report '+r['report'])
    if [(r['step'],r['what'],r['when'],AD[r['source_id']]) for r in ST]!=[('1',"sponsored California's AI law",'2025','https://apcp.assembly.ca.gov/system/files/2025-07/sb-53-wiener-apcp-analysis_0.pdf'),('2','helps to find the people who enforce it','2026-03-27','https://www.lesswrong.com/posts/ysfD3HvxBuib7uudz/sb-53-and-raise-implementation-roles'),('3',"lobbies the office where they'd work",LO[-1]['from_day']+' to '+LO[-1]['to_day'],AD[LO[-1]['source_id']]),('4','sponsors the next bill, with up to ten more such jobs','2026-12-07','https://bauer-kahan.asmdc.org/press-releases/20261207-assemblymember-bauer-kahan-introduces-ab-1-ai-safety-standards-uniform')]: bad('the four steps')
    if [r['report'] for r in LO]!=['3111326','3147750','3181248','809078','813235','813235','3228468']: bad('the numbers of the reports')
except (KeyError,ValueError,IndexError,TypeError) as x: bad('a cell: '+repr(x)[:90])
for z in Q:
    if T.count(z['words'])!=1: bad(f"{z['id']} stands {T.count(z['words'])} times on the page")
for w in ("# A sponsor of California's AI law is helping to find the people who enforce it. It lobbies the offices where they'd work, and it's sponsoring the next bill, with up to ten more of those jobs in it\n","It was one of three sponsors of California's AI law, SB 53:",'([committee of the Assembly, July 2025](','), page 2)','On the safety plans that the big AI companies have to publish now it says itself:','On March 27, 2026 somebody put [three government jobs](',') on LessWrong, a forum for people who worry about AI. The post starts with:','**Why should you apply?**','**And then:**','By now the group has [a job board of its own](','- **Where it looks:**','That council employs the two AI experts in California\'s emergency office ([who they are and who pays](','- **What it offers:**','- **What it asks for:**','- **DIGIT** is New York\'s new Office of Digital Innovation, Governance, Integrity, and Trust. It sits in the Department of Financial Services and carries out New York\'s AI law, the RAISE Act. **Article 44-B** is where that law stands.','- **The Department of Justice** is the Attorney General\'s, who enforces SB 53.','- **In the first three California reports** the Department of Justice isn\'t named with SB 53. In the newest one it is.','- **In that newest report** stands "DRAFT LEGISLATION SPONSORED BY SECURE AI PROJECT: LEGISLATURE, DEPARTMENT OF TECHNOLOGY", too. It doesn\'t say which draft.','On December 7, 2026 AB 1 was introduced, "','It isn\'t a law. It says ([copy of its sponsors](','section 8586.51):','On December 21, 2026 the podcast 80,000 Hours asked why one should hope that the new regulator will have the know-how and','which leaves out filler words like "you know":','He also says how the state hires:','- **By its own words:**','- **$520,000** came by the list of the [Survival and Flourishing Fund](',') for 2025, out of the money of Jaan Tallinn. The list has $383,000 and ($520,000) for it, and only the larger one counts:','- **Tallinn led Anthropic\'s first big funding round.** In May 2021 Anthropic wrote:','- **Nothing here shows money from Anthropic itself,**','- **All of this is public.**','- **It doesn\'t hire anybody.**','- **There\'s a practical reason to write first,**','- **The ad isn\'t signed by the group.** We don\'t know who wrote it. The two postings of California\'s Attorney General ([technologist](','don\'t mention SB 53.','- **New York\'s job went to a lawyer from a software company.** The new deputy director','([Governor, September 21, 2026](','Nothing here ties the new deputy director to the group.','- **Google came first in New York.** In March and April 2026 it reported talks with the same department: "Regulatory discussion with the DFS team regarding draft rules and requirements under the RAISE Act." ([report 799313](','- **Others have done it, too.** New York\'s cannabis office got','as its head ([2021](','On the board of California\'s privacy agency sits the man who','- **Nothing here says that any of this had to be reported,**','**It does not show that anybody got a job through the group.**','Claude, which is made by Anthropic, read the papers and wrote this page.'): need(w)
for w in ('**That anybody got a job through the group.** Nothing here says so.','**That the group wrote the ad.**','**That the group picks the people.**','**That a rule was broken.** Nothing here says so.',"**That it's the only group that does this.**",'**What the group said to the offices.**','**That Anthropic pays the group or asked for any of this.**','**What else the group gets.**','**Every word of the talk.**'): need(w,LI)
bare=re.sub(r'\]\([^)]*\)','',Y)
if set(re.findall(r'(?:January|February|March|April|May|June|July|August|September|October|November|December) \d\d?(?:, 20\d\d)?\b',bare))!={'March 27, 2026','December 7, 2026','December 21, 2026','September 21, 2026'} or set(re.findall(r'\b(?:SB|AB) \d+',bare))!={'SB 53','AB 1'} or not set(re.findall(r'\b20\d\d\b',bare))<={'2021','2025','2026'}: bad('a day, a year or a bill on the page')
for z in S:
    if '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values(): bad('address '+a)
    elif a not in('CARD.png','../who_employs_the_two_ai_experts_in_californias_emergency_office') and not (O/a).exists(): bad('no file '+a)
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
     try:
        C={}; N={}; m=0
        def text(i):
            if i not in C:
                p=G[i]; C[i]=[subprocess.run(['pdftotext',*o,str(p),'-'],capture_output=True,text=True).stdout for o in(['-layout'],[])] if p.suffix=='.pdf' else [html.unescape(re.sub(r'<[^>]+>',s,re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',p.read_text(encoding='utf-8',errors='replace')))) for s in('',' ')]
            return C[i]
        def inn(w,i):
            if i not in N: N[i]=[norm(t) for t in text(i)]
            return any(norm(w) in t for t in N[i])
        by=lambda n:next(z['source_id'] for z in S if n in z['address']); flat=lambda n:re.sub(r'\s+',' ',text(by(n))[1])
        def eq(what,x,y):
            global m
            m+=1
            if x!=y: bad(f'{what}: {x} on the page, {y} in the paper')
        k=0
        for z in Q:
            if inn(z['words'],z['source_id']): k+=1
            else: bad(z['id']+' is not in the copy of '+z['source_id'])
        print(k,'of',len(Q),'quotations found in the papers')
        CA={r['FILING_ID']:r for r in csv.DictReader(open(G[by('dbwebexport')],encoding='latin-1'),delimiter='\t')}; d=lambda s:'%04d-%02d-%02d'%(lambda a:(a[2],a[0],a[1]))([int(x) for x in s.split()[0].split('/')])
        for r in LO:
            if r['state']=='California': c=CA[r['report']]; eq('report '+r['report'],('SECURE AI PROJECT','F635',r['from_day'],r['to_day'],True),(c['FILER_NAML'],c['FORM_TYPE'],d(c['FROM_DATE']),d(c['THRU_DATE']),r['subject'] in re.sub(r'\s+',' ',c['LBY_ACTVTY'])))
            else:
                J=json.loads(G[r['source_id']].read_text()); c=[x for x in J if x.get('focus_identifying_number')==r['subject'] and r['office'] in x['party_name']]; eq('report '+r['report']+', '+r['office'],(True,{('2026','May/June','Secure AI Project')}),(bool(c),{(x['reporting_year'],x['reporting_period'],x['contractual_client_name']) for x in c})); eq('who reported, '+r['report'],r['who_reported']=='Secure AI Project',c[0]['principal_lobbyist_name']=='Secure AI Project')
        eq('no Department of Justice before July',[],[n for n in('3111326','3147750','3181248') if 'JUSTICE' in CA[n]['LBY_ACTVTY']]); eq('draft legislation',True,'DRAFT LEGISLATION SPONSORED BY SECURE AI PROJECT: LEGISLATURE, DEPARTMENT OF TECHNOLOGY' in CA['3228468']['LBY_ACTVTY'])
        J=json.loads(G[by('=799313')].read_text()); eq('Google',{('2026','Mar/Apr','Google Client Services LLC')},{(x['reporting_year'],x['reporting_period'],x['contractual_client_name']) for x in J if x.get('focus_identifying_number','').startswith('Regulatory discussion with the DFS team regarding draft rules and requirements under the RAISE Act.')})
        t=flat('survivalandflourishing'); i=t.index('Secure AI Project Main:'); eq('the list of the fund',True,'$383,000 Speculation: ($520,000)† Secure AI Project, Inc. General support Jaan Tallinn' in t[i:i+260])
        t=flat('lesswrong'); eq('the ad',(True,)*4,('27th Mar 2026' in t,'The pay range is $114-153k. The job posting closes April 7th.' in t,'The pay range is $144-193k. The job posting closes May 11th.' in t,'The pay range is $172,787 - $213,995' in t))
        for n in('jcid=504604','jcid=508547'): eq('SB 53 in the posting, '+n,False,bool(re.search(r'SB\s*53|Transparency in Frontier',flat(n))))
        t=flat('assureact'); q=t.index('may appoint up to 10 frontier AI safety officers within'); eq('the section of the bill','8586.51',re.findall(r'SEC(?:TION)?\. \d+\. Section ([\d.]+\d) is ',t[:q])[-1])
        a=[i+1 for i,x in enumerate(text(by('apcp-analysis'))[0].split('\f')) if 'sponsored by Encode Justice' in re.sub(r'\s+',' ',x)]; eq('page of the analysis',[2],a)
        for n,x in(('apcp-analysis','Date of Hearing: July 16, 2025'),('bauer-kahan','December 7, 2026' if 'December 7, 2026' in flat('bauer-kahan') else 'December 07, 2026'),('ai-safety-governor-hochul','September 21, 2026'),('confirmations-tremaine','September 1, 2021')): eq('the day, '+n,True,x in flat(n))
        eq('the talk',True,bool(re.search(r'December 21(?:st)?,? 2026|2026-12-21',flat('80000hours')+G[by('80000hours')].read_text(encoding='utf-8',errors='replace')))); eq('May 2021',True,bool(re.search('May 28, 2021|May 2[0-9], 2021',flat('124-million'))))
        print(m,'entries read again in the papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,StopIteration) as x: bad('a paper: '+repr(x)[:120])
print(len(JO),'jobs,',len(LO),'lines of lobbying,',len(Q),'quotations,',len(S),'sources')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
