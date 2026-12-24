import csv,datetime,io,re,zipfile
D=datetime.date
EIGHT=[('Karen Spilka','Karen Spilka','Senate president','Democrat'),('Ronald Mariano','Ronald Mariano','speaker','Democrat'),('Aaron Michlewitz','Aaron Michlewitz','negotiator','Democrat'),('Barry Finegold','Barry R. Finegold','negotiator','Democrat'),('Michael Rodrigues','Michael J. Rodrigues','negotiator','Democrat'),('Carole Fiola','Carole Fiola','negotiator','Democrat'),('Michael Soter','Michael J. Soter','negotiator','Republican'),('Peter Durant','Peter J. Durant','negotiator','Republican')]
LIST=[('Karen Spilka','Karen Spilka'),('Ronald Mariano','Ronald Mariano'),('Aaron Michlewitz','Aaron Michlewitz'),('Barry Finegold','Barry R. Finegold'),("Senate Democrats' fund",'Committee for a Democratic Senate Pol Action Comm.'),("House Democrats' fund",'House Victory Fund Political Action Committee'),('Michael Rodrigues','Michael J. Rodrigues'),('Michael Rush','Michael Rush'),('Mark Cusack','Mark James Cusack'),('William Brownsberger','William N. Brownsberger'),('Michael Finn','Michael J. Finn'),('John Lawn','John Lawn'),('Michael Moore','Michael Moore'),('Tricia Farley-Bouvier','Tricia Farley-Bouvier'),('Nick Collins','Nicholas P. Collins'),("James O'Day","James O'Day")]
WHO=[('Steven Bills','ste','bills?'),('Rishi Gupta','ris','gupta'),('Evan Hubinger','eva','hubinger'),('Daniel Ziegler','dan','z(ie|ei)gler'),('Andrew Callahan','and','call?ahan'),('Ross Nordby','ros','nord?by'),('Tao Lin','tao','lin'),('Raphael Lee','(rap|ral)','lee'),('Kyle Fish','kyl','fish'),('Brian Chen','bri','chen'),('Monty Evans','mon','evans'),('Todor Markov','tod','markov'),('Adam Jermyn','ada','jermyn'),('Michael Lucy','mic','lucy'),('Sylvia Hurlimann','syl','hurlimann'),('Peter Lofgren','pet','lofgren'),('Mike Krieger','mi','krieger'),('Jake Ehrlich','jak','ehrlich')]
AN=re.compile(r'(?i)\ba(n)?thropic')
LOBBY=re.compile(r'(?i)lobby|gov\w*\.? *(affairs|relations|rel)|legislative agent|public (affairs|policy)')  # by what they typed as job or employer
OTHERS=[('OpenAI',r'(?i)\bopen ?ai\b'),('Google',r'(?i)\bgoogle\b|deepmind'),('Meta',r'(?i)^meta($|,| inc| platforms)|facebook'),('Microsoft',r'(?i)\bmicrosoft\b')]
def read(p):
    """every gift of a person (record type 201) in one of the state's yearly files"""
    z=zipfile.ZipFile(p); T=lambda n:csv.DictReader(io.TextIOWrapper(z.open(n),encoding='utf-8',errors='replace'),delimiter='\t'); R={x['Report_ID']:x['OCPF_Full_Name'] for x in T('reports.txt')}; G=[]
    for x in T('report-items.txt'):
        if x['Record_Type_ID']=='201' and x['Date'] and x['Report_ID'] in R:
            m,d,y=map(int,x['Date'].split('/')); c=lambda k:re.sub(r'\s+',' ',(x[k] or '')).strip()
            G.append(dict(day=D(y,m,d).isoformat(),dollars=round(float(x['Amount']),2),first=c('First_Name'),last=c('Name'),city=c('City'),state=c('State'),zip=c('Zip')[:5],employer=c('Employer'),job=c('Occupation'),to=R[x['Report_ID']],item=x['Item_ID'],report=x['Report_ID']))
    return G
def person(g):
    """one of the 18, by last name and first letters, outside Massachusetts, or with Anthropic as the employer"""
    for n,f,l in WHO:
        if re.fullmatch(l,g['last'].lower()) and re.match(f,g['first'].lower()) and (AN.search(g['employer']) or g['state'].upper()!='MA' and g['to']=="James O'Day"): return n
def gifts(G): return sorted(((n,g) for g in G for n in [person(g)] if n and g['day']>='2026-08-07'),key=lambda q:(q[0],q[1]['day'],q[1]['to'],q[1]['item']))
def crowd(G,least=0.0,since='2026-01-01'):
    """how many of the 16 names did a person reach with at least so many dollars each?  One person = last name (misspellings joined) + first three letters.  Gives {names: [people, of them with Anthropic, of them lobbying]}"""
    X={}; fix={'norby':'nordby','calahan':'callahan','zeigler':'ziegler'}; L={b for _,b in LIST}
    for g in G:
        if g['day']>=since and g['to'] in L:
            l=g['last'].lower(); l=fix.get(l,l); f=g['first'].lower()[:3]
            if l=='lee' and f=='ral': f='rap'
            x=X.setdefault((l,f),[{},False,False]); x[0][g['to']]=x[0].get(g['to'],0)+g['dollars']; x[1]|=bool(AN.search(g['employer'])); x[2]|=bool(LOBBY.search(g['job']+' / '+g['employer']))
    C={}
    for k,(s,a,b) in X.items():
        n=sum(v>=least and v>0 for v in s.values())
        if n: c=C.setdefault(n,[0,0,0]); c[0]+=1; c[1]+=a; c[2]+=b
    return C
CROWD=[('any sum, since August 1, 2026',0.0,'2026-08-01'),('any sum, all of 2026',0.0,'2026-01-01'),('$500 or more to each, all of 2026',500.0,'2026-01-01')]
def crowd_rows(G):
    R=[]
    for n,l,s in CROWD:
        C=crowd(G,l,s)
        for k in (1,6): R.append((n,str(k))+tuple(str(sum(v[i] for m,v in C.items() if m>=k)) for i in range(3))+(str(max(m for m,v in C.items() if v[0]>v[1] or v[1]==0)),))
    return R
def others(G):
    E={b for _,b,_,_ in EIGHT}; O=[]
    for n,p in [('Anthropic',AN.pattern)]+OTHERS:
        q=[g for g in G if re.search(p,g['employer'])]; O.append((n,sum(g['to'] in E and g['day']>='2026-07-30' for g in q),sum(g['day']>='2026-07-30' for g in q)))
    return O
def money(G):
    four={b for a,b,r,p in EIGHT if r=='negotiator' and p=='Democrat'}; q=[g for g in G if g['to'] in four and g['day']>='2026-07-30']
    return round(sum(g['dollars'] for g in q),2),round(sum(g['dollars'] for g in q if AN.search(g['employer'])),2)
