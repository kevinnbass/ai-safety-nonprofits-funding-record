"""Reads the grants off the fund's page again and adds them up.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F={r['source_id']:Path(sys.argv[1])/r['file'] for r in csv.DictReader(open(O/'sources.tsv',encoding='utf-8'),delimiter='\t')}; bad=[]
t=re.sub(r'(?is)<(script|style|noscript|svg)\b.*?</\1>',' ',F['S4'].read_text(encoding='utf-8',errors='replace')); x=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',t)))
g=[(m.start(),float(m[1])*1000) for m in re.finditer(r'\$([\d.]+)k to (?=[A-Z])',x)]; W={'Caroline Ellison':[],'Austin Chen':[]}
for i,(a,v) in enumerate(g):
    s=x[a:g[i+1][0] if i+1<len(g) else a+3000]; p=min((s.find(n),n) for n in W if n in s)[1]; W[p].append(v)
T={r['recommended_by']:r for r in csv.DictReader(open(O/'tables/on_whose_word.tsv',encoding='utf-8'),delimiter='\t')}
for n,v in W.items():
    print(n,len(v),'grants',f'${sum(v):,.0f}'); bad+=[n] if (str(len(v)),f'${sum(v):,.0f}')!=(T[n]['grants'],T[n]['dollars']) else []
s=sum(sum(v) for v in W.values()); print('together',len(g),f'${s:,.0f}'); bad+=['together'] if (str(len(g)),f'${s:,.0f}')!=(T['together']['grants'],T['together']['dollars']) else []
print('the page itself says Recommended $135K:','Recommended $135K' in x.replace('Recommended$','Recommended $'))
R=(O/'README.md').read_text(encoding='utf-8'); bad+=['title'] if f"{len(W['Caroline Ellison'])} of its first {len(g)} grants" not in R.split('\n')[0] else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
