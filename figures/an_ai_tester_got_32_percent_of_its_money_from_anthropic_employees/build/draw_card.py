"""Render the draft from the checked tables. Use --write to save the card and previews."""
from functools import lru_cache
from pathlib import Path
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'build'))
from make_tables import read
PAPER,INK,SEC,MUT,LINE,SOFT='#faf9f5','#141413','#4a4843','#706c63','#e1dcd0','#eeebe2'
RED,GREEN,REST,YELLOW='#9a3e20','#2f6b4a','#d6d0c1','#ffe185'
SERIF,SANS='newsreader','inter'
W,H,L,R=3000,3750,104,2896
SPLIT=read('split')
FIELD=read('field')
TESTS=read('tests')
C={r['part']:r['text'] for r in read('captions')}
Q=next(r['words'] for r in read('quotations') if r['id']=='Q2')
TITLE=C['headline']
@lru_cache(None)
def font(family,size,weight):
    f=ImageFont.truetype(str(ROOT/'build'/'fonts'/(family+'.woff2')),size)
    f.set_variation_by_axes([weight if a['name']==b'Weight' else a['maximum'] for a in f.get_variation_axes()])
    return f

def draw():
    im=Image.new('RGB',(W,H),PAPER)
    d=ImageDraw.Draw(im)
    boxes=[]
    rules=[]
    sizes=[]
    def rule(y,col=LINE,width=3):
        rules.append((y,width))
        d.line((L,y,R,y),fill=col,width=width)
    def put(x,y,t,size,w=500,col=INK,face=SANS,align='l',width=None,small=48,mark=''):
        # y denotes the baseline. Fit by measured advances, then check the actual ink.
        while True:
            f=font(face,size,w)
            length=d.textlength(t,font=f)
            if not width or length<=width:break
            size-=1
            if size<small:raise ValueError((t,width,length))
        x=round(x-length*{'l':0,'c':.5,'r':1}[align])
        a,b,c,e=d.textbbox((x,y),t,font=f,anchor='ls')
        if min(a,b)<0 or c>W or e>H:raise ValueError(('edge',t))
        for i,j,k,h,text in boxes:
            if min(c,k)>max(a,i)+3 and min(e,h)>max(b,j)+3:
                raise ValueError(('collision',text,t))
        sizes.append(size)
        boxes.append((a,b,c,e,t))
        if mark and mark in t:
            start=x+d.textlength(t[:t.index(mark)],font=f)
            end=start+d.textlength(mark,font=f)
            d.rectangle((start-4,b-3,end+4,e+3),fill=YELLOW)
        d.text((x,y),t,font=f,fill=col,anchor='ls')
        return x+length
    def panel(index,y,title,side=''):
        put(L,y,str(index),81,730)
        end=put(L+100,y,title,81,720,width=R-L-100)
        if side:put(R,y,side,54,530,SEC,align='r',width=R-end-56,small=44)
    head,tail=TITLE.split(' from ')
    put(L,161,head,171,650,INK,SERIF,width=R-L)
    put(L,346,'from '+tail,174,650,RED,SERIF,width=R-L)
    put(L,470,C['deck'],75,515,SEC,width=R-L)
    rule(525,INK,5)
    panel(1,628,C['funds'])
    x=L
    cum=0
    for i,(r,fill,col,center) in enumerate(zip(SPLIT,[RED,GREEN,REST],[RED,GREEN,SEC],[550,1500,2450])):
        cum+=int(r['percent'])
        end=L+round((R-L)*cum/100)
        d.rectangle((x,672,end-1,818),fill=fill)
        mid=round((x+end)/2)
        put(mid,785 if i!=1 else 776,r['percent']+'%',109,735,PAPER if i<2 else INK,SANS,'c',end-x-24)
        d.line([(mid,819),(mid,837),(center,871),(center,893)],fill=col,width=4)
        put(center,962,r['whose'][0].upper()+r['whose'][1:],74,670,col,SANS,'c')
        put(center,1066,r['label'],92,635,col,SERIF,'c',891)
        x=end
    rule(1140,INK,5)
    panel(2,1244,C['compare'],C['measure'])
    X=1190
    for i,r in enumerate(FIELD):
        y=1341+78*i
        if i==0:d.rectangle((L-14,y-57,R+14,y+19),fill=SOFT)
        else:rule(y-57)
        put(L,y,r['tester'],65,690 if i==0 else 610,width=X-L-60)
        note=r['finding']
        if i==0:
            first,second=note.split(', ')
            end=put(X,y,first+', ',66,685,RED)
            put(end,y,second,66,685,GREEN)
        else:
            missing=note=='no number found'
            put(X,y,note,65,475 if missing else 500,MUT if missing else INK,width=R-X)
    rule(2531)
    put(L,2599,C['refusal'],57,495,SEC,width=R-L)
    rule(2659,INK,5)
    panel(3,2758,C['proof'],C['credit'])
    quote=Q[Q.index(FIELD[0]['tester']):]
    a,b=quote.split(' from the personal holdings of ',1)
    b,c=b.split(' and ',1)
    c,h=c.split(', all as ',1)
    h,k=h.split('. ',1)
    lines=['“'+a+' from the personal holdings of '+b+' and',c+', all as '+h+'.',k+'”']
    assert ' '.join(lines)=='“'+quote+'”'
    fs=75
    while max(d.textlength(t,font=font(SERIF,fs,500)) for t in lines)>R-L-24:fs-=1
    assert fs>=48
    for i,t in enumerate(lines):
        put(L+7,2858+79*i,t,fs,500,INK,SERIF,mark=c)
    rule(3080,INK,5)
    panel(4,3180,C['reports'],C['report_credit'])
    for i,r in enumerate(TESTS):
        y=3274+71*i
        if i:rule(y-52)
        put(L,y,r['published'],56,650,SEC)
        put(565,y,r['finding'],59,485,width=R-565)
    rule(3600,INK,5)
    put(L,3666,C['effect']+' '+C['caution'],49,565,SEC,width=R-L,small=40)
    put(L,3724,C['sources'],51,510,SEC,width=R-L,small=40)
    for y,thickness in rules:
        for a,b,c,e,t in boxes:
            if b-thickness//2<=y<=e+thickness//2:
                raise ValueError(('rule touches text',y,t))
    print('Smallest type:',min(sizes),'px')
    print(sum(len(z[-1].split()) for z in boxes),'words and labels')
    return im

def difference(im):
    with Image.open(ROOT/'CARD.png') as f:
        old=f.convert('RGB')
    if old.size!=im.size:return W*H
    r,g,b=ImageChops.difference(old,im).split()
    return W*H-ImageChops.lighter(ImageChops.lighter(r,g),b).histogram()[0]

if __name__=='__main__':
    card=draw()
    if '--write' in sys.argv:
        card.save(ROOT/'CARD.png')
        for n in [390,1000]:
            card.resize((n,round(n*H/W)),Image.Resampling.LANCZOS).save(ROOT/f'preview{n}.png')
    else:
        n=difference(card)
        print(n,'pixels differ')
        sys.exit(1 if n else 0)
