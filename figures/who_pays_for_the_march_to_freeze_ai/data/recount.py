"""Looks up the reasons, the money, the sign-ups and the picks again.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv, needs pdftotext)"""
import csv,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F={r['source_id']:Path(sys.argv[1])/r['file'] for r in csv.DictReader(open(O/'sources.tsv',encoding='utf-8'),delimiter='\t')}; bad=[]
def text(k): return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',re.sub('(?is)<(script|style|noscript)[^>]*>.*?</(script|style|noscript)>',' ',F[k].read_text(encoding='utf-8',errors='replace')))))
R=(O/'README.md').read_text(encoding='utf-8')
g=text('S1'); a=g.find('There are several good reasons'); b=g.find('People who do not know and trust'); r=[x for x in re.findall(r'They [^.]+\.',g[a:b])]; print('reasons on the governance page:',len(r),'the first one:',r[0]); bad+=['reasons'] if len(r)!=5 or 'AI company' not in r[0] else []
P=subprocess.run(['pdftotext','-raw',str(F['S3']),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace').split('\f'); m=re.findall(r'= .([\d,]+) USD',P[20]); print('page 21, dollars:',m); bad+=['costs'] if m[:2]!=['34,500','51,500'] else []
bad+=['page 22'] if '550,000' not in P[21] else []
bad+=['page 17'] if 'In the wake of an AI warning shot' not in re.sub(r'\s+',' ',P[16]) or 'significant, but not existential' not in re.sub(r'\s+',' ',P[16]) else []
u=text('S7'); s=[int(x.replace(',','')) for x in re.findall(r'([\d,]+) going',u)]; print('signed up:',s,sum(s)); bad+=['sign-ups'] if sum(s)!=1264 or '1,264 people' not in R else []
d=len(re.findall(r'\d{1,2} (?:June|July|August|September|October|November|December) 2026',text('S4'))); print('donors thanked by name:',d); bad+=['donors'] if f'{d} of them' not in R else []
f=text('S9'); q=[int(re.search(re.escape(n)+r' Amount recommended \$([\d,]+)',f)[1].replace(',','')) for n in ('Stichting PauseAI','PauseAI US','Evitable')]; print('picks:',q,sum(q)); bad+=['picks'] if sum(q)!=800000 else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
