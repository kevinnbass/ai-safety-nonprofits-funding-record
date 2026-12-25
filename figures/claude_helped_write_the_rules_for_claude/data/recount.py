"""Looks up the four steps with what stands right before and behind them.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t')); bad=[]; R=(O/'README.md').read_text(encoding='utf-8')
W=lambda t:re.findall('[a-z0-9]+',t.lower()); text=lambda p:W(html.unescape(re.sub('<[^>]+>',' ',re.sub('(?is)<(script|style|noscript)[^>]*>.*?</(script|style|noscript)>',' ',p.read_text(encoding='utf-8',errors='replace')))))
T={r['source_id']:text(Z/r['file']) for r in rd(O/'sources.tsv')}; H=rd(O/'tables/the_circle.tsv'); bad+=['four steps'] if [r['what_happens'][:2] for r in H]!=['1.','2.','3.','4.'] else []
B=(('to support the January 2026 release','They were valuable contributors and colleagues'),('our recent post on alignment training','and we use the constitution to generate'),('In some cases we ve acted on those preferences','built systems that allow some Claude instances'),('rather than simply issuing directives','But where Claude disagrees with our approach'))
for r,(x,y) in zip(H,B):
    a=T[r['source_id']]; b,x,y=W(r['words'].replace('\u2019',"'")),W(x),W(y); at=[i for i in range(len(a)-len(b)+1) if a[i:i+len(b)]==b]; near=lambda s,z:any(s[j:j+len(z)]==z for j in range(4)); ok=len(at)==1 and a[at[0]-len(x):at[0]]==x and near(a[at[0]+len(b):],y) and r['words'] in R
    print(r['what_happens'],'| found once, between the words named here:',ok); bad+=[r['what_happens']] if not ok else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
