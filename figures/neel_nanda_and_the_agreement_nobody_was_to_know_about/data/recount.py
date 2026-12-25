"""Holds who wrote each comment and when, as the forum's own record has it, against the table, and looks up the two clauses with the words right behind them.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t')); bad=[]
L=[r for r in rd(O/'sources.tsv') if r['file'].startswith('lw_') and 'comment by' in r['what']]; mon=['January','February','March','April','May','June','July']
for r in L:
    t=(Z/r['file']).read_text(encoding='utf-8').split('\n'); who=t[1][5:]; day=t[2][8:18]; y,m,d=day.split('-'); say=f'{mon[int(m)-1]} {int(d)}, {y}'
    ok=f'comment by {who},' in r['what'] and say in r['what'] and t[3][9:]==r['address']; print(r['source_id'],who,say,ok); bad+=[r['source_id']] if not ok else []
w=lambda t:''.join(re.findall('[a-z0-9]',t.lower())); f=[r for r in L if '33y8' in r['file']][0]; t=w((Z/f['file']).read_text(encoding='utf-8')); H=rd(O/'tables/what_they_wrote.tsv')
for r,b in ((H[1],'However, nothing in this clause or agreement will prevent'),(H[2],'save as [a bunch of legal boilerplate, and two bounded exceptions')):
    ok=t.count(w(r['words'])+w(b))==1; print(r['where'],'| once, with the exception right behind it:',ok); bad+=[r['where']] if not ok else []
bad+=['six rows'] if len(H)!=6 or len(L)!=14 else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
