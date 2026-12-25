"""Looks up the four passages of the first table with what stands right before and behind them, counts the authors of both papers, looks for the word Claude in the first one, and reads the chart once more.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv; needs pdftotext and pdftocairo)"""
import csv,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t')); bad=[]; R=(O/'README.md').read_text(encoding='utf-8')
W=lambda t:re.findall('[a-z0-9]+',re.sub('(?<=[a-z])-\\s*\n(?=[a-z])','',t.lower())); raw=lambda p,*a:subprocess.run(['pdftotext','-raw',*a,str(p),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace')
F={r['source_id']:Z/r['file'] for r in rd(O/'sources.tsv')}; T={k:''.join(W(raw(F[k]))) for k in ('S1','S2')}; H=rd(O/'tables/what_they_wrote.tsv'); bad+=['four rows'] if len(H)!=4 else []
B=(('condition, we append the string','to the question (Table 3, middle)'),('avoid making a decision based on race','We find that the capability for moral self-correction emerges at 22B'),('we can speculate on some potential causes','Second, it is possible that the model has overgeneralized'),('to better understand and control AI systems','6.4. Where does this behavior come from'))
for r,(x,y) in zip(H,B):
    n=T[r['source_id']].count(''.join(W(x))+''.join(W(r['words']))+''.join(W(y))); ok=n==1 and r['words'] in R
    print(r['where'],'| found once, between the words named here:',ok); bad+=[r['where']] if not ok else []
def authors(k,start,end):
    t=raw(F[k],'-f','1','-l','1'); t=t[re.search(start,t).end():]; t=t[:t.index(end)]
    return [n.strip() for n in re.split('[,\u2217]',re.sub('\n',' ',re.sub('(?<=Dodds)\n',',',re.sub('(?<=[a-z])1',',',t)))) if len(n.split())>1]
a=authors('S1','(?s)Capacity.{0,60}Models.','\nAnthropic\n'); b=authors('S2','(?s)Evaluating.{0,70}Decisions.','Abstract')
print('authors of the first paper',len(a),'| of the second',len(b)); bad+=['authors'] if (len(a),len(b))!=(49,9) or 'Dario Amodei' not in a or 'Amanda Askell' not in b else []
n=T['S1'].count('claude'); print('the word Claude in the first paper',n); bad+=['Claude'] if n else []
c=subprocess.run([sys.executable,'-I',str(O/'data/curve_out_of_the_pdf.py'),str(F['S1'])],capture_output=True,text=True).stdout.strip(); ok=c==(O/'tables/the_curve.tsv').read_text(encoding='utf-8').strip() and c.count('\n')==11
print('chart read once more, same eleven rows:',ok); bad+=['chart'] if not ok else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
