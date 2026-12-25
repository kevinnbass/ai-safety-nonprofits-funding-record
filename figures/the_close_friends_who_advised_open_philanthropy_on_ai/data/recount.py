"""Adds up the donor's list again in cents, finds the grants to Steinhardt's work and to OpenAI, and looks up the sentence on the friends with the one behind it.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); T=lambda f:[l.split('\t') for l in open(f,encoding='utf-8').read().rstrip('\n').split('\n')]; src=T(O/'sources.tsv'); F={r[0]:Z/r[3] for r in src[1:]}; bad=[]; R=(O/'README.md').read_text(encoding='utf-8')
g=T(F['S9']); H=g[0]; a,t,n,d=(H.index(x) for x in ('amount_usd','title','grantee','award_date_utc')); tot=0; js=[]; oa=[]; an=0
for r in g[1:]:
    tot+=int(r[a])*100; w=(r[n]+' '+r[t]).lower(); an+='anthropic' in w or 'transluce' in w
    if 'steinhardt' in w: js.append(int(r[a])*100)
    if r[n].strip().lower()=='openai': oa.append((r[d],int(r[a])*100))
m=lambda c:f'${c//100:,}'; print('rows',len(g)-1,'sum',m(tot)); print('Steinhardt',len(js),m(sum(js))); print('OpenAI',oa); print('rows with Anthropic or Transluce',an)
bad+=['sum'] if len(g)!=641 or m(tot) not in R else []; bad+=['Steinhardt'] if len(js)!=4 or m(sum(js)) not in R else []; bad+=['OpenAI'] if oa!=[('2017-03-27',3000000000)] or '$30,000,000' not in R else []; bad+=['Anthropic'] if an else []
W=lambda x:re.findall('[a-z0-9]+',x.lower()); p=W(html.unescape(re.sub('<[^>]+>',' ',re.sub('(?is)<(script|style|noscript)[^>]*>.*?</(script|style|noscript)>',' ',F['S1'].read_text(encoding='utf-8',errors='replace')))))
q=T(O/'tables/what_he_wrote.tsv'); k=q[0].index('words'); s=W(q[1][k].replace('\u2019',"'")+' '+q[2][k]); p=[x for x in p]; at=[i for i in range(len(p)-len(s)+1) if p[i:i+len(s)]==s]; ok=len(at)==1 and p[at[0]+len(s):at[0]+len(s)+3]==['with','that','said']; print('both sentences stand there once, one behind the other:',ok); bad+=['sentence'] if not ok or q[1][k] not in R else []
fr=T(O/'tables/the_three_friends.tsv'); bad+=['friends'] if [x[0] for x in fr[1:]]!=['Dario Amodei','Chris Olah','Jacob Steinhardt'] or fr[3][5]!=m(sum(js)) else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
