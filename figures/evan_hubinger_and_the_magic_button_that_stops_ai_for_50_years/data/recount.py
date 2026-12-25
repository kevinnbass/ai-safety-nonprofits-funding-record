"""Looks up the four passages of the first table with what stands right before and behind them, and reads the days of the two posts and the number of views.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,html,json,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t')); bad=[]; R=(O/'README.md').read_text(encoding='utf-8')
W=lambda t:''.join(re.findall('[a-z0-9]',t.lower())); F={r['source_id']:Z/r['file'] for r in rd(O/'sources.tsv')}
def text(p):
    t=p.read_text(encoding='utf-8',errors='replace')
    if p.suffix=='.json': return json.loads(t)['tweet']['text']+' END'
    return html.unescape(re.sub('<[^>]+>',' ',re.sub('(?is)<(script|style|noscript)[^>]*>.*?</(script|style|noscript)>',' ',t))) if p.suffix=='.html' else t
T={k:W(text(p)) for k,p in F.items()}; H=rd(O/'tables/what_they_wrote.tsv'); bad+=['four rows'] if len(H)!=4 else []
B=(('disagree: 1',"I don't agree with the idea that it's super important"),('generally are successfully deployed and used',"I'll refer to this as the compressed 21st century".replace("I'll",'Ill')),('','I personally think it is >10% within the next decade'),('kills all humans in the next decade?',"If I said it's 1% or it's 0.1%"))
for r,(x,y) in zip(H,B):
    n=T[r['source_id']].count(W(x)+W(r['words'])+W(y)); ok=n==1 and r['words'] in R
    print(r['day'],'|',r['who'],'| found once, between the words named here:',ok); bad+=[r['day']] if not ok else []
c=F['S1'].read_text(encoding='utf-8'); i=c.index('I would absolutely press that button'); d=re.findall('[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9:]+Z',c[:i])[-1]; t=json.loads(F['S6'].read_text(encoding='utf-8'))['tweet']
print('the button:',d,'| the post on X:',t['created_at'],'| views:',format(t['views'],',')); bad+=['days'] if d!='2023-10-25 02:53:55Z' or not t['created_at'].startswith('Wed Sep 09 01:27') or format(t['views'],',') not in R else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
