"""Counts the votes and the words of the two lists again in another way, and looks up the eleven questions in the paper.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv; needs pdftotext)"""
import csv,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE)); bad=[]
T=(Z/'clean_comments.csv').read_text(encoding='utf-8').split('\n')
for r in rd(O/'tables/the_votes.tsv'):
    l=[x for x in T if r['statement'] in x]; m=re.search(',([0-9]+),([0-9]+),([0-9]+),1,"?'+re.escape(r['statement']),l[0]) if len(l)==1 else None; n=[int(x) for x in m.groups()] if m else [0,0,1]; ok=[str(x) for x in n]==[r['yes'],r['no'],r['pass']] and f'{round(100*n[0]/sum(n))}%'==r['yes_in_percent']; print(r['statement'][:60],n,r['yes_in_percent'],ok); bad+=[r['statement'][:30]] if not ok else []
u=subprocess.run(['pdftotext',str(Z/'comparison.pdf'),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace'); a,b=u.split('Below is the original constitution for reference.'); a=a[a.index('entries in bold'):]; bad+=['two lists'] if u.count('entries in bold')!=1 else []; b=b[b.index('1.'):]; a=a.split('Anthropic PBC')[0]
for r in rd(O/'tables/words_in_the_two_lists.tsv'):
    w=r['word'].split(',')[0]; n=[len(re.findall('(?<![a-z])'+w.replace('-','-?[ ]*'),re.sub('-\\n','-',x).replace('\n',' ').lower())) for x in (a,b)]; ok=n==[int(r['in_the_75_rules_of_the_people']),int(r['in_the_58_rules_of_anthropic'])]; print(w,n,ok); bad+=[w] if not ok else []
L=rd(O/'tables/both_lists_of_rules.tsv'); n=[sum(r['list']==x for r in L) for x in ('the people','Anthropic')]; print('rules:',n); bad+=['rules'] if n!=[75,58] else []
w=lambda t:''.join(re.findall('[a-z0-9]',t.lower())); p=w(html.unescape(re.sub('<[^>]+>','',(Z/'arxiv.html').read_text(encoding='utf-8',errors='replace')))); E=rd(O/'tables/all_eleven_answers.tsv')
ok=len(E)==11 and all(w(r['question'])+w(r['the_ai_on_the_peoples_rules'])+w(r['the_ai_on_anthropics_rules'])+w(r['what_the_authors_say']) in p for r in E); print('eleven questions, each with both answers and the note, in this order in the paper:',ok); bad+=['answers'] if not ok else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
