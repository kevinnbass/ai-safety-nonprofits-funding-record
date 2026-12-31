"""Holds this page against its tables.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,B,S=(rows(n) for n in ('tables/quotations.tsv','tables/the_screen.tsv','sources.tsv')); R,L=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); A=R+L; K={s['source_id']:s for s in S}; V={q['id']:q for q in Q}
flat=lambda x:x.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
WRONG,RIGHT='Artificial Intellegence','Artificial Intelligence'; FULL=WRONG+' is changing Central Illinois .'
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,7)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,6)]: bad('ids of the sources or quotations')
if [q['source_id'] for q in Q]!=['S3','S3','S5','S6','S6']: bad('a quotation from another source')
for q in Q: need('"'+q['words']+'"')
want=[('0.0','nothing'),('0.2',WRONG),('0.5',WRONG+' is changing')]+[(s,FULL) for s in ('1.3','1.8','2.5','2.8')]+[('3.2',FULL+', fading out'),('3.6','nothing')]
if [(b['second'],b['on_the_screen']) for b in B]!=want: bad('the seconds on the screen')
if [l for l in R.split('\n') if re.match(r'\| \d',l)]!=[f"| {b['second']} | {b['picture']} | {b['on_the_screen']} |" for b in B]: bad('the table of the screen')
for w in ('# The political group that Anthropic funds misspelled "Artificial Intelligence" in its own ad about AI. Anthropic writes that the group "educates the public about AI"','On March 5, 2026 it put an ad of 30 seconds on','"Budzinski Fights for Central IL". The ad is about AI and jobs.','The first thing it says on the screen is "'+FULL+'"','That stands there for about three seconds, in big letters.',"**It's a typo, and nothing here says that it's more than that.**",'has nothing to do with the typo as far as anybody knows.','Claude, which is made by Anthropic, found the typo on December 24, 2026','The right spelling is "'+RIGHT+'".','the ad was still up with the typo, and YouTube counted 938,657 views.','Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.','No filing says whose money paid for the ad.'): need(w)
for w in ('**A typo.** Nothing here says that it was on purpose, that nobody saw it, or that the group can\'t spell.',"Nothing here says if the typo was on TV, too.","isn't known here. Nothing says that Anthropic made it, paid for it or saw it before it came out.",'were read by Claude from single pictures of the film, and rounded','means December 24, 2026','at seconds 1, 2 and 3','the same on November 27 and on December 24, 2026','Views can come from paid ads','**Unlisted.** YouTube has the ad as unlisted.','is about AI systems and not about ads'): need(w,L)
for x in S:
    if '('+x['address']+')' not in A: bad('source without a link: '+x['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',x['sha256_of_the_saved_file']): bad('hash of '+x['source_id'])
for u in re.findall(r'\]\(([^)]+)\)',A):
    if u.startswith('http'):
        if u not in {x['address'] for x in S}: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
body='\n'.join(l for l in A.split('\n') if not l.startswith('![')); own=[q['words'] for q in Q]
for w in sorted(own,key=len,reverse=True): body=body.replace('"'+w+'"','')
for x in re.findall(r'"([^"\n]+)"',body):
    if not any(x.strip('., ') in w for w in own+[FULL,RIGHT,'Budzinski Fights for Central IL','Still up']): bad('words that are in no table: '+x[:80])
if '--papers' in sys.argv:
    P=Path(sys.argv[sys.argv.index('--papers')+1]); by={hashlib.sha256(p.read_bytes()).hexdigest():p for p in P.rglob('*') if p.is_file()}; norm=lambda t:re.sub(r'\s+','',flat(t)); n=0
    def raw(i):
        p=by.get(K[i]['sha256_of_the_saved_file'])
        if not p: bad('no copy of '+i); return ''
        return p.read_bytes().decode('utf-8','replace')
    text=lambda i:norm(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style|sup)\b.*?</\1>','',raw(i)))))
    for q in Q:
        if norm(q['words']) in text(q['source_id']): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    print(n,'of',len(Q),'quotations found in the papers')
    y=raw('S2')
    for w in ('"title":"Budzinski Fights for Central IL"','"publishDate":"2026-03-05','"viewCount":"938657"','"lengthSeconds":"30"','"author":"Public First Action"','"isUnlisted":true'):
        if w not in y: bad('the page of the ad does not have '+w)
    if not raw('S1'): bad('no film')
    if '$20million' not in text('S4') or 'another$20million' not in text('S3'): bad('the two gifts')
print(f'{len(B)} pictures, {len(Q)} quotations, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
