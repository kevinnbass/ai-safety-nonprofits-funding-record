import csv,io,itertools,re,zipfile
csv.field_size_limit(10**9)
# state, governor from January 2027 on, party, in office on December 24, 2026, words of the committee, limit on the reader
GOV=[('CA','Xavier Becerra','Democrat','no'),('AK','Jonathan Kreiss-Tomkins','Democrat','yes'),('PA','Josh Shapiro','Democrat','yes'),('TN','Marsha Blackburn','Republican','no'),('MD','Wes Moore','Democrat','yes'),('MI','Jocelyn Benson','Democrat','no'),('MN','Amy Klobuchar','Democrat','no'),('GA','Keisha Lance Bottoms','Democrat','no'),('CO','Phil Weiser','Democrat','no'),('MA','Maura Healey','Democrat','yes')]
WORDS={'CA':'becerra for governor','AK':'kreiss-tomkins','PA':'shapiro for pennsylvania','TN':'blackburn, marsha','MD':'moore, wes for maryland','MI':'benson for governor','MN':'klobuchar, amy gov','GA':'keisha for governor','CO':'phil weiser for colorado','MA':'healey committee'}
EIGHT=['CA','AK','PA','MI','MN','GA','CO','MA']  # the states whose whole file is here
NAME=dict(AK='Alaska',AZ='Arizona',CA='California',CO='Colorado',GA='Georgia',IL='Illinois',MA='Massachusetts',MD='Maryland',MI='Michigan',MN='Minnesota',NC='North Carolina',NM='New Mexico',NY='New York',PA='Pennsylvania',RI='Rhode Island',TN='Tennessee',TX='Texas',WA='Washington')
COMPANIES=['Anthropic','Google','Microsoft','OpenAI','Amazon','Nvidia','Meta','Apple','Musk']
FIRST=dict(google='Google',deepmind='Google',youtube='Google',waymo='Google',alphabet='Google',microsoft='Microsoft',linkedin='Microsoft',github='Microsoft',openai='OpenAI',amazon='Amazon',amazoncom='Amazon',aws='Amazon',twitch='Amazon',nvidia='Nvidia',meta='Meta',facebook='Meta',instagram='Meta',whatsapp='Meta',apple='Apple',tesla='Musk',spacex='Musk',xai='Musk',neuralink='Musk',anthropic='Anthropic',anthopic='Anthropic',athropic='Anthropic')
NOT=re.compile(r'apple (bank|valley|tree|ortho|bee|hill|gate|creek|seed|fed|leaf|rub|one)|meta (fin|bank|house)|amazon (watch|cons)',re.I)
def company(e):
    """the first word of the employer box decides"""
    w=re.sub(r'[^a-z ]','',re.sub(r'[-/,.&]',' ',e.lower()).replace('open ai','openai').replace('space x','spacex').replace('x ai','xai')).split(); k=FIRST.get(w[0]) if w else None
    return None if k and NOT.search(e) else k
def tx(p,m,enc='utf-8'): return io.TextIOWrapper(zipfile.ZipFile(p).open(m),encoding=enc,errors='replace',newline='')
def members(p,w): return sorted(n for n in zipfile.ZipFile(p).namelist() if w in n.lower())
def split(n): n=' '.join(n.split()); return tuple(x.strip() for x in n.split(',',1)) if ',' in n else (n.split(' ')[-1],' '.join(n.split(' ')[:-1]))
def rows(st,P):
    """every gift of a person to this state's governor out of the state's own files: (dollars, last name, first name, employer).  P: the files of that state"""
    W=WORDS[st]
    if st=='AK':
        for p in P:
            for r in csv.DictReader(open(p,encoding='utf-8-sig',errors='replace',newline='')):
                if r['Transaction Type']=='Income' and r['First Name'] and W in r['Name'].lower(): yield r['Amount'],r['Last/Business Name'],r['First Name'],r['Employer']
    elif st=='CA':
        f=tx(P[0],'CalAccess/DATA/CVR_CAMPAIGN_DISCLOSURE_CD.TSV'); h=f.readline().rstrip('\r\n').split('\t'); a=h.index('FILING_ID'); n=h.index('FILER_ID'); F={q[a] for q in (l.split('\t') for l in f if 'ecerra' in l.lower()) if q[n]=='1480025'}; B={}  # his own committee, other committees have his name in theirs
        f=tx(P[0],'CalAccess/DATA/RCPT_CD.TSV'); h=f.readline().rstrip('\r\n').split('\t'); I=[h.index(k) for k in ('FILING_ID','AMEND_ID','FORM_TYPE','ENTITY_CD','AMOUNT','CTRIB_NAML','CTRIB_NAMF','CTRIB_EMP')]
        for l in f:
            if l.split('\t',1)[0] in F and ('/2025 ' in l or '/2026 ' in l):
                c=l.rstrip('\r\n').split('\t'); g=[c[i] for i in I]
                if g[3]=='IND' and g[2] in ('A','C','A-1'): B.setdefault(g[0],{}).setdefault(int(g[1] or 0),[]).append(g[4:])
        for v in B.values(): yield from v[max(v)]  # the newest version of each report
    elif st=='CO':
        for p in P:
            for r in csv.DictReader(tx(p,members(p,'contributiondata')[0])):
                if r['ContributorType']=='Individual' and W in r['CommitteeName'].lower() and r['ContributionDate']>='2025': yield r['ContributionAmount'],r['LastName'],r['FirstName'],r['Employer']  # a gift marked as amended stays in, because its refund stands as a line of its own with a minus
    elif st=='GA':
        for p in P:
            f=open(p,encoding='utf-8-sig',errors='replace',newline=''); f.readline()
            for r in csv.DictReader(f):
                if 'ndividual' in (r['Contributor Type'] or '') and W in (r['Campaign Committee'] or '').lower(): l,x=split(r['Contributor Name']); a=r['Transaction Amount']; yield ('-' if r['Contribution Type'].startswith('Return') and '-' not in a and '(' not in a else '')+a,l,x,r['Contributor Employer']  # a returned gift counts against the giver
    elif st=='MA':
        for p in P:
            R={r['Report_ID'] for r in csv.DictReader(tx(p,'reports.txt'),delimiter='\t') if r['CPF_ID']=='15710'}
            for r in csv.DictReader(tx(p,'report-items.txt'),delimiter='\t'):
                if r['Record_Type_ID'] in ('201','211') and r['First_Name'] and r['Report_ID'] in R: yield r['Amount'],r['Name'],r['First_Name'],r['Employer']
    elif st=='MI':
        for p,m in ((p,m) for p in P for m in members(p,'.txt')):
            f=tx(p,m,'latin-1'); a=f.readline()
            if a.startswith('doc_seq'): h=[k.strip() for k in a.rstrip('\r\n').split('\t')]; a=''
            I=[h.index(k) for k in ('amount','contributor_l_name_or_org','contributor_f_name','contributor_employer','com_legal_name','received_date')]
            for l in itertools.chain([a] if a else [],f):
                if W in l.lower():
                    c=l.rstrip('\r\n').split('\t')
                    if len(c)>21 and W in c[I[4]].lower() and c[I[2]].strip() and c[I[5]][-4:]>='2025': yield [c[i] for i in I[:4]]
    elif st=='MN':
        for r in csv.DictReader(open(P[0],encoding='utf-8-sig',errors='replace',newline='')):
            if r['Contrib type']=='Individual' and W in r['Recipient'].lower() and r['Receipt date']>='2025': l,x=split(r['Contributor']); yield r['Amount'],l,x,r['Contrib Employer name']
    elif st=='PA':
        for z in P:
            K={}
            for r in csv.DictReader(tx(z,members(z,'filer')[0],'latin-1')): r={(a or '').upper():b for a,b in r.items()}; K[r['CAMPAIGNFINANCEID']]=r['FILERNAME'] or ''
            for r in csv.DictReader(tx(z,members(z,'contrib')[0],'latin-1')):
                if W in K.get(r['CampaignFinanceID'],'').lower():
                    for i in '123':
                        if (r['CONTDATE'+i] or '')>='2025': l,x=split(r['CONTRIBUTOR'] or '?'); yield r['CONTAMT'+i],l,x,r['ENAME']
def compare(st,P):
    """{company: [dollars, set of people who didn't get all of it back]} and all dollars of people to this governor"""
    C={k:[0.0,{}] for k in COMPANIES}; T=0.0
    for a,l,f,e in rows(st,P):
        a=float(str(a).replace('$','').replace(',','').replace('(','-').replace(')','') or 0); T+=a; k=company(' '.join((e or '').replace('"','').split()))
        if k: C[k][0]+=a; n=(re.sub('[^a-z]','',l.lower()),re.sub('[^a-z]','',f.lower())[:2]); C[k][1][n]=C[k][1].get(n,0)+a
    return {k:(round(v[0],2),{n for n,d in v[1].items() if d>.004}) for k,v in C.items()},round(T,2)
FILES=dict(AK=['S55','S1'],CA=['S2'],CO=['S3','S4'],GA=['S5','S6','S7','S8'],MA=['S9','S10'],MI=['S56','S11'],MN=['S12'],PA=['S57','S13'])
SAVED=dict(S1='ak_2026.csv',S2='ca_dbwebexport.zip',S3='co_2025.zip',S4='co_2026.zip',S5='ga_2025-01.csv',S6='ga_2026-01.csv',S7='ga_2026-07.csv',S8='ga_2026-10.csv',S9='ma_2025.zip',S10='ma_2026.zip',S11='mi_2026.zip',S12='mn_all.csv',S13='pa_2026.zip',S55='ak_2025.csv',S56='mi_2025.zip',S57='pa_2025.zip')
def files(folder,st): return [str(folder/SAVED[i]) for i in FILES[st]]
# the most that one person may give to one candidate for governor in this election, primary and general together (Massachusetts: in a year)
LIMIT=dict(CA=78400,GA=16800,TN=10600,MI=8325,MD=6000,MN=4000,CO=1450,MA=1000)
# when the six new governors start: state: (day, source, words in the source)
STARTS=dict(MI=('2027-01-01','S59','noon on January 1, 2027'),CA=('2027-01-04','S60','sworn in as Newsom\u2019s replacement on Jan. 4'),MN=('2027-01-04','S61','takes office Monday, Jan. 4'),GA=('2027-01-12','S62','scheduled to take the oath of office on January 12, 2027'),CO=('2027-01-12','S63','Tuesday, Jan. 12 with the swearing-in ceremony of Weiser'),TN=('2027-01-16','S64','will assume office as Tennessee\'s 51st governor on January 16, 2027'))
def fund(p):
    """the DGA Victory Fund in Minnesota's file: every gift of a person who lists Anthropic, (last name, first name, day, dollars)"""
    return sorted(((*split(r['Contributor']),r['Receipt date'],f"{float(r['Amount']):.2f}") for r in csv.DictReader(open(p,encoding='utf-8-sig',errors='replace',newline='')) if r['Recipient']=='DGA Victory Fund' and company(r['Contrib Employer name'] or '')=='Anthropic'),key=lambda x:x[2])
def full(p):
    """California: everybody who gave Xavier Becerra's own committee $78,400 or more, {(last, first): employer}; reports to October 17, 2026, and the quick notices of the days since"""
    import collections,datetime
    f=tx(p,'CalAccess/DATA/CVR_CAMPAIGN_DISCLOSURE_CD.TSV'); h=f.readline().rstrip('\r\n').split('\t'); a,n=h.index('FILING_ID'),h.index('FILER_ID'); F={q[a] for q in (l.split('\t') for l in f if 'ecerra' in l.lower()) if q[n]=='1480025'}
    S=collections.defaultdict(float); E=collections.defaultdict(collections.Counter); B={}; V={}; k=lambda l,x:(' '.join(l.upper().split()),(x.upper().split() or [''])[0])
    f=tx(p,'CalAccess/DATA/RCPT_CD.TSV'); h=f.readline().rstrip('\r\n').split('\t'); I=[h.index(z) for z in ('FILING_ID','AMEND_ID','FORM_TYPE','ENTITY_CD','AMOUNT','CTRIB_NAML','CTRIB_NAMF','CTRIB_EMP')]
    for l in f:
        if l.split('\t',1)[0] in F and ('/2025 ' in l or '/2026 ' in l):
            g=[l.rstrip('\r\n').split('\t')[i] for i in I]
            if g[3]=='IND' and g[2] in ('A','C','A-1'): B.setdefault(g[0],{}).setdefault(int(g[1] or 0),[]).append(g[4:])
    for v in B.values():
        for d,l,x,e in v[max(v)]: S[k(l,x)]+=float(d); E[k(l,x)][e]+=1
    f=tx(p,'CalAccess/DATA/S497_CD.TSV'); h=f.readline().rstrip('\r\n').split('\t'); I=[h.index(z) for z in ('FILING_ID','AMEND_ID','FORM_TYPE','ENTY_NAML','ENTY_NAMF','CTRIB_EMP','CTRIB_DATE','AMOUNT','TRAN_ID')]
    for l in f:
        if l.split('\t',1)[0] in F:
            q=[l.rstrip('\r\n').split('\t')[i] for i in I]
            if q[2]=='F497P1' and q[4] and q[6]: V.setdefault((q[0],q[8]),{})[int(q[1])]=q
    for v in V.values():
        q=v[max(v)]
        if datetime.datetime.strptime(q[6].split(' ')[0],'%m/%d/%Y')>datetime.datetime(2026,10,17): S[k(q[3],q[4])]+=float(q[7] or 0); E[k(q[3],q[4])][q[5]]+=1
    return {a:' '.join(E[a].most_common(1)[0][0].split()) for a,v in S.items() if v>=78399.99},sum(v>=499.99 for v in S.values())
