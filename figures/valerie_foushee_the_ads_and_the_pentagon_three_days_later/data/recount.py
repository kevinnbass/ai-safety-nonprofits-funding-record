"""Adds up the ads and the gifts again out of the report's lines in this folder.  python3 -I data/recount.py"""
import csv
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path
O=Path(__file__).resolve().parent.parent; rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE)); us=lambda s:D(s.replace('$','').replace(',','')); dt=lambda s:datetime.strptime(s,'%Y%m%d'); bad=[]
L=rd(O/'data/report_lines.tsv'); a=[r for r in L if r['kind']=='ad for Foushee']; s=sum(D(r['dollars']) for r in a); T=rd(O/'tables/the_ads.tsv'); print('ads for Foushee:',len(a),s); bad+=['ads'] if len(a)!=len(T)-1 or s!=us(T[-1]['dollars']) or s!=sum(us(r['dollars']) for r in T[:-1]) else []
last=max(r['day'] for r in a); m=[r for r in a if r['day']==last]; print('last day of payment:',last,'on it',sum(D(r['dollars']) for r in m)); bad+=['last day'] if last!='20260223' or not any(D(r['dollars'])==1000000 for r in m) else []
print('days from the last payment to the statement:',(datetime(2026,2,26)-dt(last)).days); bad+=['three days'] if (datetime(2026,2,26)-dt(last)).days!=3 else []
g=[r for r in L if r['kind']=='gift' and dt(r['day'])<=datetime(2026,3,3)]; G=rd(O/'tables/who_gave.tsv'); n=sum(D(r['dollars']) for r in g); p=sum(D(r['dollars']) for r in g if r['who']=='Public First Action'); print('gifts up to March 3:',len(g),n,'from Public First Action',p,f'{p/n:.1%}'); bad+=['gifts'] if n!=us(G[-1]['dollars']) or p!=us(G[0]['dollars']) else []
q=[r for r in g if 'Anthropic' in r['what_or_job']]; print('from people at Anthropic:',[(r['day'],r['dollars']) for r in q]); bad+=['person'] if len(q)!=1 or q[0]['day']!='20260223' or D(q[0]['dollars'])!=100000 else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
