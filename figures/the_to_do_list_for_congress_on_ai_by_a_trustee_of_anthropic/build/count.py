"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources: python3 -IB build/count.py --papers FOLDER      With copies of the pieces, too: ... --pieces FOLDER"""
import hashlib,html,json,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,K,L,I,Z=(rows('tables/'+n+'.tsv') for n in ('quotations','who_asks_for_what','where_the_seat_is_told','the_ten_points','the_pieces')); S=rows('sources.tsv'); A={s['source_id']:s for s in S}; R,LI=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); X=R+LI
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
def table(start,want):
    G=R.split('\n'); i=next((k for k,l in enumerate(G) if l.startswith(start)),-9)
    if G[i+2:i+3+len(want)]!=want+['']: bad('the table '+start)
ad=lambda i:A[i]['address'] if i in A else '?'
table('| What | Richard',[f"| {k['what']} | {k['fontaine_2026_11_06']} | {k['amodei']} |" for k in K]); table('| Where | Day',[f"| [{l['where']}]({ad(l['source_id'])}) | {l['day']} | {l['about']} | {l['the_seat']} |" for l in L])
if [k['source_ids'] for k in K]!=['S1 S9 S11','S1 S10 S11'] or [(l['source_id'],l['day'],l['the_seat']) for l in L]!=[('S1','2026-11-06','no, one click away'),('S4','2025-11-05','yes, in the box'),('S5','2025-06-26','yes, in the box'),('S12','2012-11-27','yes, in the box'),('S15','2020-01-28','yes, in the box'),('S6','read December 22, 2026','yes')]: bad('the small tables')
if [i['point'] for i in I]!=[str(k) for k in range(1,11)] or I[9]['headline']!='Take on AI safety and innovation.': bad('the ten points')
if any(z[k] not in('yes','no') for z in Z for k in('with_fontaine','the_word_anthropic','the_trust','the_donation')) or len({z['address'] for z in Z})!=len(Z) or any(not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_page']) or not re.fullmatch('[0-9a-f]{64}|-',z['sha256_of_the_pdf']) or not re.fullmatch(r'202[56]-\d\d-\d\d',z['day']) or not z['address'].startswith('https://www.cnas.org/') or not z['title'] or z['kind'] not in z['address'] for z in Z): bad('a cell in the_pieces.tsv')
y=lambda k:sum(z[k]=='yes' for z in Z); pdf=sum(z['sha256_of_the_pdf']!='-' for z in Z)
if (min(z['day'] for z in Z),max(z['day'] for z in Z))!=('2025-04-01','2026-12-18') if Z else True: bad('first and last day of the pieces')
if sorted(z['address'] for z in Z if z['the_trust']=='yes')!=sorted((ad('S4'),ad('S5'))) or y('the_donation') or [z['the_word_anthropic'] for z in Z if z['address']==ad('S1')]!=['no'] or any(z['the_trust']=='yes' and z['the_word_anthropic']!='yes' for z in Z): bad('where the trust stands')
ins=[z for z in Z if z['with_fontaine']=='yes' and z['kind'].endswith('cnas-insights')]; rep=[z for z in Z if z['with_fontaine']=='yes' and z['kind'].endswith('/reports')]
if len(ins)!=7 or any(z['the_trust']=='yes' for z in ins) or ad('S1') not in {z['address'] for z in ins} or len(rep)!=2 or any(z['the_trust']!='yes' for z in rep): bad('his short pieces and his reports')
if [z['day'] for z in Z if z['address']==ad('S14')]!=['2026-08-07']: bad('the day of the podcast')
for i in('S1','S4','S5','S14'):
    if [z['sha256_of_the_page'] for z in Z if z['address']==ad(i)]!=[A[i]['sha256_of_the_saved_file'] if i in A else '']: bad('the page of '+i+' in the pieces')
need(f"{len(Z):,} pieces that the center put online from April 1, 2025 to December 18, 2026 were searched, each page and {pdf} PDFs. The trust stands in two of them, his two reports of these months. {y('the_word_anthropic')} have the word Anthropic. The donation of $450,000 stands in none."); need(f'[all {len(Z):,} pieces that were searched](tables/the_pieces.tsv)'); need(f'Of {len(Z):,} pieces only the pages and {pdf} PDFs were searched',LI)
if [(q['id'],q['source_id']) for q in Q]!=[(f'Q{i+1}',x) for i,x in enumerate('S1 S1 S2 S2 S2 S4 S8 S2 S2 S1 S9 S10 S11 S11 S13 S14'.split())] or [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,16)]: bad('ids of the quotations or sources')
for q in Q:
    if q['id'] not in('Q10','Q11','Q12','Q13','Q14') and q['words'] not in X: bad(q['id']+' does not stand on the page')
norm=lambda t:re.sub(r'[\s-]+','',t.replace('\\n',' ').replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"').replace('\u200b','').replace('\u2011','-').replace('\u2014','').replace('\u2026','...')).lower()
W={q['source_id']:'' for q in Q}
for q in Q: W[q['source_id']]+=norm(q['words'])+'|'
for k in K:
    for c in re.findall(r'"([^"]+)"',k['fontaine_2026_11_06']):
        if norm(c) not in W.get('S1',''): bad('not in a quotation of Fontaine: '+c)
    for c in re.findall(r'"([^"]+)"',k['amodei']):
        if not any(norm(c) in W.get(i,'') for i in k['source_ids'].split()[1:]): bad('not in a quotation of Amodei: '+c)
for w in ("# The head of a think tank gets $400,000 a year as a trustee of Anthropic. He told Congress what to do about AI, and the page doesn't name Anthropic\n",'Since April 2025 he\'s also one of the trustees of Anthropic','On November 6, 2026, three days after the midterms, he published','with ten points. The tenth is on AI:',"The word Anthropic isn't on the page.",'Claude, which is made by Anthropic, searched the pieces and wrote this page.','of November 18, 2026, page 254)','(page 255)\n','Both sums were public eleven days before the list.','filed on October 26, 2026.','his name is a link, and it leads to',"It's one click.",'The website fills it from the biography. It stands even under the report of November 2012, twelve years before he became a trustee.','He has seven of them since April 2025, and none has the box.','On August 7, 2026, in the month of Anthropic\'s donation, the center had two people of JPMorganChase on',f'Of the {len(Z):,} pieces this is the only one with the words "is a financial supporter of CNAS".','The seat was a subject before. In 2025 a newsletter of Politico faulted another writer of the center','AI is one point of ten, and the list names no company and no bill.','In October 2023, a year and a half before he became a trustee, the center already asked for more money and more checks against chip smuggling','Anthropic announced the seat itself, on [June 7, 2025]'): need(w)
for w in ('No paper says that Anthropic asked for it, saw it or had a say in it.','The donation is of August 2026.','**That anybody hid it.**','on the About page of his newsletter',"Nobody did. The site puts the box under reports by itself, even under one from",'a year of teaching English in Japan, and not the seat','The trust pays the trustees, and Anthropic pays the trust','not a sum that he has received so far','have many supporters, in both parties',"The list is an article on the center's site",'so the search begins on April 1.','Nobody was asked.**','What was said in films and podcasts','On the podcast the guests came from the company that gives.','the list with August 2026 wasn\'t out on December 22, 2026.','The search looks for the words'): need(w,LI)
for s in S:
    if s['source_id'] not in('S9','S10','S11','S4','S5') and '('+s['address']+')' not in X: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for u in re.findall(r'\]\(([^)\s]+)\)',X):
    if u.startswith('http'):
        if u not in {s['address'] for s in S}: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
def plain(p):
    if p.suffix=='.pdf': return subprocess.run(['pdftotext',str(p),'-'],capture_output=True,text=True).stdout
    return html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',p.read_text(encoding='utf-8',errors='replace'))))
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; M={}
    def text(i):
        if i not in M:
            p=have.get(A[i]['sha256_of_the_saved_file']) if i in A else None
            if not p: bad('no copy of '+i)
            x=p.read_text(encoding='utf-8',errors='replace') if p else ''; M[i]=norm(plain(p))+norm(html.unescape(re.sub(r'<[^>]+>','',x)))+norm(html.unescape(x)) if p else ''
        return M[i]
    n=0
    for q in Q:
        if norm(q['words']) in text(q['source_id']): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    print(n,'of',len(Q),'quotations found in the papers')
    if 'anthropic' in text('S1'): bad('Anthropic on the list for Congress')
    if 'href="https://www.cnas.org/people/richardfontaine"' not in text('S1'): bad('the link to the biography')
    for i in I:
        if norm('<li><strong>'+i['headline']) not in text('S1'): bad('point '+i['point'])
    for i,w in (('S1','November 06, 2026'),('S2','Richard Fontaine has served as a Trustee since April 2025'),('S3','annual cash compensation of $400,000'),('S3','we made a $450,000 charitable donation to CNAS'),('S4','spent a year teaching English in Japan'),('S5',"a member of Anthropic's Long-Term Benefit Trust"),('S12','November 27, 2012'),('S15','January 28, 2020'),('S15','An independent assessment for Congress as mandated by'),('S15',"He serves concurrently as a member of Anthropic's Long-Term Benefit"),('S12',"He serves concurrently as a member of Anthropic's Long-Term Benefit Trust"),('S13','POLITICO newsletter'),('S6',"He serves concurrently as a member of Anthropic's Long-Term Benefit Trust"),('S7','Long-Term Benefit Trust today announced the appointment of Richard Fontaine')):
        if norm(w) not in text(i): bad(i+' does not have '+w)
if '--pieces' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--pieces')+1]).rglob('*') if p.is_file()}; n=0; line=[]
    for z in Z:
        t=''
        for k in('sha256_of_the_page','sha256_of_the_pdf'):
            if z[k]=='-': continue
            if z[k] not in have: bad('no copy of a piece: '+z['address'][-60:]); continue
            t+=' '+plain(have[z[k]])
        t=re.sub(r'\s+',' ',t.replace('\u2019',"'")); n+=1; line+=[z['address']]*('is a financial supporter of CNAS' in t)
        got=[bool(re.search(r'\bAnthropic\b',t)),bool(re.search(r'Long-Term Benefit Trust|trustee of Anthropic|Anthropic trustee',t)),any('Anthropic' in t[max(0,m.start()-400):m.end()+400] for m in re.finditer(r'450,000',t))]
        if got!=[z[k]=='yes' for k in('the_word_anthropic','the_trust','the_donation')]: bad('the words of '+z['address'][-60:])
    if line!=[ad('S14')]: bad('the line for a supporter')
    print(n,'pieces read again')
print(len(Z),'pieces,',len(Q),'quotations,',len(S),'sources')
for f in F[:40]: print('FAULT',f)
print('count: '+('FAIL' if F else 'PASS')); sys.exit(bool(F))
