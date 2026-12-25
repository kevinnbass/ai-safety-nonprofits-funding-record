"""Counts the four words in both versions again, letter by letter and not with the pattern of the first count, and looks for the old sentence in all five files.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t')); raw={r['source_id']:(Z/r['file']).read_text(encoding='utf-8',errors='replace') for r in rd(O/'sources.tsv')}; bad=[]; R=(O/'README.md').read_text(encoding='utf-8')
def words(t):
    out=[]; w=''
    for c in t.lower()+' ':
        if c.isalpha() or (c=='-' and w): w+=c
        else:
            if w: out.append(w.strip('-'))
            w=''
    return out
A={k:words(raw[k]) for k in ('S1','S2')}
def n(k,name):
    a=A[k]
    if name=='free press': return sum(x=='free' and y=='press' for x,y in zip(a,a[1:]))
    s={'government or governments':{'government','governments'},'elections':{'election','elections'},'courts':{'court','courts'}}[name]; return sum(x in s for x in a)
T=rd(O/'tables/the_words.tsv')
for r in T:
    a,b=n('S1',r['word']),n('S2',r['word']); ok=(str(a),str(b))==(r['old_version'],r['new_version']) and f"| {r['word']} | {a} | {b} |" in R; print(r['word'],a,b,ok); bad+=[r['word']] if not ok else []
bad+=['four words'] if len(T)!=4 else []
print('self-government, old and new:',A['S1'].count('self-government'),A['S2'].count('self-government'))
a,b=len(raw['S1'].split()),len(raw['S2'].split()); print('all words',a,b,'percent shorter',round(100*(a-b)/a)); bad+=['length'] if f'{a:,}' not in R or f'{b:,}' not in R or f'{round(100*(a-b)/a)} percent' not in R else []
z=lambda t:re.sub(r'[^a-z]','',html.unescape(re.sub('<[^>]+>',' ',t)).lower()); old=z('in tension with the positions of official scientific or government bodies'); want={'S1':1,'S2':0,'S3':0,'S4':0,'S5':1}
for k in sorted(want): m=z(re.sub('(?is)<(script|style|noscript)[^>]*>.*?</(script|style|noscript)>',' ',raw[k])).count(old); print(k,'has the old sentence:',m); bad+=[k] if m!=want[k] else []
for r in rd(O/'tables/government_in_the_old_version.tsv'): ok=z(r['words']) in z(raw['S1']) and r['words'] in R; bad+=[r['words']] if not ok else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
