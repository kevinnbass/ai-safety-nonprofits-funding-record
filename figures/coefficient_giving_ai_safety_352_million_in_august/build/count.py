"""Coefficient Giving's AI grants, from its own grants index.
python3 -IB build/count.py --from <coefficient_grants_index.tsv>   takes the columns used here out of the whole index and writes every table
python3 -IB build/count.py --check                                 recounts every table from tables/grants_index.tsv"""
import csv,sys,html
from decimal import Decimal as D
from pathlib import Path
T=Path(__file__).resolve().parent.parent/'tables';AI='Navigating Transformative AI';COL=['record_id','award_date_utc','award_year','grantee','title','amount_usd','focus_area','funding_type','grant_page_address']
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));v=lambda r:D(r['amount_usd'] or 0);cl=lambda s:' '.join(html.unescape(s).split())
def make():
    R=rd(T/'grants_index.tsv');A=[r for r in R if AI in [x.strip() for x in r['focus_area'].split(';')]];t=sum(map(v,A));new=[r for r in A if r['award_year']>='2025'];top=sorted(A,key=lambda r:(-v(r),r['record_id']))
    y={}
    for r in R:
        e=y.setdefault(r['award_year'],[0,D(0),0,D(0)]);e[2]+=1;e[3]+=v(r)
    ids={r['record_id'] for r in A}
    for r in R:
        if r['record_id'] in ids:y[r['award_year']][0]+=1;y[r['award_year']][1]+=v(r)
    yr=['year\tai_grants\tai_usd\tall_grants\tall_usd\tai_share_pct']+[f'{k}\t{a}\t{b:.0f}\t{c}\t{d:.0f}\t{(b/d*100 if d else 0):.1f}' for k,(a,b,c,d) in sorted(y.items())]
    g={}
    for r in A:
        e=g.setdefault(r['grantee'],[0,D(0)]);e[0]+=1;e[1]+=v(r)
    names=['grantee\tgrants\tusd']+[f'{k}\t{a}\t{b:.0f}' for k,(a,b) in sorted(g.items(),key=lambda z:(-z[1][1],z[0]))]
    big=['place\taward_date\tgrantee\ttitle\tusd\taddress']+[f"{i}\t{r['award_date_utc']}\t{r['grantee']}\t{r['title']}\t{v(r):.0f}\t{r['grant_page_address']}" for i,r in enumerate(top[:25],1)]
    rest=top[10:];rn=[r for r in rest if r['award_year']>='2025'];s=lambda q:sum(map(v,q))
    su=['what\tvalue',f'grants in the index\t{len(R)}',f'grants in the index, usd\t{s(R):.0f}',f'AI grants\t{len(A)}',f'AI grantees, names as printed\t{len(g)}',f'AI grants, usd\t{t:.0f}',f'AI grants since January 2025\t{len(new)}',f'AI grants since January 2025, usd\t{s(new):.0f}',f'share since January 2025, by dollars, pct\t{s(new)/t*100:.1f}',f'the same without the ten largest grants, pct\t{s(rn)/s(rest)*100:.1f}',f'share since January 2025, by number of grants, pct\t{D(len(new))/len(A)*100:.1f}',f"first AI award\t{min(r['award_date_utc'] for r in A)}",f"last AI award\t{max(r['award_date_utc'] for r in A)}"]
    return {'by_year.tsv':yr,'grantees.tsv':names,'largest_grants.tsv':big,'summary.tsv':su}
if __name__=='__main__':
    if '--from' in sys.argv:
        with open(T/'grants_index.tsv','w',encoding='utf-8') as f:
            f.write('\t'.join(COL)+'\n')
            for r in rd(sys.argv[sys.argv.index('--from')+1]):f.write('\t'.join(cl(r[k]) for k in COL)+'\n')
    for f,x in make().items():
        t='\n'.join(x)+'\n'
        if '--check' in sys.argv:
            if (T/f).read_text(encoding='utf-8')!=t:sys.exit('count: FAIL '+f)
        else:(T/f).write_text(t,encoding='utf-8')
    print('count: PASS' if '--check' in sys.argv else 'tables written')
