"""Makes the tables of this page out of the saved papers.  (needs pdftotext)
python3 -IB build/make_tables.py PAPERS_FOLDER [--write TABLES_FOLDER]   prints how many rows each has"""
import html,re,subprocess,sys
from pathlib import Path
FIX=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"','\u00a0':' ','\u200b':'','\u2011':'-'})
flat=lambda s:re.sub(r'\s+',' ',s.translate(FIX)).strip()
read=lambda p:p.read_text(encoding='utf-8',errors='replace')
def cells(p):
    """the pieces of text of a page, a table cell or a line each"""
    t=re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',read(p)); t=re.sub(r'(?i)</(td|th|p|li|h\d|tr|div)>','\n',t)
    return [x for x in (flat(l) for l in html.unescape(re.sub(r'<[^>]+>',' ',t)).split('\n')) if x]
def rows(p):
    L=[x.split('\t') for x in read(p).rstrip('\n').split('\n')]
    return [dict(zip(L[0],x)) for x in L[1:]]
ROUND='2021-05-28'   # the day of Anthropic's first big round
FUND='https://survivalandflourishing.fund/recommendations'
# expert: group on the page, label on the card, the words of the EU's biography, recipient on Coefficient's list, purpose there, group on the fund's list
E={
'Seán Ó hÉigeartaigh':('AI: Futures and Responsibility Programme, Cambridge','Cambridge','Director of the AI: Futures and Responsibility Programme at the Leverhulme Centre for the Future of Intelligence',None,None,r'AI: Futures and Responsibility Programme'),
'Nicolas Moës':('The Future Society','Future Society','He is the Executive Director at The Future Society',None,None,r'The Future Society( \(TFS\)|, Inc\.)?'),
'Adam Gleave':('FAR.AI','FAR.AI','the co-founder and chief executive of FAR.AI',r'FAR AI',None,r'FAR AI(, Inc\.)?'),
'Marius Hobbhahn':('Apollo Research','Apollo','the CEO and founder of Apollo Research',r'Apollo Research',None,r'Apollo Research'),
'Charlotte Stix':('Apollo Research','Apollo','the Head of Governance at Apollo Research',r'Apollo Research',None,r'Apollo Research'),
'Markus Anderljung':('Centre for the Governance of AI (GovAI)','GovAI','Director of Policy and Research at GovAI',r'Centre for the Governance of AI',None,r'Centre for the Governance of AI( \(GovAI\)|\.|, Future of Humanity Institute)?'),
'Miles Brundage':('AI Verification and Evaluation Research Institute (AVERI)','AVERI','Executive Director of the AI Verification and Evaluation Research Institute',r'AI Verification and Evaluation Research Institute \(AVERI\)',None,None),
'Jacob Hilton':('Alignment Research Center','ARC','a researcher at the Alignment Research Center',r'Alignment Research Center',None,r'Alignment Research Center( \(Evals Team\))?'),
'Hjalmar Wijk':('METR','METR','leads risk assessment at METR',None,None,r'Model Evaluation (&|and) Threat Research( \(METR\)|, Inc\.)?'),
'Mantas Mazeika':('Center for AI Safety','CAIS','a Research Scientist at the Center for AI Safety',r'Center for AI Safety',None,r'Center for AI Safety( \(CAIS\)|, Inc\.)?'),
'Cassidy Nelson':('Centre for Long-Term Resilience','CLTR','Director of Biosecurity Policy at the Centre for Long-Term Resilience',r'The Centre for Long-Term Resilience',None,r'(The )?Centre for Long-Term Resilience \((CLTR|Alpenglow Group Limited)\)'),
'Maarten Herbosch':('Institute for Law & AI','Law & AI','a Senior Research Scholar at the Institute for Law & AI',r'Institute for Law & AI',None,None),
'Yoshua Bengio':('Mila','LawZero, Mila','Co-President and Scientific Director of LawZero, as well as the Founder and Scientific Advisor of Mila',r'Mila',None,None),
'Maksym Andriushchenko':('Research group of Maksym Andriushchenko, Tübingen','Tübingen','a principal investigator at the ELLIS Institute Tübingen',None,r'\(Maksym Andriushchenko\)',None),
'Zhijing Jin':('Research of Zhijing Jin, Toronto','Toronto','an Assistant Professor of Computer Science at the University of Toronto',None,r'\(Zhijing Jin\)',None),
'Lorenzo Pacchiardi':('Research of Lorenzo Pacchiardi, José Hernández-Orallo and Lucy Cheke, Cambridge','Cambridge','an Assistant Research Professor at the Leverhulme Centre for the Future of Intelligence at the University of Cambridge',None,r'Lorenzo Pacchiardi',None),
'José Hernández-Orallo':('Research of Lorenzo Pacchiardi, José Hernández-Orallo and Lucy Cheke, Cambridge','Cambridge','Director of Research at the Leverhulme Centre for the Future of Intelligence, University of Cambridge',None,r'Lorenzo Pacchiardi',None)}
# past or present ties to an AI company, by the same biographies
TIES={'Miles Brundage':('OpenAI','OpenAI, where he worked from 2018 through 2024'),'Jacob Hilton':('OpenAI','previously worked at OpenAI from 2018 to 2023'),'Charlotte Stix':('OpenAI','established the European Policy function at OpenAI'),
'Adam Gleave':('Google DeepMind','previously worked at Google DeepMind'),'Karl Tuyls':('Meta, DeepMind','he served as Research Director at DeepMind'),'Sahar Abdelnabi':('Microsoft','she was an AI security researcher at Microsoft'),
'Sebastian Cygert':('Amazon','gained industry experience at Amazon'),'Maksym Andriushchenko':('OpenAI, Anthropic','He has participated in red-teaming efforts for OpenAI and Anthropic models')}
def tables(P):
    P=Path(P); T={}
    pdf=subprocess.run(['pdftotext','-layout',str(P/'eu_panel_bios_saved20261008.pdf'),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace').split('\f')
    bio=flat(' '.join(pdf[2:21])); tight=lambda s:re.sub(r'[\W_]+','',s).lower(); B=tight(bio)
    C=cells(P/'ai-scientific-panel.html'); i=next(k for k,x in enumerate(C) if x.startswith('The members have nominated'))
    names=[]
    for x in C[i+1:]:
        m=re.fullmatch(r'(.+?) \(([^()]+)\)',x)
        if not m: break
        names.append((m[1],m[2]))
    if len(names)!=55 or set(E)-{n for n,_ in names}: raise ValueError('the names of the panel')
    for n,v in E.items():
        if tight(v[2]) not in B: raise ValueError('not in the biography: '+n)
    T['the_55.tsv']=(['place','name','country','on_a_list','post_in_the_words_of_the_EU','label_on_the_card'],[(str(k+1),n,c,'yes' if n in E else 'no',E[n][2] if n in E else '-',E[n][1] if n in E else '-') for k,(n,c) in enumerate(names)])
    # ---- the two lists
    CG=[{**r,'recipient':html.unescape(r['recipient'])} for r in rows(P/'funder_list.tsv')]; S=cells(P/'sff_all.html'); F=[]; seen=set()
    for k,x in enumerate(S):
        if not re.fullmatch(r'SFF-20\d\d\S*',x) or k+5>=len(S): continue
        F.append(tuple(S[k:k+6]))   # round, funder, group, dollars, receiver, purpose
    G=[];H=[]
    for n,(g,_,_,a,b,c) in E.items():
        if g in seen: continue
        seen.add(g); who=[z for z in E if E[z][0]==g]
        L=[r for r in CG if r['date']>ROUND and ((a and re.fullmatch(a,r['recipient'])) or (b and re.search(b,r['purpose'])))]; L=sorted({r['row_key']:r for r in L}.values(),key=lambda r:(r['date'],r['row_key']))
        R=[x for x in F if c and re.fullmatch(c,x[2]) and x[0]>='SFF-2021-H2' and re.search('Tallinn|Moskovitz',x[1])]
        for r in L: G.append((g,'Coefficient Giving',r['date'],f"${int(float(r['dollars'])):,}",re.sub(r'\s+',' ',r['purpose']),'-',r['address']))
        for x in R: G.append((g,'Survival and Flourishing Fund',x[0],x[3],x[5],x[1],FUND))
        if not L and not R: raise ValueError('no line: '+g)
        rounds=sorted({x[0][4:] for x in R}); H.append((g,', '.join(who),str(len(L)),f"${sum(int(float(r['dollars'])) for r in L):,}" if L else '-',L[-1]['date'][:7] if L else '-',', '.join(rounds) if rounds else '-'))
    T['the_lines.tsv']=(['group','list','day_or_round','dollars_as_printed','purpose','funder','address'],G)
    T['the_groups.tsv']=(['group','experts','lines_on_Coefficients_list','dollars_there','last_one','rounds_of_the_fund'],H)
    # ---- whose interest form is in the EU's file
    W=[]
    for k,x in enumerate(pdf):
        if 'Declaration of interests (DOI) form for individuals applying' in flat(x) and 'Annex II' not in x:
            z=flat(' '.join(pdf[k:k+8])); m=re.search(r'First name: ?(\S.*?) ?Family name: ?(\S+(?: Duh)?)',z); W.append((str(k+1),(m[1]+' '+m[2]) if m else 'Anna Katariina Wisakanto' if k+1==26 else '?'))   # page 26: the name is in a form field, read from the picture of the page
    T['the_forms.tsv']=(['first_page_in_the_file','whose_form'],W)
    for n,(_,w) in TIES.items():
        if tight(w) not in B: raise ValueError('not in the biography: '+n+' '+w)
    T['ties_to_ai_companies.tsv']=(['name','company','words_of_the_biography'],[(n,c,w) for n,(c,w) in TIES.items()])
    return T
if __name__=='__main__':
    T=tables(sys.argv[1])
    for n,(H,R) in T.items():
        print(n,len(R),H)
        for r in R[:60 if n!='the_lines.tsv' else 200]: print('   ',[c[:70] for c in r])
        if '--write' in sys.argv: (Path(sys.argv[sys.argv.index('--write')+1])/n).write_text('\n'.join('\t'.join(r) for r in [H]+[list(r) for r in R])+'\n',encoding='utf-8')
