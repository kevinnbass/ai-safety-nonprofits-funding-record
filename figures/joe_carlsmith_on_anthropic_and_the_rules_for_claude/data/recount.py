"""Looks up the four passages of the first table with what stands before and behind them, that the ban on killing off humanity is the first of its list, and three words in the whole prospectus.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t')); bad=[]
text=lambda p:re.sub(r'[^a-z0-9]','',html.unescape(re.sub('<[^>]+>',' ',re.sub('(?is)<(script|style|noscript)[^>]*>.*?</(script|style|noscript)>',' ',p.read_text(encoding='utf-8',errors='replace')))).lower()); w=lambda x:re.sub(r'[^a-z0-9]','',x.lower())
T={r['source_id']:text(Z/r['file']) for r in rd(O/'sources.tsv')}; H=rd(O/'tables/what_he_wrote.tsv'); R=(O/'README.md').read_text(encoding='utf-8')
if len(H)!=4: bad.append('four rows')
for row,before,behind in zip(H,('This means that','face this fact directly. 15','','Anthropic occupies a peculiar position in the AI landscape:'),("What's more, I think no private company",'Further: I do not think that Anthropic','He also wrote significant parts','If powerful AI is coming regardless')):
    t=T[row['source_id']]; a=w(row['words']); i=t.find(a); rest=re.sub(r'^\d+','',t[i+len(a):]); ok=i>=0 and t[:i].endswith(w(before)) and rest.startswith(w(behind)) and row['words'] in R
    print(row['day'],'|',row['where'],'| found, between the sentences named here:',ok); bad+=[row['where']] if not ok else []
a=w('The current list is as follows. Claude should never engage in or assist with an attempt to: Kill or disempower a large fraction of humanity'); print('first of the list:',a in T['S2']); bad+=['list'] if a not in T['S2'] else []
for x in ('carlsmith','extinct','disempower'):
    n=T['S4'].count(x); print('prospectus, times',repr(x),n); bad+=[x] if n else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
