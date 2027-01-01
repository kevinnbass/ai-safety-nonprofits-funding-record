"""Redraw the ranked card from the entry's tables. Use --write to save it."""
import sys
import math
from pathlib import Path
from collections import defaultdict
from datetime import date
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageChops
O = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(O/'build'))
import compute

W, H, M = 3000, 3750, 94
PAPER, INK, SEC, MUT, HAIR = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0'
GREEN, RUST, MAT, MARK = '#2f6b4a', '#9a3e20', '#eeebe2', '#ffe18b'
FONTS = ('inter.woff2','newsreader.woff2')
BODY, DATA, HEAD = 50, 48, 62
PREVIEWS = (390,1000)

G = sorted(compute.table('groups.tsv'),key=lambda r:-int(r['took_in']))
R = compute.table('returns.tsv')
S = [r for r in compute.table('results.tsv') if r['returns'].startswith('all')]
care,strict = [next(r for r in S if r['rule']==k) for k in ('careful','strict')]
E = defaultdict(dict)
for r in compute.table('evidence.tsv'):
    E[r['source']][r['field']]=r['value']
p, first, second = E['S250'],E['S344'],E['S343']
def usd(n):
    return f'${int(n):,}'

def numbers():
    return tuple(int(care[k]) for k in ['groups','took_in','giver_named','no_giver_named'])

n,total,yes,no = numbers()
TITLE = (f'Nearly ${round(no/1e7)*10} million in AI safety money','has no giver’s name.')
start,end = date.fromisoformat(min(r['period_begin'] for r in R)),date.fromisoformat(max(r['period_end'] for r in R))
sub = f'{n} AI safety and policy groups   ·   {len(R)} tax returns   ·   {start:%b}. {start.year}–{end:%B %Y}   ·   Contributions less government grants'
event1,event2=[date.fromisoformat(x['date']) for x in [first,second]]
pfa=first['beneficiary']
pyear, = {r['period_end'][:4] for r in R if r['group']==pfa}
tarbell=E['S129']['group'].split()[0]
extra=int(E['S345']['contributions'])-int(E['S129']['contributions'])
foot = [
    f'Leaving names off public returns is generally legal. The {E["S339"]["excluded"]}, which names its biggest giver, is excluded.',
    f'{pfa}’s row covers {pyear} only. {first["company"]} announced {first["amount"]} on {event1:%b}. {event1.day}, {event1.year}, and another {second["amount"]} on {event2:%B} {event2.day}.',
    f'{first["company"]} says the money can’t be used to influence elections. {tarbell}’s amendment would add {usd(extra)} to named funds.',
    'Sources include IRS returns of the groups and their payers, funders’ grant lists, group websites and '+first['company']+'’s announcements.'
]
stamp = date.fromisoformat(p['date'])
doc = f'{p["payer"]}   ·   Form {p["form"]}, Schedule {p["schedule"]}'
period = f'{date.fromisoformat(p["start"]):%B %Y}–{date.fromisoformat(p["end"]):%B %Y}'
filing = f'{period}   ·   XML excerpt   ·   {stamp:%B} {stamp.day}, {stamp.year}'
fathom, = [r for r in G if r['group']=='Fathom']
leader=max(G,key=lambda r:int(r['no_giver_named']))
finding=f"{leader['group'].split()[0]} had the most money with no giver’s name"
proof = 'The trust’s return omits the giver’s name'
summary = f'47 groups: no name for {care["share"]}'
split = (n+1)//2
zoom = 10 ** int(math.log10(int(G[0]['took_in'])/int(G[split]['took_in'])))

def short(t):
    if t.endswith('(AVERI)'):
        return t.split('(')[1][:-1]
    if t==p['group']:
        return ' '.join(t.split()[:2])
    if t.startswith(('Machine Intelligence','Americans for Responsible')):
        return ''.join(w[0] for w in t.split() if w!='for')
    if t.startswith('Cambridge Boston'):
        return ' '.join(t.split()[:3])
    if t.startswith('Encode ('):
        return t.split('(')[1][:-1] if t.split('(')[1].startswith('Encode') else t.replace(' (',' ').strip(')').replace('Foundation','Fdn.')
    return (t.replace('Initiative','Init.').replace('Center for Responsible','Ctr. for Responsible')
             .replace('Responsible Innovation','Responsible Innov.').replace('Center for AI Safety Action','Ctr. for AI Safety Action')
             .replace('Center for AI Journalism','Ctr. for AI Journalism')
)

@lru_cache(None)
def font(size,weight=550,serif=False):
    f=ImageFont.truetype(str(O/'build'/'fonts'/FONTS[serif]),size)
    f.set_variation_by_axes([weight,72] if serif else [32,weight])
    return f

def draw():
    im=Image.new('RGB',(W,H),PAPER)
    d=ImageDraw.Draw(im)
    boxes=[]
    def rect(x,y,w,h,c):
        if w>0 and h>0:
            d.rectangle((x,y,x+w-1,y+h-1),fill=c)
    def rule(x,y,w,c=HAIR,h=3):
        rect(x,y,w,h,c)
    def label(x,y,t,s=BODY,w=550,c=INK,width=None,right=False,serif=False,num=False,mark=False,minimum=40,baseline=None):
        features=['tnum'] if num else []
        while True:
            f=font(s,w,serif)
            l,top,r,bottom=d.textbbox((0,0),t,font=f,features=features,anchor='ls')
            if not width or r-l<=width:break
            s-=1
            if s<minimum:raise ValueError((t,width,r-l))
        base=baseline if baseline else round(y-(top+bottom)/2)
        left=x-(r if right else l)
        bounds=(left+l,base+top,left+r,base+bottom)
        assert s>=40 and bounds[0]>=M-4 and bounds[2]<=W-M+4 and bounds[1]>=0 and bounds[3]<H,(t,bounds)
        for word,(xl,yt,xr,yb) in boxes:
            assert bounds[2]<=xl or bounds[0]>=xr or bounds[3]<=yt or bounds[1]>=yb, (t,word)
        boxes.append((t,bounds))
        if mark:rect(bounds[0]-9,bounds[1]-3,r-l+18,bottom-top+8,MARK)
        d.text((left,base),t,font=f,fill=c,features=features,anchor='ls')
        return bounds
    def bar(x,y,width,h,cut,thick):
        rect(x,y,cut,h,GREEN)
        if cut<width:
            rect(x+cut,y,width-cut,h,RUST)
            rect(x+cut+thick,y+thick,width-cut-2*thick,h-2*thick,PAPER)
    B=W-2*M
    label(M,104,TITLE[0],182,645,width=B,serif=True)
    label(M,289,TITLE[1],185,660,RUST,B,serif=True)
    label(M,433,sub,57,550,SEC,B)
    rule(M,490,B,INK,5)
    label(M,555,'1   '+finding,HEAD,745,width=1510)
    rect(1640,536,98,37,GREEN)
    label(1760,555,'Giver named',55,660,GREEN)
    bar(2230,536,98,37,0,6)
    label(2352,555,'No name found',55,660,RUST)
    gap=72
    col=(B-gap)//2
    rule(M,610,col)
    rule(M+col+gap,610,col)
    rect(W//2-1,619,3,2140,HAIR)
    y0,pitch=705,86
    for j,rows in enumerate((G[:split],G[split:])):
        x=M+j*(col+gap)
        full=x+col
        totalx=full-350
        namex=x+69
        width=totalx-namex
        first_rank=1+j*split
        last=first_rank+len(rows)-1
        text=f'Ranks {first_rank}–{last}   ·   Bars at {zoom if j else 1}×'
        label(x,650,text,50,710,INK,685)
        label(totalx,650,'Took in ($)',48,630,SEC,right=True)
        label(full,650,'No name',48,690,RUST,right=True)
        rule(x,687,col)
        for i,r in enumerate(rows):
            y=y0+pitch*i
            a,b,u=[int(r[k]) for k in ['took_in','giver_named','no_giver_named']]
            assert a==b+u
            label(namex-14,y+18,str(i+first_rank),42,540,MUT,right=True,num=True,baseline=y+34)
            block=label(totalx,y+18,usd(a)[1:],DATA,535,SEC,right=True,num=True,baseline=y+35)
            name=label(namex,y+18,short(r['group']),BODY,630,INK,block[0]-namex-20,minimum=48,baseline=y+35)
            if r==fathom:
                label(name[2]+30,y+18,usd(b)+' named',48,660,GREEN,block[0]-name[2]-50,minimum=48,baseline=y+35)
            label(full,y+18,usd(u),50,680,RUST if u else MUT,right=True,num=True,baseline=y+35)
            k=width*(zoom if j else 1)/int(G[0]['took_in'])
            assert round(a*k)<=width and (not b or round(b*k)>0)
            assert name[3]<y+48 and block[3]<y+48
            assert not u or round(a*k)-round(b*k)>10
            bar(namex,y+48,round(a*k),21,round(b*k),5)
        if j:
            y=y0+pitch*len(rows)
            rule(x,y-6,col,INK)
            label(x,y+35,f'All {n} groups',51,740)
            label(totalx-8,y+35,usd(total)[1:],48,725,right=True,num=True)
            label(full,y+35,usd(no),48,725,RUST,right=True,num=True)
    by=2800
    x=M+col+gap
    rule(M,by,col,INK,5)
    rule(x,by,col,INK,5)
    label(M,by+66,'2   '+proof,HEAD,740,width=col)
    label(x,by+66,'3   '+summary,HEAD,740,width=col)
    label(M,by+158,doc,53,655,SEC,col)
    label(M,by+230,filing,48,525,SEC,col)
    rect(M,by+285,col,229,MAT)
    label(M+38,by+345,'“'+p['recipient']+'”',58,670,INK,col-76)
    label(M+38,by+447,'Cash grant',48,510,SEC)
    label(M+298,by+447,usd(p['cash']),63,715,INK,mark=True)
    label(M+767,by+447,'Purpose',48,510,SEC)
    label(M+980,by+447,'“'+p['purpose']+'”',63,715,INK,mark=True)
    label(M,by+546,'One of eight headings for the 18,583 groups on Schedule I.',48,570,SEC,col)
    label(x,by+192,usd(yes),112,665,GREEN,col//2-38,serif=True)
    label(x+col,by+192,usd(no),112,665,RUST,col//2-38,right=True,serif=True)
    label(x,by+292,'Giver named',54,655,GREEN)
    label(x+col,by+292,'No giver’s name',54,655,RUST,right=True)
    bar(x,by+355,col,69,round(col*yes/total),8)
    label(x,by+492,f'The stricter count leaves {usd(strict["no_giver_named"])} without a name.',51,570,SEC,col)
    rule(M,3374,B,INK,5)
    for i,line in enumerate(foot):
        label(M,3446+i*78,line,50,630 if i==0 else 490,INK if i==0 else SEC,B)
    return im

def alt():
    out=[' '.join(TITLE), sub+'.',
         f'1. {finding}. Ranked by contributions. Solid green shows dollars with a giver named. An open rust frame shows the rest. The right column uses '+str(zoom)+' times the scale.',
         'Rank. Group. Total / no giver’s name.']
    for i,r in enumerate(G,1):
        out.append(f"{i}. {r['group']}. {usd(r['took_in'])} / {usd(r['no_giver_named'])}.")
    out.append(f"{fathom['group']} has {usd(fathom['giver_named'])} with a giver named.")
    out.extend([f'2. {proof}. {doc}. {filing}. Recipient “{p["recipient"]}”, cash grant {usd(p["cash"])}, purpose “{p["purpose"]}”. One of eight headings for the 18,583 groups on Schedule I.',
                f'3. {summary} of {usd(total)}. {usd(yes)} named and {usd(no)} without a name. The stricter count leaves {usd(strict["no_giver_named"])} without a name.',*foot])
    return '\n'.join(out)+'\n'

def preview(im,w):
    return im.resize((w,round(w*H/W)),Image.Resampling.LANCZOS)

def difference(im,name='CARD.png'):
    with Image.open(O/name) as old:
        if old.mode!=im.mode or old.size!=im.size:return im.width*im.height
        diff=ImageChops.difference(old,im)
    if not diff.getbbox():return 0
    r,g,b=diff.split()
    return im.width*im.height-ImageChops.lighter(ImageChops.lighter(r,g),b).histogram()[0]

if __name__=='__main__':
    card=draw()
    if '--write' in sys.argv:
        card.save(O/'CARD.png')
        for w in PREVIEWS: preview(card,w).save(O/f'preview{w}.png')
        (O/'ALT.txt').write_text(alt(),encoding='utf8')
        print('card written',card.size)
    else:
        diff=difference(card)
        print(diff,'pixels differ')
        print('card: FAIL' if diff else 'card: PASS')
        sys.exit(bool(diff))
