"""Typeset the figure from the tables. Run with --write to save all three sizes."""
from pathlib import Path
from datetime import date
from functools import lru_cache
import sys
from PIL import Image, ImageDraw, ImageFont, ImageChops
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import ROOT,table,require

W,H=3000,3744
L,R=90,W-90
PAPER,INK,SEC,MUT,RULE='#faf9f5','#141413','#4a4843','#736f66','#d6d1c6'
RUST,BAR,GREEN,CALM,YELLOW='#9a3e20','#c8603f','#2f6b4a','#9a9589','#ffe486'
FONTS=('inter.woff2','newsreader.woff2')
C={r['item']:r['text'] for r in table('card.tsv')}
Q={r['id']:r['words'] for r in table('quotations.tsv')}
A=table('awards.tsv')
P=table('press_releases.tsv')
S=table('worries.tsv')
labels,boxes,marks,bars=[],[],[],[]
start,end=450,2332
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
    for track in (labels,boxes,marks,bars):track.clear()
    im=Image.new('RGB',(W,H),PAPER)
    d=ImageDraw.Draw(im)
    def text(x,y,t,s=54,w=520,c=INK,align='l',ser=False,limit=None,mark='',minimum=48):
        while limit and s>minimum and font(s,w,ser).getlength(t)>limit:s-=1
        f=font(s,w,ser)
        require(not limit or f.getlength(t)<=limit,'width '+t)
        box=d.textbbox((x,y),t,font=f,anchor=align+'s')
        if mark:
            i=t.index(mark)
            a=x+f.getlength(t[:i])
            b=x+f.getlength(t[:i+len(mark)])
            d.rectangle((a-4,y-s*.78,b+4,y+s*.16),fill=YELLOW)
        d.text((x,y),t,font=f,anchor=align+'s',fill=c)
        labels.append(t)
        boxes.append((box,t,s))
        return f.getlength(t)
    def rect(a,y,b,h,c):
        x0,x1=round(a),round(b)
        im.paste(c,(x0,y,x1,y+h))
        marks.append((x0,y,x1,y+h))
    def head(x,y,i,k,width):
        text(x,y,str(i)+'  '+C[k],78,745,limit=width)
    def rule(y,a=L,b=R,c=INK,h=5):rect(a,y,b,h,c)
    def bullet(x,y,t,width):
        rect(x,y-23,x+14,14,MUT)
        text(x+36,y,t,53,485,SEC,limit=width-36)
    title=C['title'].split(' the survey')
    text(L,141,title[0],145,635,INK,ser=True,limit=R-L)
    text(L,285,'the survey'+title[1],141,635,RUST,ser=True,limit=R-L)
    intro=C['subtitle'].split(' for a survey')
    text(L,375,intro[0],54,510,SEC)
    text(L,432,'for a survey'+intro[1],54,510,SEC)
    rule(start)
    head(L,544,1,'first',R-L)
    text(L,626,'“'+Q['question']+'”',67,505,limit=R-L)
    text(L,703,C['scenario_n']+' respondents  ·  '+str(len(S))+' scenarios  ·  '+Q['concern']+' concern',56,660,SEC)
    text(R,703,'In the press releases',56,710,RUST,'r')
    rect(R-635,671,R-561,28,BAR)

    def pct(key,y,v,hot=False,low=0):
        a=L+(R-L)*float(low)/100
        b=L+(R-L)*float(v)/100
        bars.append((key,a,b))
        h=35
        rect(L,y,R,h,'#e8e4db')
        rect(a,y,b,h,BAR if hot else CALM)
    # the journal's 47% has another measure, so it gets no bar beside the others
    printed=[r for r in S if r['share_pct'] and r['measure']!='important concern']
    blank=[r for r in S if r not in printed]
    for i,r in enumerate(printed):
        y=793+138*i
        hot=r['in_releases']=='yes'
        c=RUST if hot else INK
        text(L,y,r['card_label'],65,685 if hot else 545,c,limit=R-L-290)
        text(R,y+1,r['share_pct']+'%',79,740,c,'r')
        pct('worry'+r['item'],y+21,r['share_pct'],hot)
    text(L,1490,'No exact share printed for these '+str(len(blank))+' scenarios',53,715)
    for i,r in enumerate(blank):
        bullet([L,1550][i//3],1549+58*(i%3),r['card_label'],[1410,1360][i//3])
    rule(1701,c=RULE,h=4)
    text(L,1788,'Want AI safety research prioritized more',68,690,RUST)
    text(R,1788,C['priority']+'%',79,740,RUST,'r')
    pct('safety',1814,C['priority'],True)
    text(L,1945,'Good outcomes from superhuman AI are more likely than bad',68,620)
    text(R,1945,C['optimistic']+'%',79,740,INK,'r')
    text(L,2014,f"Of these optimists, {C['subset']}% still gave at least a {C['threshold']}% chance of extremely bad outcomes such as human extinction.",56,570,SEC,limit=R-L)
    pct('optimists',2038,C['optimistic'])
    left,right=Q['risk'].split(' to advanced AI')
    text(L,2164,'“'+left,64,565)
    text(L,2232,'to advanced AI'+right+'”',64,565)
    pct('risk',2257,C['high'],False,C['low'])

    cut=1530
    right=1590
    rule(end,L,cut)
    rule(end,right,R)
    head(L,2414,2,'middle',cut-L)
    text(L,2479,C['senator']+'  ·  '+C['year'],51,660,SEC)
    sentence='“'+P[0]['sentence']+'”'
    lines=wrap(sentence,57,540,cut-L)
    for i,t in enumerate(lines):
        text(L,2553+65*i,t,57,540,mark=next((k+'%' for k in (C['priority'],printed[2]['share_pct']) if k+'%' in t),''))
    y=2553+65*(len(lines)-1)+78
    for r in P:
        rule(y-56,L,cut,RULE,3)
        text(L,y,when(r,True),48,730)
        for t in wrap(r['title'],48,500,cut-306):
            text(306,y,t,48,500)
            y+=54
        y+=17
    n=sum(r['funder_named']=='yes' for r in P)
    text(L,y+10,f'Funder named in the press releases: {n} of {len(P)}. They link to the paper.',48,690,limit=cut-L,minimum=43)

    head(right,2414,3,'last',R-right)
    text(right,2479,C['paper_date']+' paper  ·  Section '+C['section']+', page 25',51,660,SEC)
    first,last=Q['funding'].split(' funded')
    text(right,2547,'“'+first,62,545)
    text(right,2614,'funded'+last+'”',62,610,mark='funded'+last)
    mx=max(int(a['dollars']) for a in A)
    y=2690
    for grantee in sorted({a['grantee'] for a in A}):
        subset=[r for r in A if r['grantee']==grantee]
        total=sum(int(r['dollars']) for r in subset)
        text(right,y,grantee,58,725)
        text(R,y,f'${total/1e6:.1f} million',58,725,GREEN,'r')
        for r in subset:
            y+=53
            hot=r['record']==C['survey_record']
            c=RUST if hot else INK
            text(right,y,when(r),48,685 if hot else 510,c)
            v=int(r['dollars'])
            a=1930
            b=a+660*v/mx
            bars.append((r['record'],a,b))
            rect(a,y-32,b,27,BAR if hot else GREEN)
            text(R,y,f'${v:,}',49,720,c,'r')
            if hot:text(b+22,y,'Survey',48,705,RUST)
            if 'Exit Grant' in r['title']:text(b+22,y,'Exit grant',48,655,SEC)
        y+=74
    sponsor='The bill’s first listed sponsor is the '+C['group']+'. Its president in 2024 was also the charity’s executive director. The donor’s list has no award to the Action Fund.'
    for i,t in enumerate(wrap(sponsor,48,515,R-right)):
        text(right,y-10+i*54,t,48,515)

    rule(3510)
    for i,t in enumerate(wrap(C['foot'],45,530,R-L)):
        text(L,3560+49*i,t,45,530)
    text(L,3703,'Sources   '+A[0]['grantee']+'  ·  '+C['senator']+'  ·  '+C['donor']+', '+C['list_date']+'  ·  '+A[-1]['grantee']+'  ·  '+C['journal'],43,535,MUT,limit=R-L,minimum=40)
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
