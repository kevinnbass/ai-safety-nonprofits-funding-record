"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder (needs pdftotext): python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,subprocess,sys
from datetime import date
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
PA,BI,OF,Q=(rows('tables/'+n+'.tsv') for n in('three_papers','the_bill','switched_off','quotations')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI
AD={z['source_id']:z['address'] for z in S}; W={z['id']:z for z in Q}
def need(w,t=T,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(14)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(45)] or any(z['source_id'] not in AD for z in Q): bad('ids of the sources or quotations')
    # the three papers
    D=[date.fromisoformat(r['day']) for r in PA]; day=lambda x:f'{x:%B} {x.day}, {x.year}'
    if [day(d) for d in D]!=['November 10, 2026','November 16, 2026','December 15, 2026']: bad('days of the three papers')
    need(f"From the first to the last it's {(D[-1]-D[0]).days} days."); need(f'within {(D[-1]-D[0]).days} days',LI)
    if not D[1]<date(2026,12,7)<D[2] or not 28<(D[-1]-D[0]).days<=35: bad('five weeks, or the bill in between')
    for r,d in zip(PA,D): z=W[r['quotation_id']]; need(f"| {day(d)} | {r['who']} | \"{z['words']}\" | [{z['where']}]({AD[z['source_id']]}) |")
    # the bill
    if len({r['section'] for r in BI})!=len(BI) or len(BI)!=10: bad('sections of the bill')
    for r in BI:
        z=W[r['quotation_id']]; need(f"| [{r['section'].replace('22757.12.7 ','')}]({AD[z['source_id']]}) | {r['in_plain_words']} | \"{z['words']}\" |")
        if z['where']!=r['section'] or z['who']!='AB 1': bad('section '+r['section'])
    # what it switches off
    if len(OF)!=5: bad('lines of what the bill switches off')
    for r in OF: z=W[r['quotation_id']]; need(f"| {r['what_the_bill_names']} | {r['what_it_asks_for_today']} | \"{z['words']}\" ([{z['where']}]({AD[z['source_id']]})) |")
except (KeyError,ValueError,IndexError,TypeError,AttributeError) as x: bad('a cell: '+repr(x)[:90])
# every quotation stands on the page, and its address and place stand behind it in the same line
LN=T.split('\n')
for z in Q:
    hit=[l for l in LN if '"'+z['words']+'"' in l or '"'+z['words']+' ' in l or ' '+z['words']+'"' in l]
    if not hit: bad(z['id']+' is not on the page in quotation marks'); continue
    pl=z['where'].split(' ',1)[1] if z['where'].startswith('22757.12.7 (') else z['where']; ok=False
    for l in hit:
        a=l.split(z['words'],1); near=re.search(r'\[([^\]]*)\]\(([^)\s]+)\)',a[1]); near=near.groups() if near else None
        if l.startswith('| ['): near=re.search(r'\[((?:[^\]])*)\]\(([^)\s]+)\)',a[0]).groups()
        if near and near[1]==AD.get(z['source_id']) and (z['where']=='web page' or near[0].endswith(pl)): ok=True
    if not ok: bad(z['id']+': its address or place is not beside it')
MONTH='(?:January|February|March|April|May|June|July|August|September|October|November|December)'
if set(re.findall(r'\bAB \d+',Y))!={'AB 1'} or set(re.findall(r'\bSB \d+',Y))!={'SB 813'}: bad('the name of a bill')
need('[the whole bill on our page about it]('+next((z['address'] for z in S if z['what'].startswith('AB 1 (Bauer-Kahan)')),'?')+')')
if set(re.findall(MONTH+r' (?:\d+, )?20\d\d',Y))!={'November 10, 2026','November 16, 2026','December 15, 2026','December 7, 2026','December 1, 2027','August 4, 2026','December 13, 2026'}: bad('a day on the page')
for w in ('# California\'s new AI bill would make the big AI companies pay for inspectors that the state picks, at "a reasonable market rate".','"significantly exceeds supply", and three papers in five weeks say that a law helps to make the market','The bill came in between, on December 7, 2026.','and the sentence is the same in both.','AB 1 was introduced on December 7, 2026. Its lead author is Assembly Member Bauer-Kahan. It isn\'t a law yet.','stand in section 22757.12.7, and who can be one stands in section 22757.11.','([page 39](','([section 22757.11 (n)](','(a)(9) names three parts of California\'s law and the state\'s contracting manual.','The manual also says that contracts of $20,000 "or more must be advertised','([page 83](','It still could ask for bids. The bill doesn\'t forbid it.','**It points to METR there.** Footnote 46, on the same page:','It doesn\'t say which ones it means.','**METR takes no money from AI companies so far,** only free use of their models.','**One of the 13 authors of the Carnegie study is at Anthropic today.** Anthropic wrote on August 4, 2026 that Tino Cuéllar "will join','**The lead writer of the study also worked on the state\'s report.**','([page 84](','**It\'s the companies\' money and not the state\'s.** The rule of three bids guards','**A company can\'t pick its own inspector anymore.**','**After three years at most a new one has to come.**','**The state can throw an inspector out.**','([section 22757.12.7 (i)(1)(A)](','([page 45](','([section 19130 (b)(2)](','([section 22757.12.7 (a)(9)](','**The bill isn\'t a law, and some figures in it are still blank.**','([section 22757.15 (a)](','Pruthvirajsinh Zala wrote on December 13, 2026 in Life of the Law:','Claude, which is made by Anthropic, read the papers and wrote this page.'): need(w)
for w in ('([page 37](','([point 6]('): need(w,T,2)
for w in ("**That the market doesn't exist.**",'**That any inspector has been chosen.**','**That METR wrote the bill or will get the job.**','**That METR is one of the few that Anthropic means.**','**That the price will be too high.**','**That anybody broke a rule.**',"**That the bids were switched off for somebody's sake.**",'**That the three papers were agreed on.**','The study has 13 authors',"It says that he did his work on it at the Carnegie Endowment.",'as it was introduced on December 7, 2026.'): need(w,LI)
for z in S:
    if '('+z['address']+')' not in T: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values(): bad('address '+a)
    elif not (O/a).exists() and a!='CARD.png': bad('no file '+a)
norm=lambda t:re.sub(r'[\s\u00ad-]+','',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')).lower()
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
     try:
        C={}; m=0; clean=lambda t:html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?i)</(?:p|h\d|li|div)>',lambda k:'\n'+k[0],re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',re.sub(r'(?s)<\?.*?\?>','',t)))))
        def text(i):
            if i not in C: p=G[i]; C[i]=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,text=True).stdout if p.suffix=='.pdf' else clean(p.read_text(encoding='utf-8',errors='replace'))
            return C[i]
        P=lambda n:text(next(z['source_id'] for z in S if n in z['what']))
        # the printed page of a PDF: the number at the foot, or at the head or foot beside the title
        def pages(i):
            o={}
            for p in text(i).split('\f'):
                L=[l.strip() for l in p.split('\n') if l.strip()]
                if L:
                    k=re.fullmatch(r'(\d+)',L[-1]) or re.fullmatch(r'State Contracting Manual . Volume I\s+(\d+)',L[-1]) or re.fullmatch(r'(\d+)\s+TRUST BUT VERIFY',L[-1])
                    if k: o.setdefault(k[1],p)
            return o
        # the bill, cut at its section numbers and letters: place -> words
        def places(t):
            o={}; sec=''; a=['']*4
            for l in t.split('\n'):
                l=re.sub(r'\s+',' ',l).strip(); k=re.search(r'to read: ?(22757\.[\d.]*\d)\.',l)
                if re.match(r'SEC(?:TION|\.) \d+\.',l): sec=k[1] if k else ''; a=['']*4; l=l[k.end():].strip() if k else l
                while (k:=re.match(r'\((\w{1,4})\)\s*',l)):
                    x=k[1]; l=l[k.end():]
                    if x.isdigit(): a[1:]=[x,'','']
                    elif x.isupper(): a[2:]=[x,'']
                    elif re.fullmatch('[ivx]+',x) and not (x=='i' and a[0]=='h'): a[3]=x
                    else: a=[x,'','','']
                if sec: w=sec+' '+''.join(f'({x})' for x in a if x); o[w]=o.get(w,'')+' '+l
            return o
        BP=places(P('AB 1 (Bauer-Kahan)')); AN=re.sub(r'\s+',' ',P('Policy principles')); HE=['Embedded evaluation should focus on a defined set','IVOs should review developers','Governments should be able to act on what IVOs find','IVOs should have roughly the same access','IVO reports should be public','IVOs should be independent from the developers they assess','Policy should help build a larger','Looking ahead']
        cut=[AN.index('As AI models grow more powerful')]+[AN.rindex(x) for x in HE]; k=0
        if cut!=sorted(cut): bad('the seven points of Anthropic')
        for z in Q:
            i,w,x=z['source_id'],z['where'],next(s['what'] for s in S if s['source_id']==z['source_id'])
            if w.startswith('22757.'): t=BP.get(w,'') if x.startswith('AB 1 (Bauer-Kahan)') else ''
            elif w.startswith('page '): t=pages(i).get(w[5:],'')
            elif w=='opening' or w.startswith('point '): j=0 if w=='opening' else int(w[6:]); t=AN[cut[j]:cut[j+1]] if 'Policy principles' in x else ''
            elif w.startswith('section '):
                t=text(i); n=w.split()[1]; t=t if f'section {n}' in t[:400] else ''
            else: t=text(i) if w=='web page' else ''
            if norm(z['words']) in norm(t): k+=1
            else: bad(z['id']+' is not in the copy of '+i+' at '+w)
        print(k,'of',len(Q),'quotations found in the papers, at their places')
        def eq(what,x,y):
            global m
            m+=1
            if x!=y: bad(f'{what}: {x} on the page, {y} in the paper')
        c=P('the web page itself'); i=c.index('Scott Singer'); a=c[i:c.index('Published on',i)]; eq('authors of the study',13,len([x for x in re.split(r',|\n',a) if x.strip()])); eq('its day','Nov 10, 2026',re.search(r'Published on\s*(\w+ \d+, \d{4})',c)[1]); eq('the author now at Anthropic',True,re.search(r'\(Tino\) Cu\u00e9llar, Carnegie Endowment for International Peace\*\*\*(?!\*)',c) is not None and re.search(r'(?<!\*)\*\*\* Work completed at Carnegie Endowment for International Peace, now at Anthropic',c) is not None); eq('the lead writer',True,norm('Lead Writer Scott R. Singer') in norm(c))
        t=P('AI Safety in 2026 and Beyond'); eq('day of the report',True,'November 16, 2026' in t[:900] and norm('A Report to the Governor from the California Government Operations Agency') in norm(t[:900])); a=norm(pages(next(z['source_id'] for z in S if 'AI Safety in 2026' in z['what']))['46']); eq('the next sentence, and the ideas without an opinion',True,norm('exceeds supply. Tying mandates') in a and norm('having IVOs assigned by the government, and developing pooled payment mechanisms. We do not offer an opinion') in a)
        eq('footnote 46',True,re.search(r'basis\.46',t) is not None and re.search(r'\n46\s+Singer et al\., Trust but Verify, 76, 79; METR',t) is not None)
        eq('day of Anthropic\'s paper',True,'Dec 15, 2026' in AN); t=re.sub(r'\s+',' ',P('first Chief Global Affairs Officer')); eq('the officer',True,'Aug 4, 2026' in t and 'Cu\u00e9llar will join Anthropic as its first Chief Global Affairs Officer' in t)
        t=P('AB 1 (Bauer-Kahan)'); eq('day and author of the bill',True,'2026-12-07' in t[:900] and re.search(r'Introduced by\s*Assembly Member\s*Bauer-Kahan',t) is not None); eq('the office',True,'Office of Emergency Services' in ' '.join(v for v in BP.values()) or 'Office of Emergency Services' in t); eq('what (a)(9) names',(3,1),(BP['22757.12.7 (a)(9)'].count('(commencing with Section'),BP['22757.12.7 (a)(9)'].count('State Contracting Manual')))
        eq('the sentence on the market rate in the copy of the sponsors',1,norm(P('AB 1, the copy of its sponsors')).count(norm(next(z['words'] for z in Q if z['where']=='22757.12.7 (a)(8)')))); t=P('State Contracting Manual'); eq('from how much on',True,re.search(r'Contracts of \$ ?20,000 or more must be advertised',t) is not None); eq('edition',True,'CURRENT AS OF JUNE 2026' in t[:900])
        t=P('Life of the Law'); eq('day and author of the Substack piece',True,'Dec 13, 2026' in t and 'Pruthvirajsinh Zala' in t)
        print(m,'entries read again in the papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,StopIteration) as x: bad('a paper: '+repr(x)[:120])
print(len(Q),'quotations,',len(S),'sources,',len(PA),'papers,',len(BI),'lines of the bill,',len(OF),'lines of what it switches off')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
