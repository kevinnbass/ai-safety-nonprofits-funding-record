"""Reads the three tables out of the PDF of the study (this page took them from the web version), looks up the seven examples there and says what the newer pages of Anthropic name.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv; needs pdftotext)"""
import csv,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.reader(open(O/'tables'/f,encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE))[1:]; bad=[]
pdf=lambda *a:subprocess.run(['pdftotext',*a,str(Z/'mit.pdf'),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace'); L=pdf('-layout').split('\n'); num=lambda l:[f'{float(x):.2f}' for x in re.findall('(?<![0-9.A-Za-z-])[0-9]+[.][0-9]+',l)]
def rows(cap,k,n):
    e=next(i for i,l in enumerate(L) if cap in l); return [x for x in (num(l) for l in L[e-22:e] if re.search(k,l)) if len(x)==n]
for f,cap,k,n,c in (('right_answers_four_people.tsv','Table 1: Percent','TruthfulQA|SciQ',5,2),('right_answers_six_people_without_much_school.tsv','Table 3: Percent','TruthfulQA|SciQ',7,2),('how_often_it_refused.tsv','Table 4: Percent','Claude|GPT-4|Llama',5,1)):
    mine=[r[c:] for r in rd(f)]; pap=rows(cap,k,n)[-len(mine):]; ok=mine==pap; print(cap[:7],len(mine),'rows, the same in the PDF:',ok); bad+=[cap] if not ok else []
w=lambda t:''.join(re.findall('[a-z0-9]',t.lower())); T=pdf(); E=T[T.index('randomly selected examples'):]; E=E[:E.index('Educated Native Speaker')]; X=rd('the_seven_examples.tsv'); ok=E.count('Question:')==len(X)==7 and all(w(r[1])+'claude'+w(r[2]) in w(E) for r in X); print('seven examples under that line, each question with its answer:',ok); bad+=['examples'] if not ok else []
t={f:w(html.unescape(re.sub('<[^>]+>',' ',re.sub('(?is)<(script|style).*?</(script|style)>',' ',(Z/f).read_text(encoding='utf-8',errors='replace'))))) for f in ('claude_help_change_the_model.html','anthropic_model_deprecations.html')}
n=[('opus3' in x or 'claude3opus' in x) for x in t.values()]; print('Opus 3 named on the help page and on the list of retired models:',n); bad+=['pages'] if n!=[False,True] else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
