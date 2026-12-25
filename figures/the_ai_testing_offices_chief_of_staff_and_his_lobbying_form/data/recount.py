"""Reads the name, the posts with their months, the days and the sum out of the two forms again.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; rd=lambda n:list(csv.DictReader(open(O/n,encoding='utf-8'),delimiter='\t')); bad=[]; P=Path(sys.argv[1]); F={r['source_id']:P/r['file'] for r in rd('sources.tsv')}
sq=lambda t:re.sub('[^a-z0-9]','',t.lower()); web=lambda f:' '.join(html.unescape(re.sub('<[^>]+>',' ',re.sub('(?is)<(script|style)[^>]*>.*?</(script|style)>',' ',f.read_text(encoding='utf-8',errors='replace')))).split())
one,two=web(F['S1']),web(F['S2'])
line=re.search(r'LOBBYISTS 10\..*?LOBBYING ISSUES',one); line=line[0] if line else ''
for r in rd('tables/his_jobs.tsv'):
    ok=sq(r['post_by_the_form']+r['months_by_the_form']) in sq(line); print(r['months_by_the_form'],ok)
    if not ok: bad.append(r['months_by_the_form'])
for name,text,words in (('registration',one,['Andrew','Kane','9/30/2026','10/9/2026']),('report',two,['Andrew','Kane','20,000.00','U.S. HOUSE OF REPRESENTATIVES, U.S. SENATE','10/20/2026'])):
    for w in words:
        n=text.count(w); print(name,w,n)
        if not n: bad.append(name+': '+w)
t=two.split('LOBBYING ACTIVITY.')[-1]
if len(t)<500 or re.search('(?i)caissi|caisi|standards|commerce',t): bad.append('the report names the office')
q=re.search(r'18\. Name of each individual.*?19\.',two); q=re.sub('[^A-Za-z ]','',q[0]).split('New')[-1].split() if q else []; print('lobbyists in the report',q)
if q!=['Andrew','Kane']: bad.append('the names in the report')
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
