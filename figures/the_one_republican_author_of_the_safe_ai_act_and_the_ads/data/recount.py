"""Adds up the nine lines for Celeste Maloy again out of the raw reports, and looks up the six groups in the release.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t')); F={r['source_id']:Z/r['file'] for r in rd(O/'sources.tsv')}; bad=[]; R=(O/'README.md').read_text(encoding='utf-8')
rows={}
for s in ('S3','S4','S5'):
    for l in F[s].read_bytes().split(b'\n'):
        f=l.rstrip(b'\r').decode('latin-1').split(chr(28))
        if f[0].startswith('SE') and len(f)>30 and f[28]=='MALOY' and f[2].startswith('SE.'): rows[f[2]]=(f[21],f[20],f[19])
T=rd(O/'tables/the_ads.tsv'); s=0
for t in T[:-1]:
    r=rows.pop(t['line_of_the_report'],None); c=r and round(float(r[1])*100); s+=c or 0; ok=r and t['dollars']==f'${c/100:,.2f}' and t['paid_on'].endswith(r[0][:4]) and int(re.search(r' (\d+),',t['paid_on'])[1])==int(r[0][6:]) and int(re.search(r' (\d+),',t['in_public_from'])[1])==int(r[2][6:]); print(t['line_of_the_report'],t['paid_on'],t['dollars'],bool(ok)); bad+=[t['line_of_the_report']] if not ok else []
print('together',f'${s/100:,.2f}','lines left over:',len(rows)); bad+=['sum'] if T[-1]['dollars']!=f'${s/100:,.2f}' or rows or '$998,739' not in R else []
G=[r for r in rd(F['S15']) if r['pac']=='Defending Our Values PAC' and r['counted_as_given']=='yes']; a=sum(round(float(r['dollars'])*100) for r in G); p=sum(round(float(r['dollars'])*100) for r in G if r['from'].startswith('Public First Action')); print('from Public First Action',f'${p/100:,.2f}','of',f'${a/100:,.2f}',f'{100*p/a:.1f} percent'); bad+=['whose money'] if f'${p/100:,.2f}' not in R or f'${a/100:,.2f}' not in R or f'{100*p/a:.1f} percent' not in R else []
rel=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',F['S2'].read_text(encoding='utf-8',errors='replace')))); H=rd(O/'tables/the_two_halves.tsv'); six=[r['name'] for r in H if r['half'].startswith('endorsed')]; three=[r['name'] for r in H if r['half']=='bipartisan']
print('groups',len(six),'in the release',sum(x in rel for x in six),'with a tie',sum(r['tie_to_the_two']!='none found' for r in H if r['half'].startswith('endorsed'))); bad+=['groups'] if len(six)!=6 or not all(x in rel for x in six) else []
bad+=['authors'] if len(three)!=3 or not all(x in rel for x in three) else []; bad+=['not in the text '+x for x in six if x not in R]; ot=rd(F['S20']); k=lambda n:sum(round(float(r['dollars'])*100) for r in ot if r['group'].startswith(n)); print('others: for',f"${k('AMERICAN CONS')/100:,.2f}",'against',f"${k('Keeping')/100:,.2f}"); bad+=['others'] if f"${k('AMERICAN CONS')/100:,.2f}" not in R or f"${k('Keeping')//100:,}" not in R else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
