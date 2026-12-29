"""Typeset the figure from the tables. Run with --write to save all three sizes."""
from pathlib import Path
from datetime import date
from functools import lru_cache
import sys
from PIL import Image, ImageDraw, ImageFont, ImageChops
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import ROOT,table,require,group_stories,straight

W,H=3000,3744
L,R=78,W-78
SOFT,TRACK='#eeebe2','#e8e4db'
PAPER,INK,SEC,MUT,RULE='#faf9f5','#141413','#4a4843','#736f66','#d6d1c6'
RUST,BAR,GREEN,CALM,YELLOW='#9a3e20','#c8603f','#2f6b4a','#9a9589','#ffe486'
FONTS=('inter.woff2','newsreader.woff2')
C={r['item']:r['text'] for r in table('card.tsv')}
Q={r['id']:r['words'] for r in table('quotations.tsv')}

A=[r for r in table('awards.tsv') if r['in_center_total']=='yes']
awards=[]
S=group_stories(table('stories.tsv'))
labels,boxes,marks,bars,dots=[],[],[],[],[]
start,end=485,2824
def group_label(group):
    return next(iter(group.values()))['card_groups']

def money(group):
    return sum(int(r['dollars_before_day']) for r in group.values())

def headline(title,width):
    f=font(48,490)
    if f.getlength(title)<=width:return title
    parts=title.split()
    while f.getlength(' '.join(parts)+'…')>width:parts.pop()
    while parts[-1].isdigit() or parts[-1].lower() in {'at','in','be','top','of','to','the','before','and','is','could','a','an','have','they','kill','using','where'}:
        parts.pop()
    if parts[-1].endswith('—the'):
        parts[-1]=parts[-1].removesuffix('—the')
    return ' '.join(parts).rstrip('.:')+'…'

@lru_cache(None)
def font(sz,weight,serif=False):
    f=ImageFont.truetype(str(ROOT/'build'/'fonts'/FONTS[serif]),sz)
    f.set_variation_by_axes([weight if b'eight' in a['name'] else a['maximum'] for a in f.get_variation_axes()])
    return f

def when(r,short=False):
    d=date.fromisoformat(r['day'])
    m=d.strftime('%b.') if d.month not in (5,6,7) else d.strftime('%B')
    return m.replace('Sep.','Sept.')+f' {d.day}'+('' if short else f', {d.year}')

def wrap(t,s,w,width):
    lines=['']
    for word in t.split():
        candidate=(lines[-1]+' '+word).strip()
        if font(s,w).getlength(candidate)>width:
            lines.append(word)
        else:
            lines[-1]=candidate
    return lines

def draw():
    for track in (labels,boxes,marks,bars,dots,awards):track.clear()
    im=Image.new('RGB',(W,H),PAPER)
    d=ImageDraw.Draw(im)
    def text(x,y,t,s=54,w=520,c=INK,align='l',ser=False,limit=None,mark='',minimum=48):
        while limit and s>minimum and font(s,w,ser).getlength(t)>limit:s-=1
        f=font(s,w,ser)
        require(not limit or f.getlength(t)<=limit,'width '+t)
        features=['tnum'] if t.startswith('$') or t.isdigit() and not ser else None
        box=d.textbbox((x,y),t,font=f,anchor=align+'s',features=features)
        if mark:
            i=t.index(mark)
            a=x+f.getlength(t[:i])
            b=x+f.getlength(t[:i+len(mark)])
            d.rectangle((a-4,y-s*.78,b+4,y+s*.16),fill=YELLOW)
        d.text((x,y),t,font=f,anchor=align+'s',fill=c,features=features)
        labels.append(t)
        boxes.append((box,t,s))
        return f.getlength(t)
    def rect(a,y,b,h,c):
        x0,x1=round(a),round(b)
        im.paste(c,(x0,y,x1,y+h))
        marks.append((x0,y,x1,y+h))
    def hatch(a,y,b,h):
        a,b=round(a),round(b)
        tile=Image.new('RGB',(b-a,h),PAPER)
        lines=ImageDraw.Draw(tile)
        for x in range(-h,b-a,18):
            lines.line((x,h,x+h,0),fill=GREEN,width=8)
        im.paste(tile,(a,y))
        marks.append((a,y,b,y+h))
    def head(x,y,i,k,width):
        text(x,y,str(i)+'  '+C[k],78,745,limit=width)
    def rule(y,a=L,b=R,c=INK,h=5):rect(a,y,b,h,c)
    part,verdict=C['title'].split('. ',1)
    text(L,146,part+'.',150,645,ser=True,limit=R-L)
    text(L,303,verdict,149,645,RUST,ser=True,limit=R-L)
    a,b=C['subtitle'].split(' million. ')
    text(L,395,a+' million.',57,515,SEC,limit=R-L)
    text(L,457,b,57,515,SEC,limit=R-L)
    rule(start)
    head(L,572,1,'first',800)
    text(805,570,'Bars add each group once per story.',51,540,SEC)
    x1,x2,x3,x4,x5,xc=344,805,1580,2130,2800,2890
    text(xc,571,'Told the reader who pays the group',51,690,RUST,'r')
    rect(xc-2,590,xc+2,57,RUST)
    for x,t in [(L,'Day'),(x1,'Newsroom'),(x2,'Headline'),(x3,'Group or groups'),(x4,'Paid or awarded before that day')]:
        text(x,645,t,49,710,SEC if x!=x4 else GREEN,limit=728)
    mx=max(map(money,S))
    width=325
    y=714
    for group in S:
        r=next(iter(group.values()))
        hot=r['group_funder_named']=='yes'
        if hot:
            im.paste(SOFT,(L-14,y-51,R+12,y+82))
        rule(y-51,L,R,RULE,3)
        day=date.fromisoformat(r['day'])
        ds=day.strftime('%b %-d ’%y')
        c=RUST if hot else INK
        text(L,y,ds,48,650 if hot else 505,RUST if hot else SEC)
        text(x1,y,r['card_newsroom'],49,715 if hot else 640,c,limit=x2-x1-22)
        text(x2,y,headline(r['headline'],x3-x2-30),48,490,c)
        text(x3,y,group_label(group),48,615,c,limit=x4-x3-20)
        v=money(group)
        b=x4+width*v/mx
        awarded=sum(int(t['dollars_before_day']) for t in group.values() if t['basis'].startswith('awarded'))
        split=x4+width*(v-awarded)/mx
        bars.append((r['source'],x4,split,b))
        rect(x4,y-30,x4+width,25,TRACK)
        if split>x4:rect(x4,y-30,split,25,GREEN)
        if awarded:hatch(split,y-30,b,25)
        text(x5,y,f'${v:,}',49,665,GREEN,'r')
        radius=23 if hot else 18
        cy=y-17
        dot=(xc-radius,cy-radius,xc+radius,cy+radius)
        d.ellipse(dot,outline=RUST if hot else CALM,width=5,fill=RUST if hot else PAPER)
        marks.append(dot)
        dots.append((r['source'],hot))
        if hot:
            text(x5,y+64,'“'+straight(Q['epoch'])+'”',58,670,RUST,'r')
            y+=67
        y+=66
    rule(y-53,L,R,RULE,3)
    hatch(L,2660,L+76,30)
    text(L+98,2691,C['legend'],48,650,GREEN)
    for i,key in enumerate(('key1','key2')):
        for x,part in zip((L,1180,2010),C[key].split('   ·   '),strict=True):
            short,long=part.split(' = ')
            w=text(x,2744+53*i,short,44,745)
            text(x+w+18,2744+53*i,long,44,510,SEC)
    cut,right=1350,1420
    rule(end,L,cut)
    rule(end,right,R)
    text(L,end+81,'2  '+C['middle'],74,745,limit=cut-L)
    text(right,end+81,'3  '+C['last'],74,745,limit=R-right,mark=Q['shared'])
    largest=max(int(r['dollars']) for r in A)
    total=sum(int(r['dollars']) for r in A)
    text(L,end+158,'Awards from '+C['donor'],53,630,SEC)
    for i,r in enumerate(A):
        y=end+225+73*i
        value=int(r['dollars'])
        text(L,y,when(r),51,570)
        a,b=453,cut-385
        rect(a,y-34,b,29,TRACK)
        edge=a+(b-a)*value/largest
        rect(a,y-34,edge,29,GREEN)
        awards.append((r['record'],a,edge))
        text(cut,y,f'${value:,}',55,680,GREEN,'r')
    rule(end+475,L,cut,RULE,3)
    text(L,end+557,'Together',59,640)
    text(cut,end+557,f'${total/1e6:.1f} million',79,650,GREEN,'r',True)
    text(L,end+618,"It stands first on Tarbell's own list of supporters.",52,560,SEC,limit=cut-L)
    a,b=[r for g in S for r in g.values() if r['source']=='S14']
    text(right,end+158,a['newsroom']+'  ·  '+when(a),52,655,SEC,limit=R-right)
    title=straight(a['headline'])
    for i,t in enumerate(wrap('“'+title+'”',57,615,R-right)):
        text(right,end+232+62*i,t,57,615)
    text(right,end+365,'It names no funder.',54,690)
    year=a['last_return_year_ended'][:4]
    period=b['basis'].split(', ')[1]
    facts=(f"Two sources: {a['group']}, ${int(a['dollars_before_day']):,} from the donor's action fund in {year}, "
           f"and the {b['group']}, awarded ${int(b['dollars_before_day'])/1e6:.1f} million from {period}.")
    for i,t in enumerate(wrap(facts,51,540,R-right)):
        text(right,end+432+59*i,t,51,540)
    text(right,end+618,'Its reporter is a '+C['program']+' fellow.',54,640)
    rule(3470)
    text(L,3530,C['comparison'],47,620,SEC,limit=R-L,minimum=40)
    sentences=C['foot'].split('. ')
    for i,t in enumerate(['. '.join(sentences[:2])+'.',sentences[2]+'.','. '.join(sentences[3:])]):
        text(L,3582+53*i,t,47,520,SEC,limit=R-L,minimum=42)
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
