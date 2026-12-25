"""Looks up the note in all three copies of the plan and the apology in the newsletter, and looks in the whole file of each page of the first table for a word on the late letters.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t')); raw={r['source_id']:(Z/r['file']).read_text(encoding='utf-8',errors='replace') for r in rd(O/'sources.tsv')}; bad=[]
text=lambda t:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',re.sub('(?is)<(script|style|noscript)[^>]*>.*?</(script|style|noscript)>',' ',t)))); w=lambda x:re.sub(r'[^a-z0-9]','',x.lower()); N={k:w(text(t)) for k,t in raw.items()}
R=(O/'README.md').read_text(encoding='utf-8'); Q=[r['words'] for r in rd(O/'tables/quotations.tsv')]; foot=[x for x in Q if 'stored but not delivered' in x or 'physical mail' in x]; sorry=[x for x in Q if 'saved but not delivered' in x or 'an email from us' in x or 'physical post' in x or x.startswith("We're sorry")]
bad+=['note or apology on the page'] if len(foot)!=2 or len(sorry)!=4 or not all('> '+x in R for x in foot+sorry) else []
for k in ('S1','S2','S3'): ok=w(''.join(foot)) in N[k]; print(k,'has the whole note:',ok); bad+=[k] if not ok else []
ok=w(''.join(sorry)) in N['S7']; print('S7 has the whole apology:',ok); bad+=['S7'] if not ok else []
C=rd(O/'tables/the_counter.tsv')
for r in C:
    n=int(r['messages'].replace(',','')); t=raw[r['source_id']]; note='yes' if 'stored but not delivered to congressional offices' in t else 'no'; other=re.search('(?i)(undelivered|not delivered|contact-lawmaker)',t); ok=w(r['words']) in N[r['source_id']] and (r['messages'] in r['words'] or f'{n//1000}k' in r['words']) and note==r['note'] and (note=='yes' or not other) and f"| {r['messages']} | {r['note']} |" in R; print(r['page'],r['messages'],'note:',note,ok); bad+=[r['page']] if not ok else []
bad+=['ten pages, six with a note'] if len(C)!=10 or sum(r['note']=='yes' for r in C)!=6 else []
for r in rd(O/'tables/the_plan.tsv'):
    ok=w(r['words']) in N[r['source_id']] and (r['number'] in r['words'] or r['number'].replace(',000','k') in r['words']); print(r['what'],r['number'],ok); bad+=[r['what']] if not ok or f"| {r['number']} |" not in R else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
