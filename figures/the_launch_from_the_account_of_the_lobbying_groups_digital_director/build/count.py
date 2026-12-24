"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,json,re,sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append; ACC='691cdf164ab3532251713db2'; C=ZoneInfo('America/Chicago')
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,G=(rows('tables/'+n+'.tsv') for n in ('quotations','the_days')); S=rows('sources.tsv'); A={s['source_id']:s for s in S}; R,LI=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); X=R+LI
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
ad=lambda i:A[i]['address'] if i in A else '?'
M='x January February March April May June July August September October November December'.split(); day=lambda d:f'{M[int(d[5:7])]} {int(d[8:])}, {d[:4]}'
GR=R.split('\n'); i=next((k for k,l in enumerate(GR) if l.startswith('| Day | Group | What |')),-9)
if any(not re.fullmatch(r'2025-1[12]-\d\d',g['day']) for g in G): bad('a day')
elif GR[i+2:i+3+len(G)]!=[f"| [{day(g['day'])}]({ad(g['source_id'])}) | {g['group']} | {g['what']} |" for g in G]+['']: bad('the table of the days')
if [(g['day'],g['source_id']) for g in G]!=[('2025-11-02','S3'),('2025-11-18','S2'),('2025-11-25','S2'),('2025-11-25','S2'),('2025-11-26','S5'),('2025-11-28','S4'),('2025-12-03','S11'),('2025-12-19','S12')]: bad('the days')
if [g['group'] for g in G]!=['the lobbying group','the political group','the political group','the political group','the political group','the lobbying group','the political group','the sister charity of the lobbying group']: bad('the groups')
for g,w in zip(G,('has the person as "Digital Director"','at 3:03 PM, and 49 minutes later the website','goes online from that account at 6:38 PM',"the same account puts up the picture of the news page at 6:51 PM",'Delaware registers Public First Action Inc.','still has the person as "Digital Director"','three newspaper stories on the launch go online from that account, with the day November 26','the same account puts a picture on the home page')):
    if w not in g['what']: bad('what happened on '+g['day'])
if [(q['id'],q['source_id']) for q in Q]!=[(f'Q{i+1}',x) for i,x in enumerate('S7 S3 S1 S7 S7 S7 S6 S6 S6 S15 S13 S13'.split())] or [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,19)]: bad('ids of the quotations or sources')
for q in Q:
    if q['words'] not in R: bad(q['id']+' does not stand on the page')
for w in ('# Brad Carson calls his two AI groups "operationally different". The account that put the second one\'s launch online has the name of the first one\'s digital director\n','Anthropic announced $20 million for Public First Action on [February 12, 2026]','and another $20 million on [July 21]','which lobbies Congress on AI','from an account with a person\'s name','It stands there three weeks before that day and three days after it.','Claude, which is made by Anthropic, compared the pages and wrote this one.','All times are Central.','**This page left the name out,**',"The check below finds the name in the code and the data of the release and on both team pages, and it doesn't print it.","a reader of the page doesn't see the name. The site is set not to show it.",'Thirteen minutes after the release the account with the same number put up the picture of the site\'s news page.','The code goes to every browser that opens the [','recorded around the Illinois primary (','By their own forms the three super PACs name each other as affiliated, and not the lobbying group or its PAC:','On December 19, 2025 it put a picture on the','from November 26, 2025, file number 10417736.','one day before the group stood in the register','says openly that it was a plan','recorded on March 4, out on March 21.**','out on March 19,**','## Sharing people is legal','that\'s a contribution','and super PACs have no limits.','Ten things are on it','He says in public that he runs both.','From February 2026 on,','paid $81,053 in fees',"The return doesn't say who got them."): need(w)
for w in ('**Who wrote the release.**','That comes with the template, and nobody typed it for this release.','**Who paid.**','Nobody was asked.',"**That sharing people is wrong.** It's legal.","That's a setting of the website builder, and it's the same on the seven news posts that were opened.",'The release was last changed on December 3, 2025',"and the author's box of a post can be changed","it hasn't been changed since",'**That the two groups are one.**','No payment between them stands in any paper that was found.','not how many it takes',"That it's one person is a conclusion.",'from November 2 and from November 28, 2025','they were made on December 3, 2025',"so a program can't open it. The copy is from December 24, 2026.",'The release calls the planned nonprofit "Public First".','come from two machine transcripts that agree','No filing says that'): need(w,LI)
for s in S:
    if '('+s['address']+')' not in X: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for u in re.findall(r'\]\(([^)\s]+)\)',X):
    if u.startswith('http'):
        if u not in {s['address'] for s in S}: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
norm=lambda t:re.sub(r'\s+','',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"').replace('\u00a0',' ').replace('\u2013','-')).lower()
plain=lambda x:html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',x)))
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}
    def raw(i):
        p=have.get(A[i]['sha256_of_the_saved_file']) if i in A else None
        if not p: bad('no copy of '+i); return ''
        return p.read_text(encoding='utf-8',errors='replace')
    def text(i):
        x=raw(i)
        if i=='S6' and x: return norm(' '.join(w['text'] for s in json.loads(x)['segments'] for w in s['words']))
        if i=='S7': return norm(' '.join(l.split('\t',1)[-1].split(': ',1)[-1] for l in x.split('\n')))
        return norm(plain(x))
    W={i:text(i) for i in A}; n=0
    for q in Q:
        if norm(q['words']) in W.get(q['source_id'],''): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    print(n,'of',len(Q),'quotations found in the papers')
    for i,w in (('S5','File Number: 10417736'),('S5','Incorporation Date / Formation Date: 11/26/2025'),('S5','Entity Name: PUBLIC FIRST ACTION INC.'),('S8','$20 million'),('S9','$20 million'),('S14','is a contribution'),('S13','The Commission will examine these factors in the context of the overall relationship'),('S10','81053'),('S7','legally distinct and operationally different')):
        if norm(w) not in W.get(i,''): bad(i+' does not have '+w)
    j={i:json.loads(raw(i) or '{}') for i in ('S2','S11','S12')}; t=lambda v:datetime.fromtimestamp(int(str(v)[:8],16) if isinstance(v,str) else v/1000,C).strftime('%Y-%m-%d %H:%M'); it=j['S2'].get('item',{})
    if (it.get('authorId'),t(it.get('authorId','0')),t(j['S2'].get('website',{}).get('id','0')),t(it.get('publishOn',0)))!=(ACC,'2025-11-18 15:03','2025-11-18 15:51','2025-11-25 18:38'): bad('the times of the account, the site and the release')
    c=j['S2'].get('collection',{}).get('seoData',{}).get('seoImage',{})
    if (c.get('authorId'),t(c.get('addedOn',0)),c.get('updatedOn'),t(it.get('updatedOn',0))[:10])!=(ACC,'2025-11-25 18:51',c.get('addedOn'),'2025-12-03'): bad('the picture of the site or the last change of the release')
    names={'S16':'JOBS AND DEMOCRACY PAC','S17':'DEFENDING OUR VALUES PAC','S18':'PUBLIC FIRST'}
    for i,d in (('S16','20260130'),('S17','20260130'),('S18','20260131')):
        L=[l.split(chr(28)) for l in raw(i).split('\n') if l.strip()]; me=L[1] if len(L)>1 else ['']*9
        if me[0]!='F1A' or names[i].lower()!=me[3].lower() or d not in me or any(n not in ' '.join(x for l in L for x in l).upper() for k,n in names.items() if k!=i) or 'responsible innovation' in raw(i).lower() or 'AFF' not in [x for l in L for x in l]: bad('the form of '+names[i])
    if [(t(k['id']),t(k['publishOn'])[:10]) for k in sorted(j['S11'].get('items',[]),key=lambda k:k['id']) if k['authorId']==ACC]!=[('2025-11-25 18:34','2025-11-25'),('2025-12-03 15:27','2025-11-26'),('2025-12-03 15:28','2025-11-26'),('2025-12-03 15:29','2025-11-26')] or min([t(k['id']) for k in j['S11'].get('items',[]) if k['authorId']!=ACC] or ['0'])[:7]!='2026-02': bad('the news of the site by account')
    p=j['S12'].get('collection',{}).get('seoData',{}).get('seoImage',{})
    if (p.get('authorId'),t(p.get('addedOn',0))[:10],j['S12'].get('website',{}).get('siteTitle'))!=(ACC,'2025-12-19','Center for Responsible Innovation'): bad('the picture on the sister site')
    who=it.get('author',{}).get('displayName') or '\0'
    if f'<meta itemprop="author" content="{who}"/>' not in raw('S1'): bad('the name is not in the code of the release')
    for i in ('S3','S4'):
        if not re.search(re.escape(who)+r'\s*\|[\s|]*Digital Director',html.unescape(re.sub(r'<[^>]+>','|',raw(i)))): bad('the name with its title is not on the team page '+i)
    if any(part.lower() in p.read_text(encoding='utf-8').lower() for p in O.rglob('*') if p.is_file() and p.suffix in('.md','.tsv','.py','.json') for part in who.split() if len(part)>3): bad('a file of this page has the name')
    print("the account's name stands on both team pages, right above the title")
print(len(G),'days,',len(Q),'quotations,',len(S),'sources')
for f in F[:40]: print('FAULT',f)
print('count: '+('FAIL' if F else 'PASS')); sys.exit(bool(F))
