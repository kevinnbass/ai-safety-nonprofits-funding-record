"""Makes the tables of this page out of the saved papers.
python3 -IB build/make_tables.py PAPERS_FOLDER [--write TABLES_FOLDER]   prints how many rows each has"""
import html,re,subprocess,sys
from pathlib import Path
FIX=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"','\u00a0':' ','\u200b':''})
WORD=re.compile(r'\b(?:sabotag\w*|steal\w*|stole\w*|theft\w*)',re.I)
flat=lambda s:re.sub(r'\s+',' ',s.translate(FIX)).strip()
plain=lambda h:flat(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?is)<(script|style|svg)\b.*?</\1>',' ',h))))
def whole(p):
    """the text of a page in one line"""
    return flat(html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',p.read_text(encoding='utf-8')))))
def has(t,w):
    n=lambda s:re.sub(r'\s+','',s.translate(FIX))
    if n(w) not in n(t): raise ValueError('not in the paper: '+w[:80])
    return w
def sentences(t): return [s for s in re.split(r'(?<=[.!?])\s+(?=["(]?[A-Z])',t) if s]
def article(p):
    """(place, sentence) of a post of the group's website, without the comments of readers"""
    t=p.read_text(encoding='utf-8'); a=t.index('class="body markup"'); t=t[t.index('>',a)+1:]
    t=t[:t.index('Discussion about this post')]; out=[]
    k=t.find('<div class="footnote"'); main,notes=t[:k],t[k:]
    main=re.sub(r'<a[^>]*class="footnote-anchor"[^>]*>.*?</a>','',main)
    for b in re.split(r'</(?:p|li|h\d)>',main): out+=[('the text',s) for s in sentences(plain(b))]
    for m in re.finditer(r'<a id="footnote-(\d+)".*?</a>(.*?)(?=<div class="footnote"|$)',notes,re.S):
        for b in re.split(r'</(?:p|li)>',m[2]): out+=[('footnote '+m[1],s) for s in sentences(plain(b))]
    return out
def testimony(p):
    """(place, sentence) of the written testimony, page by page; a note at the foot of a page begins with its number"""
    out=[]; r=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,check=True).stdout.decode('utf-8').split('\f')
    pages=[x for x in r if x.strip()]
    for i,x in enumerate(pages):
        L=x.split('\n'); k=next((j for j,l in enumerate(L) if re.fullmatch(r'\s{0,3}\d{1,2}',l) and j>5),len(L))
        out+=[(f'page {i+1}',s) for s in sentences(re.sub(r'(?<=[a-z.,"])\d\d?(?=\s|$)','',flat(' '.join(L[:k]))))]
        n=''
        for l in L[k:]:
            if re.fullmatch(r'\s{0,3}\d{1,2}',l): n=l.strip(); continue
            if l.strip(): out+=[(f'page {i+1}, note {n}',s) for s in sentences(flat(l))]
    return out,len(pages)
# who does it to whom: read by a person, one line a sentence, found by a piece of it
WHO=[('model weights and AI algorithms from being stolen by China','China against American companies'),
('Preventing Theft and Misuse','anybody against AI companies (the title of a study)'),
('then via sabotage if that fails','America against China'),('a deal and/or sabotage','America against China'),
('sabotaging China if coordination','America against China'),("can't keep pace by stealing our progress",'China against American companies'),
('preparing to sabotage and steal IP from China','America against China'),('sabotage them and steal their IP','America against China'),
('ability to steal weights','China against American companies'),('can be stolen as soon as they decide to','China against American companies'),
('does start stealing weights','China against American companies'),('ongoing theft allowed China','China against American companies'),
('without them stealing the algorithms','China against American companies'),('if China is stealing from the US and not vice versa','China against American companies'),
('steal our algorithms, data, and weights','China against American companies'),('stealing all of your IP','China against American companies'),
('diffuse and be stolen by other actors','other actors against AI companies'),('research progress can diffuse or be stolen','other actors against AI companies'),
('make model weights much harder to steal','anybody against Anthropic (a quotation of its CEO)'),('make algorithmic secrets harder to steal','anybody against Anthropic (a quotation of its CEO)'),
('are worse at sabotage','an AI against people'),('scheming, sabotage, and deception','an AI against people'),('without it being sabotaged by AIs','an AI against people'),
('research sabotage threat model','an AI against people')]
def places(P):
    R=[]; t,n=testimony(P/'kokotajlo_testimony_0930.pdf')
    for name,day,S in (('the written testimony for the Senate','2026-09-30',t),('Reacting to Dario\'s "We Must Pace the Frontier, Part 2"','2026-12-01',article(P/'aifutures_1201_reacting.html')),('Analyzing SB 27: Keeping Human Control of AI Act','2026-12-09',article(P/'aifutures_1209_sb27.html'))):
        for place,s in S:
            w=[x.lower() for x in WORD.findall(s)]
            if not w: continue
            c=[b for a,b in WHO if a in s]
            if '(d) sabotaging China' in s:  # one sentence that has both: (c) and (d) of a list
                R+=[(day,name,place,'stealing','China against American companies',s),(day,name,place,'sabotaging','America against China',s)]; continue
            if len(set(c))!=1: raise ValueError(f'{len(c)} readings for: {place}: {s}')
            R+=[(day,name,place,x,c[0],s) for x in w]
    return R,n
# the chapter "Plan B - Sabotage" of AI 2040: (part, words on the card, beginning, end); a note of the chapter is a part of its own
PIECES=[('the story','limited cyberwar','The US and China had already been','focused on AI projects.'),
('the story','','They also start preparing options','the other side will concede.'),
('a note of the chapter','','Note that in any Plan, including Plan A','leverage in negotiations.'),
('the story','Datacenters go dark as their power is cut','After another round of failed negotiations','wrecked by saboteurs.'),
('the story','prepare the option to hit mainland US datacenters | bomb Chinese datacenters and fabs','Chinese forces get ready to blockade','datacenters and fabs.'),
('the story','two unpleasant options | handoff and war','the President is being pressured','handoff and war.'),
('the story','','Handoff. Easing off the brakes','politicians and/or CEOs.'),
('the story','','War. Analysts inform the president','mutually assured destruction.')]
def chapter(p):
    """the pieces above in their order, then the group's own judgment whole, note by note"""
    t=p.read_text(encoding='utf-8'); k='<h1 class="print-supplement-title">'; a=t.index(k+'Plan B \u2014 Sabotage</h1>'); c=t[a:t.index(k,a+9)]
    c=re.sub(r'<span class="sidenote sidenote-left">.*?</span>','',c,flags=re.S)  # each note is printed twice
    c=c.replace('<label class="sidenote-number"></label>','').replace('<span class="sidenote">','</p><p note>').replace('</span>','</p><p>')
    B=[('a note of the chapter' if m[1] else 'x',plain(m[2])) for m in re.finditer(r'<p( note)?[^>]*>(.*?)</p>',c,re.S)]; B=[b for b in B if b[1]]
    if re.search(r'\b(?:steal|stole|theft)',plain(c),re.I): raise ValueError('the chapter has a word on stealing')
    if re.findall(k+r'(Plan [B-Z])\b',t)!=['Plan B','Plan C','Plan D','Plan S']: raise ValueError('the four chapters')
    R=[]; line='\n'.join(b[1] for b in B); q=0
    for part,card,x,y in PIECES:
        i=line.index(x,q); j=line.index(y,i)+len(y); w=line[i:j]; q=j
        if '\n' in w or any(z and z not in w for z in card.split(' | ')) or (part!='the story')!=any(b[0]!='x' and w in b[1] for b in B): raise ValueError('the chapter: '+x)
        R.append((part,card,w))
    k=[b[1] for b in B].index('We have complicated feelings about Plan B.')
    for n,w in B[k:]:
        card=[z for z in ('significantly worse than Plan A or Plan S','the risk of war is high under Plan B','thinks that a good version of Plan B is unlikely','is more optimistic') if z in w]
        R.append(('the judgment' if n=='x' else 'a note in the judgment',' | '.join(card),w))
    if len(R)-len(PIECES)!=13: raise ValueError(f'the judgment has {len(R)-len(PIECES)} pieces')
    return [(str(i+1),)+r for i,r in enumerate(R)]
def named_plans(P):
    """how often the testimony prints each plan, with its notes"""
    r=subprocess.run(['pdftotext','-raw',str(P/'kokotajlo_testimony_0930.pdf'),'-'],capture_output=True,check=True).stdout.decode('utf-8'); f=flat(r)
    n=lambda w:len(re.findall(w,f,re.I)); last=f[f.index('For a suggestion as to what that ambitious action'):]
    return [(a,b,str(n(w)),'yes' if re.search(w,last,re.I) else 'no') for a,b,w in (('Plan A','the deal',r'\bPlan A\b'),('Plan S','Shut it all down',r'\bPlan S\b'),('Plan B','sabotage',r'\bPlan B\b'),('the word sabotage','',r'sabotag'))]
def tables(P):
    P=Path(P); T={}; R,pages=places(P)
    T['where_the_words_stand.tsv']=(['day','paper','place','word','who_against_whom','sentence'],R)
    if pages!=9: raise ValueError('pages of the testimony')
    A=lambda d,w:sum(r[0]==d and r[4]=='America against China' and r[3].startswith(w) for r in R)
    C=lambda d:sum(r[0]==d and r[4].startswith('China') for r in R)
    names=[('2026-09-30','Written testimony of the head of the group, for the Senate'),('2026-12-01','Article of the group'),('2026-12-09','Article of the group, on the new bill')]
    F=[plain(re.search(r'<a id="footnote-'+k+r'".*?</a>(.*?)</div>',(P/f).read_text(encoding='utf-8'),re.S)[1]) for k,f in (('2','aifutures_1201_reacting.html'),('7','aifutures_1209_sb27.html'))]
    if F[0]!=F[1] or not F[0].startswith('Our current best guess') or not F[0].endswith('steal their IP).'): raise ValueError('the footnotes')
    i=F[0].index('Once paused'); T['the_footnote.tsv']=(['part','words'],[('before the card',F[0][:i].strip()),('on the card',F[0][i:])])
    T['the_words_by_paper.tsv']=(['day','paper','sabotage_against_china','steal_against_china','theft_by_china'],[(d,n,str(A(d,'sabotag')),str(A(d,'st')),str(C(d))) for d,n in names])
    T['the_chapter.tsv']=(['number','part','on_the_card','words'],chapter(P/'ai2040_print_1227.html'))
    T['the_plans_in_the_testimony.tsv']=(['words','what_it_is','times','in_note_36'],named_plans(P))
    if [r[2] for r in T['the_plans_in_the_testimony.tsv'][1]]!=['4','1','0','0']: raise ValueError('the plans in the testimony: '+repr(T['the_plans_in_the_testimony.tsv'][1]))
    # ---- who wrote what
    a27,a40,pr,n9,n1,sp,ab=(whole(P/f) for f in ('ai2027.html','ai2040_plan.html','ai2040_print_1227.html','aifutures_1209_sb27.html','aifutures_1201_reacting.html','aifutures_1002_testimony.html','aifp_about.html'))
    raw=(P/'aifutures_1209_sb27.html').read_text(encoding='utf-8'); five=[]
    for n in re.findall(r'"@type":"Person","name":"([^"]+)"',raw):
        if n not in five: five.append(n)
    if len(five)!=5: raise ValueError('writers of Dec. 9: '+repr(five))
    has(n9,'Eli Lifland , Brendan Halstead , Zach Stein-Perlman , and 2 others'); has(n1,'but not far enough Eli Lifland Dec 01, 2026'); has(sp,'On September 30, 2026, I testified to the Senate')
    W=[('2025-04-03','AI 2027',has(a27,'Daniel Kokotajlo, Scott Alexander, Thomas Larsen, Eli Lifland, Romeo Dean')),
       ('July 2026','AI 2040: Plan A',has(a40,'Thomas Larsen , Romeo Dean , Brendan Halstead , Eli Lifland , Ryan Greenblatt , Daniel Kokotajlo').replace(' ,',',')),
       ('2026-09-30','the written testimony for the Senate','Daniel Kokotajlo'),('2026-12-01','the article on the essay of Anthropic\'s CEO','Eli Lifland'),('2026-12-09','the article on SB 27, with footnote 7',', '.join(five))]
    T['who_wrote_what.tsv']=(['day','what','writers','kokotajlo_is_one'],[(d,w,x,'yes' if 'Kokotajlo' in x else 'no') for d,w,x in W])
    # ---- who pays
    g=lambda f:int(re.search(r'<CYContributionsGrantsAmt>(\d+)<',(P/f).read_text(encoding='utf-8'))[1])
    y24,y25=g('irs_aifp_2024b_202623209349316992.xml'),g('irs_aifp_2025_202603209349321670.xml'); tr=whole(P/'trace_aifp.html'); mf=whole(P/'manifund_aifp.html')
    has(tr,'Dec 19, 2024 Jaan Tallinn General support for AI Futures Project Founders Pledge $315,000'); has(mf,"We've recently received a $1.44M grant from the Survival and Flourishing Fund (SFF) and another $3.05M in funding from private donors.")
    L=[l.split('\t') for l in (P/'scan5_lines.tsv').read_text(encoding='utf-8').split('\n') if '994320292' in l]
    fp=[l for l in L if l[3]=='FOUNDERS PLEDGE INC']; mc=[l for l in L if l[3].lower()=='manifold for charity']; amt=lambda l:int(re.search(r'CashGrantAmt=(\d+)','\t'.join(l))[1])
    if len(fp)!=1 or len(mc)!=1 or {fp[0][4],mc[0][4]}!={'2025-12-31'}: raise ValueError('the returns of the givers')
    one=[int(x.replace(',','')) for x in re.findall(r'2025 (?:(?!2025).)*? AI forecasting and policy research by the AI 2027 team Manifund \$([\d,]+)',tr)]
    if sum(one)!=amt(mc[0]): raise ValueError(f'Manifund: {sum(one)} and {amt(mc[0])}')
    for f,a in (('sff_2024.html','505,000'),('sff_2025.html','2,035,000'),('sff_2026.html','1,305,000')):
        if not re.search(r'AI Futures Project .{0,120}\$'+a+r' .{0,120}Jaan Tallinn',whole(P/f)): raise ValueError('the list '+f)
    N=[('named','2024','Jaan Tallinn, through Founders Pledge',315000),('named','2025','Jaan Tallinn, by the list of the Survival and Flourishing Fund, through Founders Pledge',amt(fp[0])),('named','2025',f'{len(one)} gifts on Manifund, each with a giver',sum(one))]
    s=sum(r[3] for r in N); N.append(('without a name','2024 and 2025','everybody else',y24+y25-s)); N.append(('all','2024 and 2025','gifts and grants on the two tax returns',y24+y25))
    T['who_pays.tsv']=(['group','year','who','dollars','of_100'],[(a,b,c,str(d),f'{100*d/(y24+y25):.1f}') for a,b,c,d in N])
    T['the_two_returns.tsv']=(['from','to','gifts_and_grants'],[('2024-08-02','2024-12-31',str(y24)),('2025-01-01','2025-12-31',str(y25))])
    T['the_funds_lists.tsv']=(['year','recommended','source_of_the_money'],[('2024','505000','Jaan Tallinn'),('2025','2035000','Jaan Tallinn'),('2026','1305000','Jaan Tallinn')])
    return T
if __name__=='__main__':
    T=tables(sys.argv[1])
    for n,(H,R) in T.items():
        print(n,len(R))
        for r in R: print('   ',[c[:150] for c in r])
        if '--write' in sys.argv: (Path(sys.argv[sys.argv.index('--write')+1])/n).write_text('\n'.join('\t'.join(r) for r in [H]+[list(r) for r in R])+'\n',encoding='utf-8')
