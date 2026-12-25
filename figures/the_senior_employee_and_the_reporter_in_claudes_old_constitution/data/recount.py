"""Counts both people in both versions, and looks up the passages of the first table with the sentences behind them.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t')); raw={r['source_id']:(Z/r['file']).read_text(encoding='utf-8',errors='replace') for r in rd(O/'sources.tsv')}; bad=[]; R=(O/'README.md').read_text(encoding='utf-8')
W=lambda t:re.findall('[a-z]+',t.lower()); T={k:W(t) for k,t in raw.items()}
def n(k,x):
    a=T[k]; b=W(x); return sum(a[i:i+len(b)]==b for i in range(len(a)-len(b)+1))
for r in rd(O/'tables/the_words.tsv'):
    a,b=n('S1',r['words']),n('S2',r['words']); ok=(str(a),str(b))==(r['old_version'],r['new_version']) and f"| {r['words']} | {a} | {b} |" in R; print(r['words'],a,b,ok); bad+=[r['words']] if not ok else []
H=rd(O/'tables/the_two_people.tsv'); bad+=['three rows'] if len(H)!=3 else []
for r,behind in zip(H,('For instance, if an operator','There are cases where the most helpful response','replaced these with a more general')):
    a=T[r['source_id']]; b=W(r['words']); at=[i for i in range(len(a)-len(b)+1) if a[i:i+len(b)]==b]; nx=W(behind); ok=len(at)==1 and nx==[x for x in a[at[0]+len(b):at[0]+len(b)+len(nx)+2] if x not in ('we','ve')][:len(nx)] or (len(at)==1 and a[at[0]+len(b):at[0]+len(b)+len(nx)]==nx); print(r['who'],'| found once, the sentence behind it is the one named here:',ok); bad+=[r['who']] if not ok or r['words'] not in R else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
