"""Looks up the five passages of the first table with what stands right before and behind them.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t')); bad=[]; R=(O/'README.md').read_text(encoding='utf-8')
W=lambda t:re.findall('[a-z0-9]+',t.lower()); text=lambda p:W(html.unescape(re.sub('<[^>]+>',' ',re.sub('(?is)<(script|style|noscript)[^>]*>.*?</(script|style|noscript)>',' ',p.read_text(encoding='utf-8',errors='replace')))))
T={r['source_id']:text(Z/r['file']) for r in rd(O/'sources.tsv')}; H=rd(O/'tables/what_he_wrote.tsv'); bad+=['five rows'] if len(H)!=5 else []
B=(('Abuse','This is closely connected'),('extremely ripe for abuse','Maybe alignment is easy'),('projects throughout the world have slipped through the cracks','This exacerbates some of the concerns'),('other key national security risks','Included in this testing and auditing'),('contributed edits and text to many sections','He also wrote significant parts'))
for r,(x,y) in zip(H,B):
    a=T[r['source_id']]; b,x,y=W(r['words']),W(x),W(y); at=[i for i in range(len(a)-len(b)+1) if a[i:i+len(b)]==b]; ok=len(at)==1 and a[at[0]-len(x):at[0]]==x and a[at[0]+len(b):at[0]+len(b)+len(y)]==y and r['words'] in R
    print(r['day'],'|',r['who'],'| found once, between the words named here:',ok); bad+=[r['where']] if not ok else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
