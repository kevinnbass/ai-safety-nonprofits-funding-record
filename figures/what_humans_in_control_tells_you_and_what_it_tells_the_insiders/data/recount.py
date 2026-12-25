"""Looks up the seconds of the grant, the names at the IRS, the calls and the 21 pages again.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv, and in site/ the ones named in tables/the_21_pages.tsv)"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f,d='\t':list(csv.DictReader(open(f,encoding='utf-8'),delimiter=d)); F={r['source_id']:Z/r['file'] for r in rd(O/'sources.tsv')}; bad=[]
def text(p): return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',re.sub('(?is)<(script|style|noscript)[^>]*>.*?</(script|style|noscript)>',' ',p.read_text(encoding='utf-8',errors='replace')))))
R=(O/'README.md').read_text(encoding='utf-8')
g=F['S8'].read_text(encoding='utf-8',errors='replace').replace('\\"','"'); a=g.find('Approved!'); c=re.findall(r'"created_at":"2026-07-28T(\d\d:\d\d:\d\d)',g[max(0,a-700):a]); t=re.findall(r'"amount":25000,"token":"USD","created_at":"2026-07-28T(\d\d:\d\d:\d\d)',g)
print('Approved! at',c[-1:],'the money at',sorted(set(t))); bad+=['seconds'] if not c or c[-1] not in R or not t or t[0] not in R else []
N=[(r['ein'],r['name'],r['exempt_since']) for r in rd(O/'data/irs_master_file_rows.csv',',')]; print(N); T=rd(O/'tables/irs_names.tsv'); bad+=['irs'] if [r['name'] for r in T]!=[n[1] for n in N] or {n[0] for n in N}!={r['number'].replace('-','') for r in T} or len({n[2] for n in N})!=1 else []
bad+=['number on the website'] if T[0]['number'] not in text(F['S1']) else []
k=re.search(r'calls with (\d+) such professionals',text(F['S13'])); print('calls:',k[1]); bad+=['calls'] if k[1]+' such professionals' not in R else []
P=rd(O/'tables/the_21_pages.tsv'); s=[0,0,0]
for r in P:
    x=text(Z/'site'/r['file']); y=[len(re.findall(w,x,re.I)) for w in ('employee','framing','arkose')]; s=[i+j for i,j in zip(s,y)]; bad+=[r['page']] if [str(i) for i in y]!=[r['times_employee'],r['times_framing'],r['times_arkose']] else []
print(len(P),'pages, employee, framing, Arkose:',s); bad+=['21'] if len(P)!=21 or s[1:]!=[0,0] else []
w=text(F['S6']); print('control, the forum post has framing',len(re.findall('framing',w)),'and employees',len(re.findall('employees',w))); bad+=['control'] if 'framing' not in w or 'employees' not in w else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
