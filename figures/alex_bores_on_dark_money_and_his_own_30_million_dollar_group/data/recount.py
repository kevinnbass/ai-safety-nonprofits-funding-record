"""Adds up the ads and the gifts again, reads the gifts of June 2026 out of the raw report, and looks in the email and on the six pages.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,html,re,sys
from decimal import Decimal as D
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F={r['source_id']:Path(sys.argv[1])/r['file'] for r in csv.DictReader(open(O/'sources.tsv',encoding='utf-8'),delimiter='\t')}; bad=[]
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8'),delimiter='\t')); usd=lambda x:D(x.replace('$','').replace(',',''))
def text(k): return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',re.sub('(?is)<(script|style|noscript)[^>]*>.*?</(script|style|noscript)>',' ',F[k].read_text(encoding='utf-8',errors='replace')))))
A=rd(F['S2']); day={'June 3, 2026':'2026-06-03','June 10, 2026':'2026-06-10','June 23, 2026':'2026-06-23'}
s=lambda d,side,g=None:sum(D(r['dollars']) for r in A if r['day']<=d and r['for_or_against']==side and g in (None,r['group']))
for r in rd(O/'tables/both_sides.tsv'):
    d=day[r['by_the_end_of']]; a,b=s(d,'for'),s(d,'against'); print(r['by_the_end_of'],'for',a,'against',b); bad+=[d] if (a,b)!=(usd(r['for_bores']),usd(r['against_bores'])) else []
for r in rd(O/'tables/groups_by_june_10.tsv'):
    x=s('2026-06-10',r['side'],r['super_pac']); bad+=[r['super_pac']] if x!=usd(r['dollars']) else []
L=[l.split(chr(28)) for l in F['S4'].read_text(encoding='utf-8',errors='replace').split('\n')]; T=rd(O/'tables/gifts_june.tsv'); n=0
for r in T:
    f=[l for l in L if len(l)>2 and l[2]==r['line']]; ok=len(f)==1 and '202606%02d'%int(r['day'].split()[1].strip(',')) in f[0] and str(usd(r['dollars'])) in f[0] and any(r['giver'].lower() in x.lower() for x in f[0]); n+=ok; bad+=[r['line']] if not ok else []
print('gifts of June 9 to 16 found in the raw report:',n,'of',len(T)); bad+=['number of gifts'] if len(T)!=sum(1 for l in L if l[0].startswith('SA') and any('20260609'<=x<='20260616' and len(x)==8 for x in l)) else []
G=[r for r in rd(F['S3']) if r['line']!='SA15']; a=sum(D(r['dollars']) for r in G if r['day']<='2026-06-10'); p=sum(D(r['dollars']) for r in G if r['day']<='2026-06-10' and r['giver']=='Public First Action'); print('given by June 10:',a,'by Public First Action:',p,round(p/a*100,1),'percent')
R=(O/'README.md').read_text(encoding='utf-8'); bad+=['by June 10'] if f'${a:,.2f}, {p/a*100:.1f} percent' not in R else []
e=text('S1'); e=e[e.find('Jack, as of last week'):]; e=e[:e.find('Paid for by Alex Bores for NY')]; w=re.findall('(?i)super pac|equaliz|jobs and democracy|push back|dream nyc|anthropic|public first',e); print('the email:',len(e),'signs, super PACs and their names in it:',w); bad+=['email'] if len(w)!=1 or len(e)<1500 else []
names='Anthropic|Public First|Coefficient|Open Philanthropy|Omidyar|Larsen|Ziegler|Moskovitz|Good Ventures|Elevate America|supported by|funded by|made possible by|thanks to our|our donors|our funders|gave us'
for k in ('S10','S11','S12','S13','S14','S15'):
    x=text(k); m=re.findall('(?i)'+names,x); print(F[k].name,len(x),'signs, names of known givers or words for a list of donors:',m); bad+=[k] if m or len(x)<2000 else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
