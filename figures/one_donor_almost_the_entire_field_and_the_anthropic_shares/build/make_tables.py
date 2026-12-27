"""Makes the tables of this page out of the saved papers.
python3 -IB build/make_tables.py PAPERS_FOLDER [--write TABLES_FOLDER]   prints how many rows each has"""
import html,json,re,sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
FIX=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"','\u00a0':' ','\u200b':''})
flat=lambda s:re.sub(r'\s+',' ',s.translate(FIX)).strip()
read=lambda p:p.read_text(encoding='utf-8')
def lines(p):
    """the pieces of text of a page, one after the other"""
    t=html.unescape(re.sub(r'<[^>]+>','\n',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',read(p))))
    return [flat(x) for x in t.split('\n') if x.strip()]
def rows(p):
    L=[x.split('\t') for x in read(p).rstrip('\n').split('\n')]
    return [dict(zip(L[0],x)) for x in L[1:]]
def has(t,w):
    if w not in flat(t): raise ValueError('not in the paper: '+w[:80])
    return w
FEED='https://bsky.app/profile/moskov.goodventures.org/post/'
# the post, the sentence on the card, the words in yellow
POSTS=[('3miawblqk7224','Our Anthropic shares are entirely in our foundation - no personal benefit.','Our Anthropic shares are entirely in our foundation'),
('3mjy5mbajis2c','A very large portion of all AI safety dollars come from my foundation specifically and we also do substantial other work.','A very large portion of all AI safety dollars come from my foundation'),
('3mv3y55klo22s',"Generally, we support almost the entire field, so if you hear someone on a podcast who isn't from industry or govt, they are probably related to one of these nonprofits.",'we support almost the entire field')]
# two more posts, on the foundation
FOUNDATION=[('3mjaq5x2pws2e','The foundation is invested in Anthropic as well.'),('3mtygcpxluc2b','This is Good Ventures rather than new funders but it also reflects the fact that GV is itself a beneficiary of that wave (via Anthropic and a number of other investments).')]
# group, its name on the fund's list, only grants whose purpose begins so
GROUPS=[('Machine Intelligence Research Institute (MIRI)','Machine Intelligence Research Institute',''),('Center for AI Safety','Center for AI Safety',''),
('Center for Human-Compatible AI, Berkeley','University of California, Berkeley','Center for Human-Compatible'),('Future of Life Institute','Future of Life Institute','')]
SIGNED=[('Machine Intelligence Research Institute (MIRI)','Nate Soares','President, Machine Intelligence Research Institute'),('Machine Intelligence Research Institute (MIRI)','Malo Bourgon','CEO, Machine Intelligence Research Institute'),
('Center for AI Safety','Dan Hendrycks','Executive Director, Center for AI Safety'),
('Center for Human-Compatible AI, Berkeley','Stuart Russell','Professor of Computer Science, UC Berkeley; Director, Center for Human-Compatible AI'),('Center for Human-Compatible AI, Berkeley','Mark Nitzberg','Executive Director, Center for Human-Compatible AI, UC Berkeley'),
('Future of Life Institute','Max Tegmark','Professor of Physics, MIT; Founder and Chair, Future of Life Institute'),('Future of Life Institute','Anthony Aguirre','President and CEO, Future of Life Institute; Professor of Physics, UCSC')]
def tables(P):
    P=Path(P); T={}
    # ---- the three posts, day and hour in Chicago
    feed={x['uri'].split('/')[-1]:(x['record']['createdAt'],x['record']['text']) for x in json.loads(read(P/'bsky_moskovitz_five.json'))['posts']}
    t=read(P/'bsky_20260330_stake.txt'); m=re.search(r'\[(\S+) UTC  (\S+)\]\n(.*)',t,re.S); feed[m[2].split('/')[-1]]=(m[1],m[3])
    R=[]
    for k,w,y in POSTS:
        d=datetime.fromisoformat(feed[k][0].replace('Z','+00:00')).astimezone(ZoneInfo('America/Chicago')); has(feed[k][1],w)
        if y not in w: raise ValueError('the yellow words')
        R.append((d.strftime('%Y-%m-%d'),d.strftime('%H:%M'),FEED+k,w,y))
    T['the_three_posts.tsv']=(['day','central_time','address','sentence_on_the_card','in_yellow'],R)
    # ---- the foundation, two more posts
    four={x['uri'].split('/')[-1]:(x['record']['createdAt'],x['record']['text']) for x in json.loads(read(P/'bsky_moskovitz_four_more.json'))['posts']}; R=[]
    for k,w in FOUNDATION:
        d=datetime.fromisoformat(four[k][0].replace('Z','+00:00')).astimezone(ZoneInfo('America/Chicago')); R.append((d.strftime('%Y-%m-%d'),d.strftime('%H:%M'),FEED+k,has(four[k][1],w)))
    T['the_foundation.tsv']=(['day','central_time','address','sentence'],R)
    # ---- the AI list, a square for each recipient
    A=rows(P/'ai_grants.tsv'); s={}
    for r in A: s[r['grantee']]=s.get(r['grantee'],0)+int(r['amount_usd'])
    o=sorted(s.items(),key=lambda x:-x[1]); N=rows(P/'all_names.tsv')
    if sorted((r['grantee'],int(r['usd'])) for r in N)!=sorted(o): raise ValueError('the list of names')
    mark={'Machine Intelligence Research Institute':'MIRI','Center for AI Safety':'Center for AI Safety','Future of Life Institute':'Future of Life Institute','University of California, Berkeley':'University of California, Berkeley','':'no name on the list: the winners of a contest'}
    T['the_list_square_by_square.tsv']=(['place','dollars','recipient_if_this_page_names_it'],[(r['place'],r['usd'],mark.get(r['grantee'],'-')) for r in N])
    # ---- the grants one by one, out of the whole list; is each on the AI list, too?
    F=rows(P/'funder_list.tsv'); ai={r['record_id']:r for r in A}; G=[]; S=[]
    for g,n,b in GROUPS:
        L=sorted((r for r in F if r['recipient']==n and r['purpose'].startswith(b)),key=lambda r:r['date'])
        for r in L:
            i=r['row_key'].split(':')[1]
            if i in ai and (ai[i]['amount_usd'],ai[i]['award_date_utc'])!=(r['dollars'],r['date']): raise ValueError('two lists differ: '+i)
            G.append((g,r['date'],r['purpose'],r['dollars'],'yes' if i in ai else 'no',r['address']))
        S.append((g,str(len(L)),str(sum(int(r['dollars']) for r in L)),L[0]['date'],L[-1]['date']))
    T['the_grants_one_by_one.tsv']=(['group','day','purpose','dollars','on_the_ai_list','address'],G)
    T['the_sums.tsv']=(['group','grants','dollars','first','last'],S)
    # ---- who signed, as printed
    L=lines(P/'misanthropicstatement_fetched.html')
    for g,n,w in SIGNED:
        if L[L.index(n)+1]!=w: raise ValueError('the line of '+n)
    T['who_signed.tsv']=(['group','name','line_on_the_page_of_the_statement'],SIGNED)
    # ---- the three voices of the card
    film=read(P/'tegmark_film_words.txt'); has(film,'neutering it with massive amount of philanthropy money'); hx=read(P/'x_hendrycks_rows.tsv'); ka=read(P/'karnofsky_20251030_transcript.tsv')
    T['what_they_say.tsv']=(['day','who','where','words_on_the_card'],[
      ('2026-11-28','Max Tegmark','Pod Save America','neutering it with ... philanthropy money'),
      ('2026-11-18','Dan Hendrycks','X',has(hx,'unable to sign without risking relationships or future funding')),
      ('2025-10-30','Holden Karnofsky','80,000 Hours Podcast',has(ka,"a real and perceived conflict of interest, which I think is going away with time as I'm not there now."))])
    return T
if __name__=='__main__':
    T=tables(sys.argv[1])
    for n,(H,R) in T.items():
        print(n,len(R))
        for r in R[:20]: print('   ',[c[:110] for c in r])
        if '--write' in sys.argv: (Path(sys.argv[sys.argv.index('--write')+1])/n).write_text('\n'.join('\t'.join(r) for r in [H]+[list(r) for r in R])+'\n',encoding='utf-8')
