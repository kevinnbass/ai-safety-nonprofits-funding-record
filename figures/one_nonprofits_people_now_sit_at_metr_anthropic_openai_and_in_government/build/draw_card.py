"""Rebuild with --write, otherwise compare all pixels. No network access."""
import csv,sys
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageChops
O=Path(__file__).resolve().parents[1]
T=O/'tables'
W,H,M=3000,3740,112
PAPER,INK,SEC,MUT,HAIR='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0'
RUST,RED,BAND='#9a3e20','#c8603f','#db9579'
GREEN,LEAF='#2f6b4a','#7ca88d'
GREY,FADE,YELLOW='#b9b4a7','#dcd8cd','#ffe382'
SERIF,SANS='newsreader.woff2','inter.woff2'
def rows(name):
    with (T/(name+'.tsv')).open(encoding='utf8') as h:
        return list(csv.DictReader(h,delimiter='\t'))
C={r['key']:r['text'] for r in rows('card')}
FLOW,PROOF,STEPS,STRIPS=map(rows,['flow','passages','timeline','strips'])
TITLE=C['title_left']+' '+C['title_right']
def words():
    return ' '.join([v for k,v in C.items() if k!='note_refs']+[r['people']+' '+r['label']+' '+r['detail'] for r in FLOW]+
        [r['heading']+' '+r['paper']+' '+r['text']+' '+r['context'] for r in PROOF]+
        [r['month']+' '+r['event'] for r in STEPS])
def word_count():
    return sum(any(c.isalnum() for c in w) for w in words().split())+len(['flow','day','timeline'])
@lru_cache(None)
def font(size,bold=500,face=SANS):
    assert size>=40
    f=ImageFont.truetype(str(O/'build/fonts'/face),size)
    f.set_variation_by_axes([bold if b'eight' in v['name'] else v['maximum'] for v in f.get_variation_axes()])
    return f
def wrap(t,w,f):
    lines=[]
    for token in t.split():
        if not lines or f.getlength(lines[-1]+' '+token)>w: lines.append(token)
        else: lines[-1]+=' '+token
    return lines
def fit(t,w,size,weight,face=SANS,minimum=48):
    while size>minimum and font(size,weight,face).getlength(t)>w: size-=1
    if font(size,weight,face).getlength(t)>w: raise ValueError((t,size,w))
    return size
def draw():
    im=Image.new('RGB',(W,H),PAPER)
    d=ImageDraw.Draw(im)
    def line(y,x=M,x2=W-M,col=HAIR,w=4):
        d.line((x,y,x2,y),fill=col,width=w)
    def say(x,y,t,size,b=500,color=INK,face=SANS,anchor='ls',limit=W-M+5):
        f=font(size,b,face)
        l,u,r,v=d.textbbox((x,y),t,font=f,anchor=anchor)
        if l<M-13 or r>limit or u<0 or v>H:raise ValueError((t,l,u,r,v,limit))
        d.text((x,y),t,font=f,fill=color,anchor=anchor)
        return f.getlength(t)
    def section(y,i,key):
        line(y,col=INK,w=5)
        say(M,y+80,str(i),72,800)
        txt=C[key]
        say(M+100,y+80,txt,fit(txt,W-2*M-100,74,740),740)
    left,first=C['title_left'],C['title_right'].split(', ',1)[0]+','
    last=C['title_right'][len(first)+1:]
    sz=fit(left+' '+first,W-2*M,185,660,SERIF)
    dx=say(M,162,left+' ',sz,660,INK,SERIF)
    say(M+dx,162,first,sz,660,RUST,SERIF)
    say(M,162+sz,last,sz,660,RUST,SERIF)
    say(M,406,C['subtitle'],fit(C['subtitle'],W-2*M,67,470),470,SEC)
    section(450,1,'flow')
    # One equal-width path per person. Terminal strips group the paths by destination.
    x1=1110
    unit=24
    gaps=[89,135,162,165,145,65,80,0]
    total=int(C['total'])
    h=unit*total+sum(gaps)
    y0=573
    k=3
    canvas=Image.new('RGB',((x1+22)*k,(h+2)*k),PAPER)
    pen=ImageDraw.Draw(canvas)
    def point(x,y):return (round(x*k),round(y*k))
    y1=sum(gaps)/2
    right=0
    def easing(t):
        t=max(0,(t-.29)/.71)
        return t**3*(10-15*t+6*t*t)
    curve=[(19+(x1-19)*i/320,easing(i/320)) for i in range(321)]
    for ix,row in enumerate(FLOW):
        count=int(row['people'])
        rust=ix<3
        for j,person in enumerate(row['rows'].split(',')):
            green=ix==5 or person in C['note_refs'].split(',')
            c=LEAF if green else BAND if rust else FADE if ix==7 else GREY
            path=[(x,y1+(right-y1)*t+j*unit) for x,t in curve]
            pen.polygon([point(x,y+1) for x,y in path]+[point(x,y+unit-1) for x,y in reversed(path)],fill=c)
            end=GREEN if green else RED if rust else GREY if ix==7 else MUT
            pen.rectangle([point(x1,right+unit*j),point(x1+20,right+unit*(j+1))],fill=end)
        cy=round(y0+right+unit*count/2)
        col=RUST if rust else GREEN if ix in (3,5) else SEC
        say(M+x1+237,cy+44,row['people'],134,640,col,SERIF,'rs')
        xt=M+x1+290
        avail=W-M-xt
        say(xt,cy-9,row['label'],fit(row['label'],avail,79,710),710)
        say(xt,cy+58,row['detail'],fit(row['detail'],avail,57,460),460,SEC)
        y1+=unit*count
        right+=unit*count+gaps[ix]
        if ix<len(FLOW)-1:
            next_center=y0+right+unit*int(FLOW[ix+1]['people'])/2
            line((cy+next_center)//2,M+x1+58)
    pen.rectangle([point(0,y1-unit*total),point(19,y1)],fill=INK)
    im.paste(canvas.resize((x1+22,h+2),Image.Resampling.LANCZOS),(M,y0))
    say(M,761,C['total'],217,635,INK,SERIF)
    say(M,841,C['origin'],61,720)
    for j,t in enumerate(wrap(C['who'],405,font(49,470))):
        say(M,906+55*j,t,49,470,SEC)
    say(M,2010,C['overlap'],65,750,GREEN)
    for j,t in enumerate(wrap(C['note'],553,font(49,500))):
        say(M,2082+58*j,t,49,500,SEC)
    section(2328,2,'day')
    cols=[(M,822),(1008,952),(2035,853)]
    for i,(r,(x,w)) in enumerate(zip(PROOF,cols)):
        if i:d.line((x-38,2450,x-38,2950),fill=HAIR,width=4)
        say(x,2485,r['heading'],fit(r['heading'],w,61,740),740)
        say(x,2544,r['paper'],fit(r['paper'],w,48,520),520,SEC)
        if i==1:
            for j,z in enumerate(STRIPS):
                strip=Image.open(T/z['file']).convert('RGB')
                bg=Image.new('RGB',strip.size,PAPER)
                if int(z['mark_to']):
                    ImageDraw.Draw(bg).rectangle((int(z['mark_from']),0,int(z['mark_to']),bg.height-1),fill=YELLOW)
                piece=ImageChops.multiply(bg,strip)
                im.paste(piece.resize((round(piece.width*.687),round(piece.height*.687)),Image.Resampling.LANCZOS),(x,2575+65*j))
        else:
            if i==0:
                opening,person=r['text'].split(' … ')
                name,desc=person.split(': ')
                lines=['“'+opening+' …',name+': '+desc.split(' Alignment')[0],desc[desc.index('Alignment'):]+'”']
                mark=[None,name,None]
            else:
                title,body=r['text'].split(' | ')
                a,b=title.split(' spinning')
                c,e=body.split(' remain')
                lines=['“'+a,'spinning'+b+'”','“'+c,'remain'+e+'”']
                mark=[None,r['mark'],None,None]
            for j,(t,hl) in enumerate(zip(lines,mark)):
                by=2626+65*j
                if hl:
                    d.rectangle((x-3,by-48,x+font(57,490).getlength(hl)+3,by+8),fill=YELLOW)
                say(x,by,t,57,490,limit=x+w+6)
        for j,t in enumerate(wrap(r['context'],w,font(48,520))):
            say(x,2900+54*j,t,48,520,SEC)
    section(2990,3,'timeline')
    pos=[M,525,1036,1660,2255]
    line(3132,col=GREY,w=5)
    for i,(x,s) in enumerate(zip(pos,STEPS)):
        d.ellipse((x,3116,x+32,3148),fill=INK)
        say(x,3223,s['month'],65,745)
        width=(pos[i+1]-x-45) if i+1<len(pos) else W-M-x
        lines=wrap(s['event'],width,font(51,480))
        if len(lines)>3: raise ValueError(lines)
        for j,t in enumerate(lines):
            say(x,3291+61*j,t,51,480)
    for y,k,b,sz,col in [(3515,'recusal',630,49,INK),(3603,'limit',550,48,SEC),(3656,'limit2',470,46,SEC),(3709,'sources',470,43,SEC)]:
        say(M,y,C[k],fit(C[k],W-2*M,sz,b,minimum=40),b,col)
    line(3552)
    return im
def main(args):
    im=draw()
    print(im.size,word_count(),'words')
    if args==['--write']:
        im.save(O/'CARD.png')
        for n in (390,1000):
            im.resize((n,round(H*n/W)),Image.Resampling.LANCZOS).save(O/f'preview{n}.png')
        return 0
    if args: raise SystemExit(__doc__)
    with Image.open(O/'CARD.png') as old:
        same=im.size==old.size and ImageChops.difference(im,old.convert('RGB')).getbbox() is None
    print('card:', 'PASS' if same else 'FAIL')
    return int(not same)
if __name__=='__main__':sys.exit(main(sys.argv[1:]))
