"""Counts the reports again and holds this page against its tables.  python3 -IB build/count.py --check
With your own copies of the printed forms and the talks in a folder: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,sys
from decimal import Decimal as D
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,T,A,C=(rows('tables/'+n+'.tsv') for n in ('quotations','the_reports','the_ai_lines','the_firms_clients')); S=rows('sources.tsv'); R,LI=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); Y=R+LI
G,M,W='Americans for Responsible Innovation','Meta Platforms, Inc.','Amazon Web Services'; TWO={'Rick Dearborn','Zach Ostro'}; FIVE=[('2025','2'),('2025','3'),('2025','4'),('2026','1'),('2026','2')]; REG='https://lda.gov/filings/public/filing/2396520b-8d76-4392-af15-54b3653714f4/print/'
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
ppl=lambda r,k='lobbyists':set(r[k].split(', '))
try:
    J={r['id']:r for r in T}
    if len(T)!=24 or len(J)!=24 or len({r['address'] for r in T})!=24: bad('24 reports')
    m=[r for r in T if r['firm'].startswith('Mindset')]; k=[r for r in T if r['firm'].startswith('Kountoupes')]
    if (len(m),len(k))!=(18,6): bad('reports of each firm')
    for c in (G,M,W):
        z=[r for r in m if r['client']==c]
        if [(r['year'],r['quarter']) for r in z]!=FIVE+[('2026','3')]: bad('the quarters of '+c)
        for r in z[:5]:
            if not TWO<=ppl(r) or (c==G and ppl(r)!=TWO): bad('the two names on '+r['id'])
            if D(r['dollars'])!=(80000 if c==G else 50000): bad('the dollars of '+r['id'])
            a=[x for x in A if x['id']==r['id']]; words={G:Q[3]['words'],M:Q[4]['words'],W:Q[5]['words']}[c]
            if r['ai_is_named']!='yes' or not any(TWO<=ppl(x,'lobbyists_under_it') and words in x['line_16_whole'] for x in a): bad('the words on AI of '+r['id'])
            if R.count(']('+r['address']+')')<1: bad('no link to '+r['id'])
        l=z[5]
        if (c==G)!=(l['no_activity']=='yes' and l['lobbyists']=='none' and D(l['dollars'])==0) or (c!=G and not TWO<=ppl(l)): bad('the third quarter of 2026 of '+c)
    if sum(D(r['dollars']) for r in m if r['client']==G)!=400000: bad('$400,000')
    g=[r for r in k if r['client'].startswith('Google')]
    if [(r['year'],r['quarter']) for r in g]!=[('2025','4'),('2026','1'),('2026','2'),('2026','3')] or any('David Peluso' not in ppl(r) or r['ai_is_named']!='no' for r in g): bad('Google')
    o=[r for r in k if (r['year'],r['quarter'])==('2026','3')]
    if len(o)!=3 or any('David Peluso' not in ppl(r) or not r['signed'].startswith('2026-10-15 12:') for r in o): bad('October 15')
    for r in o: need(f"]({r['address']}) | {' '.join(r['signed'].split(' ')[1:])} | {r['lobbyists'].replace('David Peluso','**David Peluso**')} |")
    for x in A:
        if x['id'] not in J or J[x['id']]['ai_is_named']!='yes' or not ppl(x,'lobbyists_under_it')<=ppl(J[x['id']]) or 'artificial intelligence' not in x['line_16_whole'].lower(): bad('AI line '+x['id'])
    if {x['id'] for x in A}!={r['id'] for r in T if r['ai_is_named']=='yes'}: bad('the lines on AI')
    b=[c for c in C if c['dearborn_and_ostro_both']=='yes']; a=[c for c in C if c['both_under_a_line_on_ai']=='yes']; n=[c['client_of_mindset_advocacy_second_quarter_2026'] for c in a]
    if len(C)!=110 or len({c['client_of_mindset_advocacy_second_quarter_2026'] for c in C})!=110 or any(c['dearborn_and_ostro_both']!='yes' or c['ai_is_named']!='yes' for c in a) or n!=['AMAZON WEB SERVICES','AMERICANS FOR RESPONSIBLE INNOVATION','COHESITY INC.','META PLATFORMS, INC.','VERIZON COMMUNICATIONS INC']: bad("the firm's clients")
    need(f"Mindset Advocacy reported for {len(C)} clients in the second quarter of 2026. Dearborn and Ostro stand together on the reports for {len(b)} of them, and under a line on AI for five: Carson's group, Meta, Amazon Web Services, Verizon and Cohesity.")
    for r in [*T]:
        if not re.fullmatch('[0-9a-f]{64}',r['sha256_of_the_saved_form']) or not re.fullmatch(r'https://lda\.gov/filings/public/filing/'+r['id']+r'-[0-9a-f-]{27}/print/',r['address']): bad('address or hash of '+r['id'])
except Exception as e: bad('the tables: '+repr(e)[:80])
if [(q['id'],q['source_id']) for q in Q]!=[(f'Q{i+1}',x) for i,x in enumerate('S1 S2 S3 06cab230 ab1582f9 aa1661a0 06cab230 06cab230'.split())] or [s['source_id'] for s in S]!=['S1','S2','S3']: bad('ids of the quotations or sources')
for q in Q:
    if q['words'] not in R: bad(q['id']+' does not stand on the page')
for w in ("# Brad Carson's lobbying group hired two lobbyists who worked for Meta and for Amazon in the same months. Another one of its lobbyists works for Google\n","He is president of a lobbying group, Americans for Responsible Innovation.","**It does not show that Google, Meta or Amazon pays Carson's group. No form says so, and Carson says that it takes no money from the tech sector.**","Claude, which is made by Anthropic, read the forms and wrote this page. Anthropic is a client of one of the two firms on it.","with effect from [April 2, 2025]("+REG+").","On its reports for the group stand two lobbyists, Rick Dearborn and Zach Ostro, and nobody else.","Dearborn and Ostro stand on all 15 of them.","other lobbyists of the firm stand, too.","For Carson's group it reported [no activity](","**AI is on all 15 reports, and both names stand under it.**","$80,000 a quarter from Carson's group, together $400,000. $50,000 a quarter each from Meta and from Amazon Web Services.","So one comes from the Republican side and one from the Democratic side.","Peluso stands on all four reports for Google,","AI doesn't stand on them.","A firm signs its reports one after the other, so the hours show nothing but that.","**It's legal and usual.**","**The group pays the firm, and not the other way round.**","He added that some people who give to it work for AI companies, and that it takes no money from companies.","**Carson spoke of who pays a group.**","**It's in the open.**","**Who asks gets an answer.**"): need(w)
for w in ("**That Google, Meta or Amazon pays Carson's group.** No form says so.",'**What the lobbyists said, and for whom.**','**That one client knew of the other,**','**Why the firm had no activity for the group in the third quarter of 2026.**','**That the group chose the two by name.**','**Whether other groups do the same.**','**Every word by ear.** A machine wrote the texts of the two talks.','**Anything against the lobbyists.**'): need(w,LI)
for s in S:
    if '('+s['address']+')' not in Y: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
OK={s['address'] for s in S}|{r['address'] for r in T}|{REG,'https://github.com/kevinnbass/anthropic-outside-lobbying-firms/tree/main/the_same_three_lobbyists'}
for u in re.findall(r'\]\(([^)\s]+)\)',Y):
    if u.startswith('http'):
        if u not in OK: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
norm=lambda t:re.sub(r'[\s\u200b]+','',t.replace('\u2019',"'").replace('\u201c','"').replace('\u201d','"')).lower()
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; Z={}; plain=lambda t:html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',t))); n=0
    for i,h in [(s['source_id'],s['sha256_of_the_saved_file']) for s in S]+[(r['id'],r['sha256_of_the_saved_form']) for r in T]:
        p=have.get(h)
        if not p: bad('no copy of '+i); continue
        t=p.read_text(encoding='utf-8',errors='replace')
        Z[i]=norm(' '.join(re.sub(r'^([A-Z]: |\[Speaker \d+\] )','',l.split('\t')[-1].strip('"').replace('""','"')) for l in t.split('\n')) if p.suffix=='.tsv' else plain(t))
        if i in ('S1','S2','S3'): continue
        r=J[i]; y=re.sub(r'\s+',' ',plain(t).replace('\u200b',' ')); q=re.findall(r'Q(\d) \([^)]*\) <input type="checkbox" disabled checked>',t); f=set()
        for b in t.split('Covered Official Position')[1:]:
            for x in re.findall(r'(?s)<tr>(.*?)</tr>',b.split('19. Interest')[0]):
                c=[html.unescape(re.sub(r'<[^>]+>','',v)).replace('\u200b','').strip() for v in re.findall(r'(?s)<td[^>]*>(.*?)</td>',x)]
                if len(c)==5 and c[0]: f.add(c[0]+' '+c[1])
        d=re.search(r'\$5,000 or more \$ ([\d,]+\.\d\d)',y); g=re.search(r'Date (\d+)/(\d+)/(\d{4}) (\d+:\d\d):\d\d ([AP]M)',y)
        if q!=[r['quarter']] or f'8. Year {r["year"]} ' not in y or r['client'] not in y or norm(r['firm']) not in Z[i] or (f or {'none'})!=ppl(r) or D((d[1] if d else '0').replace(',',''))!=D(r['dollars']) or f'{g[3]}-{int(g[1]):02d}-{int(g[2]):02d} {g[4]} {g[5]}'!=r['signed'] or ('artificialintelligence' in Z[i])!=(r['ai_is_named']=='yes'): bad('the form differs: '+i)
        else: n+=1
        for x in A:
            if x['id']==i and norm(x['line_16_whole']) not in Z[i]: bad('the line on AI is not in the form '+i)
    print(n,'of 24 reports as in the forms'); c=0
    for q in Q:
        if norm(q['words']) in Z.get(q['source_id'],''): c+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    print(c,'of',len(Q),'quotations found in the papers')
    for i,w in (('S2',"some people who gave give to us actually even work for the labs today"),('S2',"We don't take any kind of corporate contributions"),('S3','on the request of the official at the time of the lobbying contact')):
        if norm(w) not in Z.get(i,''): bad(i+' does not have '+w)
print(len(T),'reports,',len(A),'lines on AI,',len(C),'clients of the firm,',len(Q),'quotations')
for f in F[:40]: print('FAULT',f)
print('count: '+('FAIL' if F else 'PASS')); sys.exit(bool(F))
