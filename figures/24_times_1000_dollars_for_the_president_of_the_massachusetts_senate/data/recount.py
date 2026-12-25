"""Counts the donations again out of the state's own files.
python3 -I recount.py FOLDER   FOLDER holds ocpf-2021-reports.zip to ocpf-2026-reports.zip, the addresses are in sources.tsv.
It reads every gift of a person (record type 201), takes those to Karen Spilka and compares them with the three tables of this page.
Newer files of the state have more days in them. It takes about a minute.  --write TABLES writes the three tables."""
import collections,csv,datetime,io,re,sys,zipfile
from pathlib import Path
F=Path(sys.argv[1]); WHO='Karen Spilka'; REPORT='1056946'; DAY='2026-12-16'; N=0; S=[]; B=collections.Counter(); FEE={}; SUM=collections.Counter(); CNT=collections.Counter()
def rows(z,n): return csv.DictReader(io.TextIOWrapper(z.open(n),encoding='utf-8',errors='replace'),delimiter='\t')
key=lambda l,f:(l.lower(),f.lower()[:4])   # one name = last name and the first four letters of the first name
for y in range(2026,2020,-1):
    z=zipfile.ZipFile(F/f'ocpf-{y}-reports.zip'); R={x['Report_ID']:x['OCPF_Full_Name'] for x in rows(z,'reports.txt')}
    for x in rows(z,'report-items.txt'):
        if y==2026 and x['Record_Type_ID']=='319' and (x['Name'] or '').lower()=='actblue' and R.get(x['Report_ID'])==WHO: FEE[x['Report_ID']]=(x['Date'],float(x['Amount']))
        if y==2026 and x['Record_Type_ID'] in('201','202','203','204','205') and R.get(x['Report_ID'])==WHO: SUM[x['Report_ID']]+=float(x['Amount']); CNT[x['Report_ID']]+=1  # all gifts, also those of committees
        if x['Record_Type_ID']!='201' or not x['Date'] or x['Report_ID'] not in R: continue
        N+=1; m,d,a=map(int,x['Date'].split('/')); c=lambda k:re.sub(r'\s+',' ',(x[k] or '')).strip()
        g=dict(day=f'{a:04}-{m:02}-{d:02}',dollars=float(x['Amount']),last=c('Name'),first=c('First_Name'),city=c('City'),state=c('State').upper(),job=c('Occupation'),employer=c('Employer'),report=x['Report_ID'],item=x['Item_ID'])
        if g['report']!=REPORT: B[key(g['last'],g['first'])]+=1
        if R[x['Report_ID']]==WHO: S.append(g)
D=sorted((g for g in S if g['report']==REPORT and g['dollars']==1000),key=lambda g:(g['last'],g['first']))
the24=[[g['last'],g['first'],g['city'],g['state'] or '-',g['job'],g['employer'],g['day'],f"{g['dollars']:.2f}",str(B[key(g['last'],g['first'])]),g['item']] for g in D]
A=collections.Counter(g['day'] for g in S if g['dollars']==1000); X=collections.Counter(g['day'] for g in S if g['dollars']==1000 and g['state'] not in('MA',''))
days=[[d,str(A[d]),str(n)] for d,n in sorted(X.items(),key=lambda t:(-t[1],t[0])) if n>=6]
iso=lambda v:'{2}-{0:0>2}-{1:0>2}'.format(*v.split('/'))
fees=[[iso(a),datetime.date.fromisoformat(iso(a)).strftime('%A'),f'{b:.2f}',str(CNT[i]),f'{SUM[i]:.2f}',f'{100*b/SUM[i]:.2f}' if SUM[i] else '-',i] for i,(a,b) in FEE.items()]; fees.sort(key=lambda q:(q[0],q[6]))
H3=['day','weekday','fee_of_actblue','gifts_in_the_report','dollars_in_the_report','fee_in_percent','report']; H1=['last_name','first_name','city','state','job','employer','day_in_the_record','dollars','other_gifts_under_this_name_2021_to_2026','item']; H2=['day','gifts_of_1000_dollars','of_them_from_other_states']
print(N,'gifts read,',len(S),'to',WHO,'·',len(D),'of $1,000 in report',REPORT,'·',sum(g['state'] not in('MA','') for g in D),'from other states ·',sum(r[8]=='0' for r in the24),'names with no other gift')
if '--write' in sys.argv:
    W=Path(sys.argv[sys.argv.index('--write')+1])
    for n,H,L in(('the_24_gifts.tsv',H1,the24),('days.tsv',H2,days),('actblue.tsv',H3,fees)): (W/n).write_text('\n'.join('\t'.join(r) for r in [H]+L)+'\n',encoding='utf-8')
else:
    T=Path(__file__).resolve().parent.parent/'tables'; ok=[l.split('\t') for l in (T/'the_24_gifts.tsv').read_text(encoding='utf-8').splitlines()][1:]==the24 and [l.split('\t') for l in (T/'days.tsv').read_text(encoding='utf-8').splitlines()][1:]==days and [l.split('\t') for l in (T/'actblue.tsv').read_text(encoding='utf-8').splitlines()][1:]==fees
    print('recount: PASS' if ok else 'recount: FAIL'); sys.exit(0 if ok else 1)
