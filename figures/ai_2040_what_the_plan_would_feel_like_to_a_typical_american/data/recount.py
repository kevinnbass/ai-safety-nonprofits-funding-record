"""Reads the headings of all years out of the short story again, looks up in which year each passage of the first table stands, and counts the two parties and the million dollars.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv; needs pdftotext)"""
import csv,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.DictReader(open(O/'tables'/f,encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE)); bad=[]; w=lambda t:''.join(re.findall('[a-z0-9]',t.lower()))
h=(Z/'perspective_public.html').read_text(encoding='utf-8',errors='replace'); H=[html.unescape(re.sub('<[^>]+>','',x)) for x in re.findall('(?s)<h[1-6][^>]*>(.*?)</h[1-6]>',h)]; H=[x for x in H if re.match(' *[23][0-9]{3}: ',x)]; Y=rd('all_years_of_the_short_story.tsv'); ok=[w(x) for x in H]==[w(r['year']+r['heading']) for r in Y]; print(len(H),'years with a heading in the story,',len(Y),'in our table, the same and in the same order:',ok); bad+=['headings'] if not ok else []
t=w(html.unescape(re.sub('<[^>]+>',' ',re.sub('(?is)<(script|style).*?</(script|style)>',' ',h)))); at=[]; k=0
for r in Y: k=t.index(w(r['year']+r['heading']),k); at.append((k,r['year']))
p=[w(x) for x in subprocess.run(['pdftotext',str(Z/'AI-2040.pdf'),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace').split('\f')]
for r in rd('your_life_in_the_plan.tsv'):
    if r['where'].startswith('the short story'): i=t.index(w(r['words'])); y=[b for a,b in at if a<i][-1]; ok=y==r['year'] and t.count(w(r['words']))==1; print(r['year'],'| short story, stands once, under',y,ok)
    else: n=int(re.search('page ([0-9]+)',r['where'])[1]); ok=w(r['words']) in p[n-1]; print(r['year'],'| long version, page',n,ok)
    bad+=[r['words'][:30]] if not ok else []
c=('handoffparty' in t,any('endoftheworldparty' in x for x in p),any('handoffparty' in x for x in p),'aminimumof1minincome' in p[17]); print('"Handoff Party" in the short story, "End Of The World Party" in the long one, "Handoff Party" in the long one, "a minimum of $1M in income" on page 18:',c); bad+=['parties'] if c!=(True,True,False,True) else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
