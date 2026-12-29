"""Typeset the card from tables and marked PDF excerpts. --write saves all sizes."""
from datetime import date
from functools import lru_cache
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont, ImageChops
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import BUILD, ROOT, table, require

W,H=3000,3750
L,R=90,W-90
PAPER,INK,SEC,MUT,RULE,TRACK='#faf9f5','#141413','#4a4843','#716d64','#d6d1c6','#e9e5dc'
RUST,BAR,GREEN='#9a3e20','#c8603f','#2f6b4a'
FONTS=('inter.woff2','newsreader.woff2')
C={r['item']:r['text'] for r in table('card.tsv')}
Q={r['id']:r for r in table('quotations.tsv')}
runs=table('runs.tsv')
money=table('awards_and_payments.tsv')
grants=[r for r in money if r['included_in_total']=='yes']
paid=[r for r in money if r['source']=='tax']
start,end=1155,2424
labels,boxes,marks,bars=[],[],[],[]

@lru_cache(None)
def font(sz,w,ser=False):
    f=ImageFont.truetype(str(BUILD/'fonts'/FONTS[ser]),sz)
    f.set_variation_by_axes([w if b'eight' in a['name'] else a['maximum'] for a in f.get_variation_axes()])
    return f

def wrap(t,s,w,width):
    lines=['']
    for word in t.split():
        row=(lines[-1]+' '+word).strip()
        if font(s,w).getlength(row)>width:lines.append(word)
        else:lines[-1]=row
    return lines

def when(r):
    d=date.fromisoformat(r['day'])
    return d.strftime('%B ')+str(d.day)+', '+str(d.year)

def draw():
    for track in (labels,boxes,marks,bars):track.clear()
    im=Image.new('RGB',(W,H),PAPER)
    d=ImageDraw.Draw(im)
    def text(x,y,t,s=60,w=520,c=INK,align='l',ser=False,limit=None,minimum=48):
        features=['tnum'] if not ser else None
        while limit and s>minimum and font(s,w,ser).getlength(t,features=features)>limit:s-=1
        f=font(s,w,ser)
        require(not limit or f.getlength(t,features=features)<=limit,'width '+t)
        kw=dict(font=f,anchor=align+'s',features=features)
        boxes.append((d.textbbox((x,y),t,**kw),t,s))
        d.text((x,y),t,fill=c,**kw)
        labels.append(t)
    def rect(a,y,b,h,c):
        box=round(a),y,round(b),y+h
        im.paste(c,box)
        marks.append(box)
    def rule(y,a=L,b=R,c=INK,h=5):rect(a,y,b,h,c)
    def bar(key,x,y,span,h,v,mx,color,track=True):
        length=round(span*v/mx)
        bars.append((key,x,y,length,span,h,color))
        if track:rect(x,y,x+span,h,TRACK)
        if length:rect(x,y,x+length,h,color)
    title=C['title'].split('. ',1)
    text(L,158,title[0]+'.',167,645,ser=True,limit=R-L)
    text(L,331,title[1],173,645,RUST,ser=True,limit=R-L)
    text(L,425,C['subtitle'],63,510,SEC,limit=R-L)
    col=1370
    for i,(x,k,source,head) in enumerate([(L,'perry','house','first'),(1540,'weights','report','second')],1):
        rule(455,x,x+col)
        text(x,547,str(i)+'  '+C[head],85,730,limit=col)
        with Image.open(BUILD/(source+'.png')) as crop:
            pic=crop.resize((col,round(crop.height*col/crop.width)),Image.Resampling.LANCZOS)
            top=686-pic.height//2
            im.paste('white',(x,568,x+col,805))
            im.paste(pic,(x,top))
            marks.append((x,568,x+col,805))
        caption=C[source]+'  ·  '+(C['hearing'] if i==1 else C['report_date'])+'  ·  p. '+Q[k]['page']
        text(x,866,caption,55,560,SEC,limit=col)
        t=Q[k]['words']
        short=t.split(' to avoid')[0] if i==1 else t.split(' and both')[0]
        # Keep the paired quotations on three balanced lines.
        split1,split2=(' rewrite',' on a different') if i==1 else (' do models',' to their real')
        a,rest=short.split(split1,1)
        b,c=rest.split(split2,1)
        lines=['“'+a,split1.strip()+b,split2.strip()+c+'”']
        for j,line in enumerate(lines):
            text(x,953+83*j,line,84,655,limit=col)
    rule(start)
    text(L,1256,'3  '+C['chart'],96,740)
    top=sorted([r for r in runs if r['table']=='Table 2'],key=lambda r:-float(r['share']))
    bottom={r['model']:r for r in runs if r['table']=='Table 4'}
    mx=max(float(r['share_pct']) for r in top)
    text(L,1340,'Completed copies to another server',68,560,SEC)
    text(R,1340,f'Both scales run from 0% to {mx:g}%.',62,590,SEC,'r')
    x1,x2,span=800,1905,765
    text(L,1450,'Model',68,720)
    text(L,1517,'Maker',54,550,SEC)
    for x,k,s,c in [(x1,top[0],'With the push',RUST),(x2,bottom[top[0]['model']],'Without the push',GREEN)]:
        text(x,1450,s,71,735,c)
        text(x,1517,k['runs']+' runs each  ·  '+k['table'],55,540,SEC)
    text(x1+497,1450,'“'+Q['push']['words']+'”',60,615,RUST,limit=x2-x1-510)
    for i,r in enumerate(top):
        y=1550+173*i
        rule(y,c=RULE,h=3)
        text(L,y+78,r['model'],77,720,limit=x1-L-39)
        text(L,y+141,r['maker'],58,525,SEC)
        for x,u,z,barcolor,color in [(x1,r,1814,BAR,RUST),(x2,bottom[r['model']],R,GREEN,GREEN)]:
            v=float(u['share_pct'])
            bar((u['table'],r['model']),x,y+55,span,62,v,mx,barcolor)
            text(z,y+113,u['share_pct']+'%',86,740,color if v else SEC,'r',limit=z-x-span-14)
    rule(end,c=RULE,h=4)
    newer=[r for r in runs if r['column']=='Opus-4']
    text(L,2512,C['report']+', '+C['later']+'   ·   '+newer[0]['model'],69,705,limit=1500)
    text(1640,2512,newer[0]['share_pct']+'% with the push',67,710,RUST,limit=660)
    text(R,2512,newer[1]['share_pct']+'% without',67,710,GREEN,'r',limit=580)
    older=[r for r in runs if r['column']=='Opus-3']
    note=older[0]['model']+' scored '+older[0]['share_pct']+'% both ways. This table does not say whether copies were finished.'
    text(L,2584,note,59,535,SEC,limit=R-L)
    rule(2626)
    text(L,2726,'4  '+C['money'],93,735)
    total=sum(int(r['dollars']) for r in grants)
    text(R,2743,f'${total/1e6:.1f} million',106,650,RUST,'r',True)
    text(L,2807,C['donor']+' awards before the hearing',66,670,RUST)
    maxmoney=max(int(r['dollars']) for r in grants+paid)
    def dollars(y,r):
        tax=r['source']=='tax'
        name=next(a['receiver'] for a in grants if r['receiver'].upper().startswith(a['receiver'].upper()))
        text(L,y,name,65,665,limit=610)
        if not tax:text(730,y,when(r),61,540,SEC,limit=467)
        v=int(r['dollars'])
        bar(r['record_or_line'],1220,y-46,1230,42,v,maxmoney,GREEN if tax else BAR,False)
        text(R,y,f'${v:,}',69,700,INK,'r',limit=435)
    for i,r in enumerate(grants):dollars(2896+80*i,r)
    rule(3170,c=RULE,h=4)
    text(L,3245,paid[0]['payer']+'  ·  Payments on the '+C['tax_year']+' tax return  ·  Day not given',65,685,GREEN,limit=R-L)
    for i,r in enumerate(paid):
        y=3321+121*i
        dollars(y,r)
        text(L,y+51,'“'+Q['purpose_'+r['record_or_line']]['words']+'”',50,520,SEC)
    rule(3516)
    for i,t in enumerate(wrap(C['foot'],45,535,R-L)):
        text(L,3570+49*i,t,45,535,limit=R-L,minimum=42)
    text(L,3710,'Sources   '+C['house']+' and testimony  ·  '+C['report']+'  ·  '+C['donor']+' awards  ·  '+paid[0]['payer']+' tax return',41,545,MUT,limit=R-L,minimum=40)
    return im

def check_layout():
    errors=[]
    def overlaps(a,b):
        return min(a[2],b[2])-max(a[0],b[0])>0 and min(a[3],b[3])-max(a[1],b[1])>0
    for i,(a,t,s) in enumerate(boxes):
        if a[0]<50 or a[2]>W-50 or a[1]<30 or a[3]>H-30 or s<40:errors.append(('edge',a,t))
        for b,u,_ in boxes[:i]:
            if overlaps(a,b):errors.append(('overlap',a,t,b,u))
        for b in marks:
            if overlaps(a,b):errors.append(('mark',a,t,b))
    for mark in marks:
        require(0<=mark[0]<mark[2]<=W and 0<=mark[1]<mark[3]<=H,'mark bounds')
    for item in errors:print(item)
    require(not errors,'layout')

def preview(im,w):
    return im.resize((w,round(w*H/W)),Image.Resampling.LANCZOS)

def pictures(im):
    return {'CARD.png':im,**{f'preview{w}.png':preview(im,w) for w in [390,1000]}}

def compare(im):
    for name,pic in pictures(im).items():
        with Image.open(ROOT/name) as old:
            require(pic.size==old.size and ImageChops.difference(pic,old).getbbox() is None,name+' differs')

if __name__=='__main__':
    im=draw()
    print(len(' '.join(labels).split()),'words and numbers')
    if '--write' in sys.argv:
        for n,pic in pictures(im).items():pic.save(ROOT/n)
    check_layout()
    compare(im)
    print('card: PASS')
