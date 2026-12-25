"""Adds up the grants again and looks up ControlAI's sentences in both copies of its page.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t')); F={r['source_id']:Z/r['file'] for r in rd(O/'sources.tsv')}; bad=[]
R=(O/'README.md').read_text(encoding='utf-8'); M={r['who']:r for r in rd(O/'tables/the_money.tsv')}; usd=lambda n:f'${n:,}'
for who,name in (('OpenAI','OpenAI'),('CSET','Center for Security and Emerging Technology')):
    g=[r for r in rd(F['S7']) if r['grantee']==name]; s=sum(int(r['amount_usd']) for r in g); print(who,len(g),'grants',usd(s)); bad+=[who] if M[who]['dollars']!=usd(s) or (usd(s) if who=='CSET' else '$30 million') not in R else []
g=[r for r in rd(F['S7']) if r['grantee']=='Center for Security and Emerging Technology']; print('from',min(r['award_date_utc'] for r in g),'to',max(r['award_date_utc'] for r in g)); bad+=['CSET in the text'] if '$104,420,000' not in R or len(g)!=4 else []
z=[l for l in F['S14'].read_text(encoding='utf-8').splitlines() if l.startswith('GOOD VENTURES') and '2022-07-01' in l]; print('Good Ventures for Horizon:',[re.search(r'\t(\d{6,})\t(?=yes|no)',l)[1] for l in z]); bad+=['Horizon'] if len(z)!=1 or '11837990' not in z[0] or '$11,837,990' not in R or M['Horizon Institute, from Good Ventures']['dollars']!='$11,837,990' else []
text=lambda p:re.sub(r'[^a-z0-9]','',html.unescape(re.sub('<[^>]+>',' ',re.sub('(?is)<(script|style|noscript)[^>]*>.*?</(script|style|noscript)>',' ',p.read_text(encoding='utf-8',errors='replace')))).lower())
a,b=text(F['S1']),text(F['S2']); n=0
for r in rd(O/'tables/quotations.tsv'):
    if r['source_id']=='S1':
        w=re.sub(r'[^a-z0-9]','',r['words'].lower()); n+=1; bad+=[r['id']] if w not in a or w not in b else []
print('sentences of ControlAI in both copies:',n); L={r['place']:r for r in rd(O/'tables/the_five_places.tsv')}; bad+=['places'] if list(L)!=['OpenAI','Anthropic',"Biden's White House","Biden's Commerce Department",'Congress'] else []
for p,r in L.items():
    w=re.sub(r'[^a-z0-9]','',r['what_the_paper_says'].lower()); ok=w in text(F[r['source_id']]); print(p,'|',r['what_the_paper_says'][:60],'|',ok); bad+=[p] if not ok or f'"{r["what_the_paper_says"]}"' not in R else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
