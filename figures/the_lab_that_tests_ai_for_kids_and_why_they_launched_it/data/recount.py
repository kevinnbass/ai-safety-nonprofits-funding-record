"""Reads the lab's list again out of your own copy and holds it against tables/the_labs_list.tsv, and counts the words again.
python3 -I data/recount.py FOLDER"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; rd=lambda n:list(csv.DictReader(open(O/n,encoding='utf-8'),delimiter='\t')); bad=[]; P=Path(sys.argv[1]); S={r['source_id']:r['file'] for r in rd('sources.tsv')}
def text(f): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style|svg)\b.*?</\1>',' ',(P/f).read_text(encoding='utf-8'))))).replace('\u2019',"'")
t=text(S['S1']); p=0; T=rd('tables/the_labs_list.tsv')
for r in T:
    q=t.find(r['what']+' '+(r['maker'] if r['maker']!='a kind of use' else ''),p); e=t.find('Updated '+r['updated'],q); g=re.findall(r'Unacceptable Risk|High risk|Moderate risk|Low risk|Risk varies',t[q:e])
    if q<0 or e<0 or g[-1:]!=[r['grade']]: bad.append(r['what'])
    p=max(p,e)
by={r['what']:r for r in T}
for r in rd('tables/the_big_companies.tsv'):
    z=by.get(r['ai'],{}); 
    if (z.get('maker'),z.get('grade'),z.get('updated'))!=(r['company'],r['grade'],r['updated']): bad.append('big: '+r['ai'])
for r in rd('tables/the_words.tsv'):
    x=text(S[r['source_id']]).lower(); n=[len(re.findall(q,x)) for q in (r'\bslow',r'\bpace\b',r'runaway|existential',r'\bkids\b|\bchildren\b')]; print(r['page'],n)
    if [str(i) for i in n]!=[r['slow'],r['pace'],r['runaway_or_existential'],r['kids_or_children']]: bad.append(r['page'])
print(len(T),'reviews; Claude:',by['Claude']['grade']); print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
