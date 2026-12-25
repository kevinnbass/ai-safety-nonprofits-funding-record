"""Searches his testimony and the transcript of the hearing for the words again.
python3 -I data/recount.py FOLDER   (needs pdftotext)"""
import csv,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; rd=lambda n:list(csv.DictReader(open(O/n,encoding='utf-8'),delimiter='\t')); bad=[]; P=Path(sys.argv[1]); S={r['source_id']:r['file'] for r in rd('sources.tsv')}
a=re.sub(r'\s+',' ',subprocess.run(['pdftotext',str(P/S['S1']),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace')).lower()
b=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',(P/S['S2']).read_text(encoding='utf-8',errors='replace'))))).lower()
for r in rd('tables/the_search.tsv'):
    w=r'\b'+r['words'].lower(); n=[len(re.findall(w,x)) for x in (a,b)]; print(r['words'],*n)
    if str(n[0])!=r['times_in_his_testimony'] or (r['times_in_the_hearing']!='-' and str(n[1])!=r['times_in_the_hearing']): bad.append(r['words'])
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
