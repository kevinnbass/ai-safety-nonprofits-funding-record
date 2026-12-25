"""Counts the words of the table in the essay again, without the comments under it, and adds up the grants.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; rd=lambda n:list(csv.DictReader(open(O/n,encoding='utf-8'),delimiter='\t')); bad=[]; f=rd('sources.tsv')[0]['file']
t=(Path(sys.argv[1])/f).read_text(encoding='utf-8'); a=t.find('I think the 2003 invasion of Iraq'); z=t.find('Top Comments'); t=t[a:z] if 0<=a<z else bad.append('the essay') or ''
for r in rd('tables/the_search.tsv'):
    n=t.count(r['word']); print(r['word'],n)
    if str(n)!=r['times_in_the_essay']: bad.append(r['word'])
g=rd('tables/the_grants.tsv'); s=sum(int(r['dollars_committed'].strip('$').replace(',','')) for r in g[:-1]); print('grants',len(g)-1,s)
if f'${s:,}'!=g[-1]['dollars_committed']: bad.append('the_grants.tsv')
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
