"""Adds up the grants of this page again. With a folder of saved copies (the files of sources.tsv) it also searches the five reports.
python3 -I data/recount.py [FOLDER]"""
import csv,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; rd=lambda n:list(csv.DictReader(open(O/n,encoding='utf-8'),delimiter='\t')); bad=[]; page=(O/'README.md').read_text(encoding='utf-8')
G=rd('tables/the_grants.tsv'); s=sum(int(g['dollars']) for g in G); N=rd('tables/the_grades.tsv'); E=rd('tables/the_editions.tsv'); S={r['source_id']:r['file'] for r in rd('sources.tsv')}
if f'${s:,}' not in page: bad.append('the sum of the grants')
if len({(g['whose'],g['what'],g['year']) for g in G})!=len(G): bad.append('a grant stands there twice')
if N!=sorted(N,key=lambda r:-float(r['score'])) or N[0]['company']!='Anthropic' or [r['company'] for r in N if r['grade']=='F']!=['SpaceXSI']: bad.append('the grades')
if len(sys.argv)>1:
    for e in E:
        r=subprocess.run(['pdftotext',str(Path(sys.argv[1])/S[e['source_id']]),'-'],capture_output=True)
        t=re.sub(r'[\W_]+','',r.stdout.decode('utf-8','replace')).lower(); n,a=t.count('tallinn'),t.count('anthropic'); print(e['report'],'Tallinn',n,'Anthropic',a)
        if r.returncode or n!=int(e['times_Tallinn']) or a<50: bad.append(e['report'])
print(len(G),'grants,',f'${s:,}',';',len(N),'companies;',sum(int(e['pages']) for e in E),'pages in',len(E),'reports')
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
