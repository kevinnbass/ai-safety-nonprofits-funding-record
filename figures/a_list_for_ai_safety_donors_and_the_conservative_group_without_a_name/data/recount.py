"""Looks up what stands first on the list, and counts the groups with a name again.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t')); F={r['source_id']:Z/r['file'] for r in rd(O/'sources.tsv')}; bad=[]
def text(p): return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',re.sub('(?is)<(script|style|noscript)[^>]*>.*?</(script|style|noscript)>',' ',p.read_text(encoding='utf-8',errors='replace')))))
R=(O/'README.md').read_text(encoding='utf-8'); L=text(F['S1']); H='Larger-scale US grassroots orgs'; a=L.rfind(H); b=L[a+len(H):L.find('Where you can help',a)].strip(); first=b[:b.find(']')+1]; print('first on the list:',first); bad+=['first'] if 'conservative' not in first or first not in R else []
G=rd(O/'tables/the_groups.tsv'); n=[g['group'] for g in G if g['group']!='[no name]']; order=[b.find(x) for x in n]; print('groups with a name:',len(n),'without:',len(G)-len(n)); bad+=['names'] if min(order)<=len(first) or len(G)-len(n)!=1 or len(set(n))!=16 else []
q=re.findall(r'\[[A-Z][^\]]{20,}\]',b); print('lines in brackets in this part:',len(q)); bad+=['brackets'] if q!=[first] else []
g=F['S3'].read_text(encoding='utf-8'); print('S3, the Google Doc, has the line:',first in g); bad+=['S3'] if first not in g else []
for k in ('S2','S4'):
    t=text(F[k]); print(k,'has the line:',first in t,'has the Google Doc:','Google Doc' in t); bad+=[k] if first in t or 'Google Doc' not in t else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
