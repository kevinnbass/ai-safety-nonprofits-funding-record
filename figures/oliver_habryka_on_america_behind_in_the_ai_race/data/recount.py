"""Holds who wrote each comment and when against sources.tsv, looks up the four passages with the words right before and behind them, and adds up the two givers out of the fund's own page.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t')); bad=[]; R=rd(O/'sources.tsv'); F={r['source_id']:r for r in R}
L=[r for r in R if r['file'].startswith('lw_') and 'comment by' in r['what']]; w=lambda t:''.join(re.findall('[a-z0-9]',t.lower()))
for r in L:
    t=(Z/r['file']).read_text(encoding='utf-8').split('\n'); y,m,d=t[2][8:18].split('-'); say=f"November {int(d)}, {y}, {t[2][19:24]} UTC"
    ok=m=='11' and f'comment by {t[1][5:]},' in r['what'] and say in r['what'] and t[4][9:]==r['address']; print(r['source_id'],t[1][5:],say,'|',t[3][7:],'|',ok); bad+=[r['source_id']] if not ok else []
H=rd(O/'tables/what_he_wrote.tsv'); B=(('extremely fragile global semiconductor supply chains which are vulnerable to sabotage by a large number of different actors.','And then also, at the end of the day, you should not build doomsday devices.'),('nothing in its enforcement apparatus relies on being ahead in AI.','If that somehow fails, which seems unlikely'),('associated costs to more generalizable norms',''),('',''))
for r,(a,b) in zip(H,B):
    t=(Z/F[r['source_id']]['file']).read_text(encoding='utf-8'); t=re.sub('\\[\\^[a-z0-9]+\\]:','',t).replace('* * *',''); n=w(t).count(w(a)+w(r['words'])+w(b)); print(r['where'],'| once, between the words named here:',n==1); bad+=[r['where']] if n!=1 else []
s=[r for r in R if r['file']=='sff-2026.html'][0]; t=re.sub('\\s+',' ',html.unescape(re.sub('<[^>]+>',' ',(Z/s['file']).read_text(encoding='utf-8',errors='replace'))))
m=re.search('Lightcone Infrastructure Main: .{0,90}?Mean: [$][0-9,]+ [$]([0-9,]+) Jaan Tallinn: [$]([0-9,]+) Dustin Moskovitz: [$]([0-9,]+)',t); n=[int(x.replace(',','')) for x in m.groups()]; T=[int(re.sub('[^0-9]','',r['dollars'])) for r in rd(O/'tables/the_money_of_2026.tsv')]
print('the fund:',n,'| two givers together:',n[1]+n[2]); bad+=['money'] if n[1]+n[2]!=n[0] or T!=[n[2],n[1],n[0]] else []; bad+=['rows'] if len(H)!=4 or len(L)!=7 else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
