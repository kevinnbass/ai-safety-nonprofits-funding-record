"""Adds up the page again out of its own table of gifts.  python3 -IB build/count.py --check      With the state's files: python3 -IB build/count.py --papers FOLDER"""
import collections,hashlib,html,re,sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.dont_write_bytecode=True; O=Path(__file__).resolve().parent.parent; sys.path.insert(0,str(O/'build')); import lib
F=[]; bad=F.append
def rows(f):
    L=[l.split('\t') for l in (O/f).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(f+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
flat=lambda x:x.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"'); m=lambda v:f'{v:.2f}'; usd=lambda v:f'${float(v):,.2f}'
def tot(q): return round(sum(float(x['dollars']) for x in q),2)
def early(p): G=lib.read(p); E={b for _,b,_,_ in lib.EIGHT}; return len(G),sum(bool(lib.AN.search(g['employer'])) and g['to'] in E for g in G),sum(g['to'] in E for g in G)
def main():
    X,E,L,V,C,B,N4,Y,Q,S=[rows(f'tables/{n}.tsv') for n in ('the_gifts','the_eight','the_list','the_givers','the_crowd','the_others','the_four_negotiators','the_days','quotations')]+[rows('sources.tsv')]
    R,Z=((O/f).read_text(encoding='utf-8') for f in ('README.md','LIMITS.md')); A={s['source_id']:s for s in S}; names=[a for a,_ in lib.LIST]; who=[a for a,_,_,_ in lib.EIGHT]
    def need(w,t=R,k=1):
        if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
    M='January February March April May June July August September October November December'.split(); day=lambda d:'-' if d=='-' else f"{M[int(d[5:7])-1]} {int(d[8:])}, {d[:4]}"
    # the gifts
    if len({x['item'] for x in X})!=len(X)!=218 or tot(X)!=210000 or any(not re.fullmatch(r'2026-(08|09|10|11)-\d\d',x['day_in_the_record']) or (x['to'] in names)!=(x['on_the_list']=='yes') or not re.fullmatch(r'\d+\.\d\d',x['dollars']) for x in X): bad('the gifts')
    if {x['person'] for x in X}!={n for n,_,_ in lib.WHO}: bad('the 18 people')
    if any(lib.person(dict(first=x['name_as_filed'].rsplit(' ',1)[0],last=x['name_as_filed'].rsplit(' ',1)[1],employer=x['employer_as_filed'],state=x['state'],to=x['to']))!=x['person'] for x in X): bad('a name as filed does not fit the person')
    if any(x['state'].upper()=='MA' for x in X): bad('an address in Massachusetts')
    if any(not re.fullmatch(r'18[3-7]\d{5}',x['item']) or not re.fullmatch(r'10[3-5]\d{4}',x['report']) for x in X) or {x['to'] for x in X}!=set(names)|{'Carole Fiola','Maura Healey','Kim Driscoll','Democratic State Committee'}: bad('a number of the state, or to whom')
    # the eight
    if [(e['person'],e['role'],e['party']) for e in E]!=[(a,r,p) for a,_,r,p in lib.EIGHT]: bad('the eight')
    for e in E:
        q=[x for x in X if x['to']==e['person']]; f=(str(len(q)),m(tot(q)),min((x['day_in_the_record'] for x in q),default='-'),max((x['day_in_the_record'] for x in q),default='-'))
        if f!=(e['gifts'],e['dollars'],e['first'],e['last']): bad('sums of '+e['person'])
        need(f"| {e['person']} | {e['role']} | {e['party']} | {e['gifts']} | {usd(e['dollars']) if q else 'nothing'} | {day(e['first'])} | {day(e['last'])} |")
    q=[x for x in X if x['to'] in who]; need(f"Together it's {len(q)} gifts and {usd(tot(q))} from {len({x['person'] for x in q})} people.")
    if (len(q),tot(q),len({x['person'] for x in q}))!=(75,66205.4,16): bad('75 gifts to six of the eight')
    # the list
    K=[x for x in X if x['on_the_list']=='yes']; per=collections.defaultdict(list)
    for x in K: per[x['person']].append(x)
    if len(per)!=15 or tot(K)!=150000 or sorted(collections.Counter(tot(v) for v in per.values()).items())!=[(5000.0,5),(10000.0,5),(15000.0,5)] or any(len({x['to'] for x in v})!=len(v) for v in per.values()): bad('15 people and $150,000')
    six=[frozenset(x['to'] for x in v) for v in per.values() if len(v)==6]; el=[frozenset(x['to'] for x in v) for v in per.values() if len(v)==11]
    if (len(six),set(six),len(el),set(el),sum(len(v)==16 for v in per.values()))!=(4,{frozenset(names[:6])},2,{frozenset(names[:11])},9): bad('six, eleven and 16 names')
    odd=[n for n,v in per.items() if sorted(x['dollars'] for x in v)==['500.00']*2+['642.85']*4+['642.86']*10]
    if len(odd)!=3 or len({tuple(sorted((x['to'],x['dollars']) for x in per[n])) for n in odd})!=1 or [n for n,v in per.items() if {x['dollars'] for x in v}=={'312.50'}]!=['Kyle Fish']: bad('the odd sums')
    if [l['name'] for l in L]!=names: bad('the 16 names')
    for l in L:
        o=[x['dollars'] for x in per[odd[0]] if x['to']==l['name']] if odd else []
        if o!=[l['one_giver']] or m(tot([x for x in K if x['to']==l['name']]))!=l['all_givers']: bad('list: '+l['name'])
        need(f"| {l['name']} | {usd(l['one_giver'])} | {usd(l['all_givers'])} |")
    if round(sum(float(l['one_giver']) for l in L),2)!=10000 or round(sum(float(l['all_givers']) for l in L),2)!=150000: bad('the sums of the list')
    for v in V:
        q=[x for x in X if x['person']==v['person']]; k=[x for x in q if x['on_the_list']=='yes']; r=[x for x in q if x['on_the_list']=='no']
        if (str(len(k)),m(tot(k)),str(len(r)),m(tot(r)))!=(v['names_on_the_list'],v['dollars_on_the_list'],v['other_gifts'],v['other_dollars']): bad('giver '+v['person'])
    if len(V)!=18: bad('18 givers')
    od=[x for x in X if x['to']=="James O'Day"]
    if len(od)!=9 or sorted({x['employer_as_filed'] for x in od})!=['-','Letter Sent','Self Employed','Sent L'] or {x['person'] for x in od}!={n for n,v in per.items() if len(v)==16}: bad("O'Day")
    if any(not lib.AN.search(x['employer_as_filed']) for x in X if x['to']!="James O'Day"): bad('an employer that is not Anthropic')
    # who else, the others, the days
    if [(c['gifts'],c['names_reached']) for c in C]!=[(n,k) for n,_,_ in lib.CROWD for k in ('1','6')]: bad('the crowd')
    for c in C: need(f"| {c['gifts']} | {'at least one' if c['names_reached']=='1' else 'six or more'} | {int(c['people']):,} | {c['of_them_with_anthropic']} | {c['of_them_lobbying_by_their_own_words']} |")
    if C and ([c['people'] for c in C if c['names_reached']=='6'],C[-1]['of_them_with_anthropic'],C[3]['of_them_lobbying_by_their_own_words'],C[3]['most_names_reached_by_anybody_else'])!=(['15','123','17'],'14','70','14'): bad('the words on the crowd')
    if [b['company'] for b in B]!=['Anthropic']+[n for n,_ in lib.OTHERS] or [b['gifts_to_the_eight_since_july_30'] for b in B]!=['75','0','0','0','0']: bad('the other companies')
    for b in B: need(f"| {b['company']} | {b['gifts_to_the_eight_since_july_30']} | {b['gifts_in_the_state_since_july_30']} |")
    a=tot([x for x in X if x['to'] in ('Aaron Michlewitz','Barry Finegold','Michael Rodrigues','Carole Fiola')])
    if [(n['what'],n['dollars']) for n in N4]!=[('from people since July 30, 2026','427961.50'),('of it from people who list Anthropic',m(a))]: bad('the four negotiators')
    need(f"{usd(N4[0]['dollars'])} from people since July 30, 2026, of which {usd(N4[1]['dollars'])} came from people who list Anthropic."); 
    if [y['day'] for y in Y]!=['2026-06-26','2026-07-08','2026-07-24','2026-07-30','2026-08-12','2026-08-28','2026-09-14','2026-11-04','2026-11-16','2027-01-05']: bad('the days')
    for y in Y: need(f"| [{day(y['day'])}]({A[y['source_id']]['address']}) | {y['what']} |" if y['source_id'] in A else 'XX')
    # the words
    if [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,17)] or [q['source_id'] for q in Q]!='S20 S10 S11 S9 S9 S19 S19 S17 S19 S20 S16 S16 S12 S13 S19 S20'.split(): bad('ids of the quotations')
    for q in Q:
        if '"'+q['words'] not in R+Z: bad(q['id']+' is not on the page')
    for w in ('# Eight people decide on Massachusetts\' AI bill by January 5. People who list Anthropic as their employer gave to six of them, and 15 of them gave to one list with 16 names\n','so the last day is January 5, 2027','Those are the eight.','made by Anthropic','People who work at Anthropic are the givers here, and Anthropic is for this bill.',"**It's legal.**",'nobody who lists Anthropic stands with any of the eight','One of the givers gave $642.86 ten times, $642.85 four times and $500.00 twice.','it went to 14 lawmakers and two funds','One gave $312.50 to each of the 16','| $5,000.00 | 5 | four of them the first six of the table, one all 16 |','| $10,000.00 | 5 | two of them the first eleven, three all 16 |','| $15,000.00 | 5 | all 16 |','No document that we have says who wrote the list',"That it's one list is our reading of the sums.",'"Sent L", "Letter Sent" and "Self Employed"','may give only $200 to a candidate in a year','Nobody else reached all 16, the next one reached 14.','two people of Total Wine and one of Landmark Management','Both of these two are negotiators now.','almost $123,000','It picks the evaluator itself.',"Rodrigues and Fiola didn't have a gift from them yet.",'about 2.6 million of them'): need(w)
    for w in ('**That the gifts have to do with the bill.**','No paper read here ties the one to the other.','**That Anthropic asked anybody to give.**','**Who wrote the list, and if it was one page.**','70 of the 123','has "lobbyist" as the job','**That the eight decide alone.**','has eight gifts of $1,000 from people who list Anthropic','no entry after July 30, 2026','**The day on which somebody gave.**','what the giver typed',"They're joined here",'more than 50 people there','put the outside evaluators into it','$150 on October 26, 2026','leaves the street out',"That's the day of the state's file."): need(w,Z)
    if sum(x['to']=='Maura Healey' and x['dollars']=='1000.00' for x in X)!=8: bad('the governor')
    if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,21)]: bad('ids of the sources')
    for s in S:
        if '('+s['address']+')' not in R+Z and s['source_id']!='S1': bad('source without a link: '+s['source_id'])
        if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
    for u in re.findall(r'\]\(([^)]+)\)',R+Z):
        if u.startswith('http'):
            if u not in {s['address'] for s in S}: bad('address '+u)
        elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
    if '--papers' in sys.argv:
        D=Path(sys.argv[sys.argv.index('--papers')+1]); by={hashlib.sha256(p.read_bytes()).hexdigest():p for p in D.rglob('*') if p.is_file()}; norm=lambda t:re.sub(r'\s+','',flat(t)); P={i:by.get(s['sha256_of_the_saved_file']) for i,s in A.items()}
        for i,p in P.items():
            if not p: bad('no copy of '+i)
        if not F:
            import subprocess
            page=lambda i:norm(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style)\b.*?</\1>','',P[i].read_text('utf-8','replace'))))); pdf=lambda i:subprocess.run(['pdftotext','-layout',str(P[i]),'-'],capture_output=True,text=True).stdout
            hb,sb=pdf('S8'),pdf('S9'); T={i:page(i) for i in ('S7','S10','S11','S12','S13','S14','S15','S16','S17','S18','S19','S20')}; T['S9']=norm(re.sub(r'(?m)^\s*\d{1,4}\s{2,}','',re.sub(r'\d+ of \d+','',sb)))
            if len(re.findall('(?i)frontier',hb)) or len(re.findall('(?i)frontier',sb))<100 or len(re.findall(r'(?i)artificial\s+intelligence',hb))!=3: bad('frontier in the two versions')
            for q in Q:
                if norm(q['words']) not in T[q['source_id']]: bad(q['id']+' is not in the copy of '+q['source_id'])
            for i,w in (('S7','(Michlewitz-Fiola-Soter)'),('S7','(Finegold-Rodrigues-Durant)'),('S7','148 YEAS to 2 NAYS'),('S18','50-plus employees here'),('S16','almost $123,000'),('S12','$200')):
                if norm(w) not in T[i]: bad(i+' does not have '+w)
            for i,W in (('S14','Carole Fiola|Democrat;Ronald Mariano|Democrat;Aaron Michlewitz|Democrat;Michael Soter|Republican'),('S15','Karen Spilka|Democrat;Barry Finegold|Democrat;Michael Rodrigues|Democrat;Peter Durant|Republican')):
                for w in W.split(';'):
                    a,b=w.split('|'); rr=[re.sub(r'\s+','',html.unescape(re.sub(r'<[^>]+>',' ',r))) for r in re.findall(r'(?s)<tr.*?</tr>',P[i].read_text('utf-8','replace'))]
                    if not any(a.replace(' ','') in r and b in r for r in rr): bad('party of '+a)
            with ProcessPoolExecutor(5) as pool:
                old=[pool.submit(early,P[f'S{i}']) for i in range(2,7)]; G=lib.read(P['S1']); old=[o.result() for o in old]
            print('gifts read again:',sum(o[0] for o in old)+len(G))
            if any(o[1] for o in old) or any(not o[2] for o in old): bad('Anthropic before 2026')
            key=lambda x:(x['item'],x['day_in_the_record'],x['dollars'],x['employer_as_filed'],x['person'],x['city'],x['zip']); nm=dict([(b,a) for a,b in lib.LIST]+[(b,a) for a,b,_,_ in lib.EIGHT])
            if sorted(map(key,X))!=sorted((g['item'],g['day'],m(g['dollars']),g['employer'] or '-',n,g['city'] or '-',g['zip'] or '-') for n,g in lib.gifts(G)): bad('the gifts in the state\'s file')
            to={g['item']:g['to'] for _,g in lib.gifts(G)}
            if any(nm.get(to.get(x['item']),{'Maura T. Healey':'Maura Healey','Kimberley Driscoll':'Kim Driscoll'}.get(to.get(x['item']),to.get(x['item'])))!=x['to'] for x in X): bad('to whom, in the state\'s file')
            if [tuple(c.values()) for c in C]!=lib.crowd_rows(G): bad('the crowd in the state\'s file')
            if [tuple(b.values()) for b in B]!=[(a,str(b),str(c)) for a,b,c in lib.others(G)]: bad('the other companies in the state\'s file')
            if [n['dollars'] for n in N4]!=[m(v) for v in lib.money(G)]: bad('the four negotiators in the state\'s file')
    print(len(X),'gifts,',len(per),'people,',usd(tot(K)),'to the 16 names,',len(Q),'quotations,',len(S),'sources')
    for f in F: print('  WRONG:',f)
    print('count: '+('PASS' if not F else 'FAIL')); sys.exit(bool(F))
if __name__=='__main__': main()
