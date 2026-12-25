"""The money per hour out of Muehlhauser's own numbers, and what "They" means in the sentence on the donor.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F={r['source_id']:Path(sys.argv[1])/r['file'] for r in csv.DictReader(open(O/'sources.tsv',encoding='utf-8'),delimiter='\t')}; bad=[]
T=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',re.sub('(?is)<(script|style)[^>]*>.*?</(script|style)>',' ',F['S1'].read_text(encoding='utf-8',errors='replace'))))).replace(chr(8217),"'")
R=(O/'README.md').read_text(encoding='utf-8'); m=re.search(r'an [$](\d+) million grant covering two or three years of work, and it took us like five to (\d+) hours',T); a,b=int(m[1])/5,int(m[1])/int(m[2]); print(m[1],'million dollars, 5 to',m[2],'hours:',round(b,1),'to',round(a,1),'million an hour'); bad+=['hours'] if f'between {b:.1f} and {a:.0f} million an hour' not in R else []
i=T.find("They don't even know most of the grants"); j=T.rfind('Good Ventures',0,i); print('from the name Good Ventures to the sentence:',i-j,'signs'); bad+=['donor'] if i<0 or not 0<i-j<120 else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
