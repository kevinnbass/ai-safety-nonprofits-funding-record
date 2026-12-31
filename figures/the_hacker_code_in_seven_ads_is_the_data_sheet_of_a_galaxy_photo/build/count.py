"""Holds the lines in the ad against the two data sheets, and the tables against this page.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,sys
from datetime import date
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
A,G,Q,S=(rows(n) for n in ('tables/the_lines.tsv','tables/the_ads.tsv','tables/quotations.tsv','sources.tsv')); R,L=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); K={s['source_id']:s for s in S}
H={n:(O/'data'/(n+'.txt')).read_text(encoding='utf-8').split('\n') for n in ('u5780205r','u5780206r')}
flat=lambda x:x.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"'); one=lambda x:re.sub(r'\s+',' ',x).strip()
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
NO_VALUE=('UCH3CJTM','UBAY3TMP')
def look(sheet,line):
    """the line of the data sheet that belongs to a line in the ad, and if it says the same"""
    key=re.match(r'[A-Z0-9_]+',line)[0]; L=[c for c in H[sheet] if c.startswith(key)]
    if key in NO_VALUE: return (one(L[0]),'the name') if L else ('none','no')
    v=one(re.sub(r'^[A-Z0-9_]+\s*=?\s*','',line).split(' / ')[0]).strip("' "); hit=[c for c in L if v in one(c)]
    return (one(hit[0]),'yes') if hit else (one(L[0]) if L and key!='HISTORY' else 'none','no')
if len(A)!=16 or len({r['in_the_ad'] for r in A})!=16: bad('not 16 lines')
for r in A:
    a,b=look('u5780205r',r['in_the_ad']),look('u5780206r',r['in_the_ad'])
    if a!=(r['in_the_file_of_this_photo'],r['the_same']): bad(f"this photo: {r['in_the_ad'][:30]} {a}")
    if b!=(r['in_the_file_of_the_next_photo'],r['the_same_there']): bad(f"the next photo: {r['in_the_ad'][:30]} {b}")
n,c=sum(r['the_same']!='no' for r in A),sum(r['the_same_there']!='no' for r in A)
need(f'{n} of 16 lines are the same, two of them only by their name'); need(f'Only {c} of the 16 lines are the same there.')
if sum(r['the_same']=='the name' for r in A)!=2 or [re.match('[A-Z]+',r['in_the_ad'])[0] for r in A if r['the_same']=='no']!=['FLATCORR','GRAPHTAB']: bad('which lines differ')
T=lambda s,k:next((x for x in H[s] if x.startswith(k)),'')
for s,w in (('u5780205r',('19:03:13',)),('u5780206r',('19:11:13',))):
    for k,v in (('TELESCOP',"'HST'"),('TARGNAME',"'NGC4151"),('ROOTNAME',"'"+s),('DATE-OBS',"'1999-02-20'"),('EXPTIME','3.000000000000E+02'),('TIME-OBS',w[0]),('DATE ',"'2009-08-25")):
        if v not in T(s,k): bad(f'{s}: {k} without {v}')
if [l for l in R.split('\n') if l.startswith('| `')]!=[f"| `{r['in_the_ad']}` | `{r['in_the_file_of_this_photo']}` | {r['the_same']} | {r['the_same_there']} |" for r in A]: bad('the table of the lines')
if len(G)!=7 or [l for l in R.split('\n') if l.startswith('| [')]!=[f"| [{g['ad']}]({g['address']}) | {g['on_youtube_since']} | {int(g['views_on_december_24_2026']):,} |" for g in G]: bad('the table of the ads')
if {g['on_youtube_since'] for g in G}!={'2026-08-03'}: bad('the day of the ads')
need(f"Together that's {sum(int(g['views_on_december_24_2026']) for g in G):,} views.")
if int((date(2022,11,30)-date(1999,2,20)).days/365.2425)!=23: bad('the years')
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,18)] or [(q['id'],q['source_id']) for q in Q]!=[('Q1','S12'),('Q2','S10'),('Q3','S12')]: bad('ids of the sources or quotations')
for q in Q: need('"'+q['words']+'"')
for w in ('# The code that runs over the hackers in seven ads of the political group that Anthropic funds is the data sheet of a Hubble photo of a galaxy, taken in 1999','On August 3, 2026 it put seven ads of 30 seconds on YouTube','that ask for export controls on advanced chips','From about second 19 to second 21 all seven show the same scene','"TO KEEP THE MOST ADVANCED AI AWAY FROM THEM"','One of the lines says "the HST graph table". HST is the Hubble Space Telescope.','number U5780205R, of the galaxy NGC 4151. Hubble took it on February 20, 1999, and it took 300 seconds.',"**It's a joke and not an accusation.**",'nobody was told anything false',"It doesn't say that China's hackers are no danger.","The ads are the group's own",'made by Anthropic, read the lines out of single pictures of the ads on December 24, 2026','the archive has [its own page on the photo](','made its file anew on August 25, 2009','eight minutes later','the "Eye of Sauron", for the evil eye','more than 23 years older than ChatGPT','[November 30, 2022](','Views can come from paid ads.','"PAID FOR BY PUBLIC FIRST ACTION"','Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.','No filing says whose money paid for the ads.','misspelled "Artificial Intelligence" in another ad'): need(w)
for w in ('**A slip in a picture, nothing more.**',"isn't known here. Hooded hackers","It doesn't say how large the danger is.","aren't the ones who ran the ads",'Nothing says that Anthropic made them, paid for them or saw them','that Claude could read','FLATCORR and GRAPHTAB',"That copy isn't on record here.","is NASA's estimate of 2011",'The photo behind the code is another one.','has the ads as unlisted','were read by Claude'): need(w,L)
for x in S:
    if '('+x['address']+')' not in R+L and x['source_id'] not in ('S9',): bad('source without a link: '+x['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',x['sha256_of_the_saved_file']): bad('hash of '+x['source_id'])
SISTER='../the_ad_about_ai_that_misspells_artificial_intelligence/'
for u in re.findall(r'\]\(([^)]+)\)',R+L):
    if u.startswith('http'):
        if u not in {x['address'] for x in S}: bad('address '+u)
    elif u not in ('CARD.png',SISTER) and not (O/u).exists(): bad('no file '+u)
if '--papers' in sys.argv:
    P=Path(sys.argv[sys.argv.index('--papers')+1]); by={hashlib.sha256(p.read_bytes()).hexdigest():p for p in P.rglob('*') if p.is_file()}; norm=lambda t:re.sub(r'\s+','',flat(t)); m=0
    def raw(i):
        p=by.get(K[i]['sha256_of_the_saved_file'])
        if not p: bad('no copy of '+i); return b''
        return p.read_bytes()
    text=lambda i:norm(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style|sup)\b.*?</\1>','',raw(i).decode('utf-8','replace')))))
    for q in Q:
        if norm(q['words']) in text(q['source_id']): m+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    for i,s in (('S8','u5780205r'),('S9','u5780206r')):
        b=raw(i); C=[b[k:k+80].decode('ascii','replace').rstrip() for k in range(0,min(len(b),200000),80)]; C=C[:C.index('END')+1] if 'END' in C else []
        if C!=[x for x in H[s]][:len(C)] or [x for x in H[s][len(C):] if x] or not C: bad('the data sheet '+s+' is not the one in the file of the archive')
    for i,g in zip(range(1,8),G):
        y=raw(f'S{i}').decode('utf-8','replace')
        for w in ('"title":"'+g['ad']+'"','"publishDate":"'+g['on_youtube_since'],'"viewCount":"'+g['views_on_december_24_2026']+'"','"lengthSeconds":"30"','"author":"Public First Action"','"isUnlisted":true'):
            if w not in y: bad(f'the page of ad {i} does not have '+w)
    if norm('dubbed the "Eye of Sauron" by astronomers') not in text('S10'): bad('the nickname')
    if '$20million' not in text('S11') or 'another$20million' not in text('S12'): bad('the two gifts')
    if 'ReleasedonNovember30,2022' not in text('S13'): bad('the day of ChatGPT')
    if not raw('S14'): bad('no film')
    if raw('S16')[:2]!=b'\xff\xd8': bad('no picture of the photo')
    for w in ('Preview for U5780205R','Target Name: NGC4151','Observation Date: Feb 20 1999','Exp Time: 300.0'):
        if norm(w) not in text('S15'): bad('the page of the photo does not have '+w)
    print(m,'of',len(Q),'quotations found in the papers, both data sheets held against the archive\'s files')
print(f'{len(A)} lines, {n} the same in this photo, {c} in the next one, {len(G)} ads, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
