"""Optional refresh from original saved papers named by source ID (S1, S18, ...).
Requires Beautiful Soup and Poppler. No network access. Do not bundle the rosters."""
import sys, hashlib, csv, gzip, io, re, subprocess
from pathlib import Path
from collections import Counter
from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup
from PIL import Image

root=Path(__file__).resolve().parents[1]
tab=root/'tables'
src=Path(sys.argv[1])
def read(name):
    with name.open(encoding='utf8') as f: return list(csv.DictReader(f,delimiter='\t'))
s={r['source_id']:r for r in read(root/'sources.tsv')}
def original(i):
    b=(src/i).read_bytes()
    assert hashlib.sha256(b).hexdigest()==s[i]['sha256_of_the_saved_file'], i
    return gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
def html(i):
    return BeautifulSoup(original(i),'html.parser',from_encoding='utf8')
def norm(t):
    return ' '.join(t.split()).replace(' :',':').replace('’',"'")
def lines(i):
    return [' '.join(v.split()) for v in html(i).stripped_strings]
q={r['id']:r['words'] for r in read(tab/'quotations.tsv')}
# Independent count on the available subset. Names stay in memory.
all_names=set()
ev=set()
pages=read(tab/'team_pages.tsv')
subset=['S1','S2','S3','S4','S7','S8','S9','S10','S13','S15','S16','S11']
for i in subset:
    t=lines(i)
    if i in ['S1','S2','S3']:
        ns=set(re.findall(r'[A-Z][a-z]+ [A-Z][a-z]+',' '.join(t[11:t.index('What is “alignment”?')])))
    elif i in ['S15','S16']:
        ns=set(t[t.index('Research staff')+1:t.index('Governance')])-{'Operations staff'}
        ns.update(re.findall(r'[A-Z][a-z]+ [A-Z][a-z]+',t[t.index('Governance')+1]))
    else:
        start=t.index('Staff')+1 if 'Staff' in t else t.index('for multiple roles.')+1
        ns=set([v for v in t[start:] if v!='Advisors'][::2])
        ev.update(ns)
    assert len(ns)==int(next(r for r in pages if r['address']==s[i]['address'])['people_on_it']), (i,len(ns))
    all_names.update(ns)
    if i in ['S16','S11']:
        assert len(all_names)==int(pages[-1]['people_so_far'])
        print(subset.index(i)+1,'rosters,',len(all_names),'distinct names')
metr=lines('S18')
m=all_names.intersection(metr)
assert m<=ev
roles=Counter(metr[metr.index(k)+1] for k in m)
print('METR',roles)
assert sorted(roles.values())==[1,1,1,2,3]
arc=norm(' '.join(lines('S17')))
assert sum(n in arc for n in all_names)==6
assert len(all_names.intersection(lines('S19')))==2
assert len(all_names.intersection(lines('S33')))==1
states=[n.get_text(strip=True) for n in html('S35').select('tr td:first-child')]
assert len(set(states))==10
trust=norm(' '.join(lines('S22')))
spin=norm(' '.join(lines('S24')))
policy=src/'S23'
original('S23')
def pdf(command,*flags):
    return subprocess.check_output([command,'-f','1','-l','1',*flags,str(policy),*(['-'] if command=='pdftotext' else [])])
bb=ET.fromstring(pdf('pdftotext','-bbox'))
tokens=list(bb.iterfind('.//{*}word'))
words=[w.text for w in tokens]
j=words.index('thank')-1
clip=tokens[j:j+len(q['Q4'].split())]
assert ' '.join(w.text for w in clip)==q['Q4']
assert 'Effective September 19, 2023' in ' '.join(words)
# Crops from the same two lines, further split only at word boundaries for legibility.
scale=8
x0,y0=400,3200
region=Image.open(io.BytesIO(pdf('pdftoppm','-r',str(scale*72),'-x',str(x0),'-y',str(y0),'-W','4000','-H','320','-png','-singlefile'))).convert('RGB')
def box(w):
    return [round(float(w.attrib[k])*scale)-o for k,o in zip(['xMin','yMin','xMax','yMax'],[x0,y0,x0,y0])]
out=[]
for k,(a,b) in enumerate([(0,4),(4,8),(8,11),(11,len(clip))],1):
    l,t,_,_=box(clip[a])
    _,_,r,u=box(clip[b-1])
    assert box(clip[b-1])[1]==t
    strip=region.crop((l-8,t,r+8,u))
    file=f'policy-{k}.png'
    strip.save(tab/file)
    out.append([file,'S23',bb.find('.//{*}page') is not None and 1,' '.join(w.text for w in clip[a:b]),
                max(0,box(clip[max(2,a)])[0]-l+4) if a<9 else 0,
                box(clip[min(b,9)-1])[2]-l+12 if a<9 else 0,hashlib.sha256((tab/file).read_bytes()).hexdigest()])
def write(file,h,rows):
    with (tab/file).open('w',encoding='utf8') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(h.split()); w.writerows(rows)
write('strips.tsv','file source page words mark_from mark_to sha256',out)
def take(paper,phrase):
    start=paper.index(phrase)
    return paper[start:start+len(phrase)]
e=[
    ('roster','S1',take(norm(' '.join(lines('S1'))),'Paul Christiano')),
    ('trust','S22',take(trust,'The initial Trustees are:')+' … '+take(trust,q['Q1'])),
    ('policy','S23',q['Q4']),
    ('split','S24',take(spin,'ARC Evals is spinning out from ARC')),
    ('stay','S24',take(spin,q['Q6'])),
    ('authority','S22',take(trust,'authority to select and remove a portion of our Board')),
    ('back','S27',take(norm(' '.join(lines('S27'))),"I've returned to the Alignment Research Center (ARC) as executive director.")),
    ('board','S28',take(norm(' '.join(lines('S28'))),'appointment of Paul Christiano to the OpenAI Foundation Board')),
    ('states','S35',', '.join(dict.fromkeys(states)))]
write('excerpts.tsv','id source words',e)
