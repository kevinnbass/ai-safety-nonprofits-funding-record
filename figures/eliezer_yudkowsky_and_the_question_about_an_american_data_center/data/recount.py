"""Holds who wrote each text and when, as the forum's own record has it, against sources.tsv, and looks up that the sentence with the missile stands two paragraphs behind the one with the two words.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t')); bad=[]
L=[r for r in rd(O/'sources.tsv') if r['file'].startswith('lw_')]
for r in L:
    t=(Z/r['file']).read_text(encoding='utf-8').split('\n'); who=t[1][5:]; y,m,d=t[2][8:18].split('-'); say=f"{ {'04':'April'}[m]} {int(d)}, {y}"
    ok=(f'by {who},' in r['what'] or 'by a reader,' in r['what']) and say in r['what'] and t[3][9:]==r['address']; print(r['source_id'],'a reader' if 'by a reader,' in r['what'] else who,say,ok); bad+=[r['source_id']] if not ok else []
p=[x for x in (Z/[r for r in L if '5CfB' in r['file']][0]['file']).read_text(encoding='utf-8').split('\n\n') if x.strip()]; a=[i for i,x in enumerate(p) if 'two words I did not utter' in x]; b=[i for i,x in enumerate(p) if 'a conventional missile will do quite well' in x]
print('the two words in paragraph',a,'the missile in paragraph',b); bad+=[] if len(a)==len(b)==1 and b[0]-a[0]==2 else ['the paragraphs']
q=(Z/[r for r in L if '5mkZ' in r['file']][0]['file']).read_text(encoding='utf-8').split('\n\n',1)[1].strip(); print('his whole answer has',len(q.split()),'words'); H=rd(O/'tables/what_they_wrote.tsv'); w=lambda s:''.join(re.findall('[a-z0-9]',s.lower())); bad+=[] if w(q)==w(H[3]['words']) and len(H)==6 and len(L)==10 else ['his answer']
import subprocess
R=subprocess.run(['pdftotext','-raw',str(Z/'AI-2040.pdf'),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace').split('\f')
for n,x in ((13,"China's new datacenters will be in Canada, and America's in Mongolia"),(21,'to ensure their vulnerability in case the deal breaks down'),(68,'easiest places to bomb')):
    ok=w(x) in w(R[n-1].replace('‐\n','').replace('’','')); print('page',n,'|',x,ok); bad+=[] if ok else ['page '+str(n)]
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
