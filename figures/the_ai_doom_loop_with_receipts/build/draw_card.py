"""Typeset the card directly from the tables. --write refreshes card and previews."""
from pathlib import Path
from functools import lru_cache
import sys, re
from PIL import Image, ImageDraw, ImageFont, ImageChops
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(O/'build'))
from evidence import table, RANK, PROOF, RING
F={r["item"]:r for r in table(RING)}

W,H=3000,3744
BG,INK,SEC,MUT,LINE,OLD='#faf9f5','#141413','#4a4843','#716e65','#d9d4c8','#ada89b'
RUST,FLOW,GREEN,MARK='#9a3e20','#c8603f','#2f6b4a','#ffe486'
LEFT,RIGHT,MID,EDGE=90,2910,1485,1405
SERIF,SANS='newsreader.woff2','inter.woff2'
E={r['item']:r['text'] for r in table(PROOF)}
Q={r['id']:r for r in table('quotations.tsv')}
HEAD=E['title'].split(', ')
NONE=F['unproved']['detail'].split(', ')[1]
FOOT='No record here shows that the money changed a story, a test or a law.'
YEARS=[r for r in table('awards_by_year.tsv') if r['period'].isdigit()]
LATE=table('awards_by_year.tsv')[-2]
ALL=table('coefficient_ai_grants.tsv')
TB=table('coefficient_to_tarbell.tsv')
RANKED=table(RANK)
ANT=F['offering']['name']
CG=F['recent']['name']
GV=E['partner'].split(' with ')[-1]
IL=F['audit']['name']
AI=E['scope'].split()[-1]
DUSTIN=Q['Q6']['who']
AV=F['advocacy']
AVERI=AV['name'].split('(')[1].strip(')')
TARB=Q['Q8']['who'].split(' for ')[0]
OPEN=Q['Q29']['words'].split()[0]
TEST=F['testing']
YR=LATE['period'].split(' and ')
SPAN=YR[0]+'–'+YR[1][-2:]
LAST=DUSTIN.split()[-1]
FUNDERS=f'Main funders: {DUSTIN} and Cari Tuna'   # coefficientgiving.org/team/dustin-moskovitz/
WHOIS='GV is Good Ventures, the couple’s foundation.'
START=re.search(r'January \d+, (\d+)',F['audit']['detail'])[1]
FIRST=F['lab']['detail'].split(' is ')[1]
ANSWER=F['answer']['detail']
MARKED=ANSWER[ANSWER.index('GV is'):ANSWER.index(')')+1]   # the whole clause, with the other investments
ASK=f"Who still gets paid if nobody’s afraid of {AI}?"
SUB=f"{DUSTIN} invested in {ANT}’s first round. {CG} lists {len(ALL)} {AI} awards for {YEARS[0]['period']}–{YEARS[-1]['period']}."
D=lambda r:int(r['dollars'])
total=lambda rows:sum(map(D,rows))
money=lambda n:f'${n:,}'
mil=lambda n:f'${n/1e6:.0f} million'
def date(s):
    a,b=s.split(' ',1)
    return (a[:3]+'.' if len(a)>4 else a)+' '+b
lateids={r['record_id'] for r in ALL if r['day'][:4] in YR}
overlap=total(r for r in TB if r['record_id'] in lateids)
BILLION=f"${D(F['financing'])/1e9:.1f} billion"
TRILLION=f"${D(F['offering'])/1e12:.1f} trillion"
month=lambda q: ' '.join(Q[q]['day'].split()[::2])
short=lambda n:mil(n).replace(' million','M')
old=D(F['earlier'])
new=D(F['recent'])
TBNAME=TARB.split()[0]
SUPPORT=f'{OPEN} backed the bill too.'
OUTSIDE=f'Most of {TBNAME}’s money falls outside the {mil(new)}.'
HEADINGS=['More in two years than in the ten before',f'Where the {mil(new)} goes','The investor, asked in '+Q['Q6']['day'].split()[0]]
labels=[]
bounds=[]
arcs=[]
@lru_cache(None)
def font(s,w=500,serif=False):
    f=ImageFont.truetype(str(O/'build'/'fonts'/(SERIF if serif else SANS)),s)
    f.set_variation_by_axes([w if b'eight' in a['name'] else a['maximum'] for a in f.get_variation_axes()])
    return f

def draw():
    labels.clear()
    bounds.clear()
    arcs.clear()
    im=Image.new('RGB',(W,H),BG)
    d=ImageDraw.Draw(im)
    def line(x,y,r,c=LINE,width=3):
        d.line((x,y,r,y),c,width=width)
    def text(x,y,t,s=52,w=500,c=INK,align='l',ser=False,maxw=None,minimum=40):
        if maxw:
            while s>minimum and font(s,w,ser).getlength(t)>maxw: s-=1
        f=font(s,w,ser)
        if maxw and f.getlength(t)>maxw: raise ValueError((t,f.getlength(t),maxw))
        box=d.textbbox((x,y),t,font=f,anchor=align+'s')
        bounds.append((box,t,s))
        labels.append(t)
        d.text((x,y),t,font=f,fill=c,anchor=align+'s')
        return f.getlength(t)
    def quote(x,y,width,t,mark,s,step):
        f=font(s,470)
        words=('“'+t+'”').split()
        a=t.index(mark)+1
        b=a+len(mark)
        k=0
        while words:
            row=words.pop(0)
            while words and words[0]!=mark.split()[0] and f.getlength(row+' '+words[0])<=width:
                row+=' '+words.pop(0)
            # Avoid a single word stranded at the end of a passage.
            if len(words)==1 and ' ' in row:
                row,tail=row.rsplit(' ',1)
                words.insert(0,tail)
            i,j=max(0,a-k),min(len(row),b-k)
            if i<j:
                l=x+f.getlength(row[:i])
                r=x+f.getlength(row[:j])
                d.rectangle((l-2,y-.79*s,r+2,y+.14*s),fill=MARK)
            text(x,y,row,s,470)
            k+=len(row)+1
            y+=step
        return y
    def arrow(start,control,tip,dash=False):
        # Draw each quadratic arc on its own oversampled patch. Interpolate
        # in arc length so that the breaks on the return stay equally spaced.
        x0,y0=[min(v)-50 for v in zip(start,control,tip)]
        x1,y1=[max(v)+50 for v in zip(start,control,tip)]
        a,b,c=[complex(x-x0,y-y0) for x,y in (start,control,tip)]
        k=3
        tile=Image.new('L',((x1-x0)*k,(y1-y0)*k),0)
        p=ImageDraw.Draw(tile)
        xy=lambda z:(round(k*z.real),round(k*z.imag))
        z=lambda t:a*(1-t)**2+2*b*(1-t)*t+c*t**2
        color=MUT if dash else FLOW
        u=(c-b)/abs(c-b)
        path=0
        hi,lo=[],[]
        def stroke():
            if len(hi)>1:
                p.polygon(hi+lo[::-1],255)
            hi.clear()
            lo.clear()
        v=z(0)
        for i in range(1201):
            t=i/1200
            w=z(t)
            if abs(c-w)<46:break
            path+=abs(w-v)
            v=w
            if dash and path%59>34:
                stroke()
                continue
            tangent=(b-a)*(1-t)+(c-b)*t
            normal=6j*tangent/abs(tangent)
            hi.append(xy(w+normal))
            lo.append(xy(w-normal))
        stroke()
        p.polygon([xy(c),xy(c-u*63+u*28j),xy(c-u*51),xy(c-u*63-u*28j)],255)
        mask=tile.resize((x1-x0,y1-y0),Image.Resampling.LANCZOS)
        arcs.append((x0,y0,mask))
        im.paste(color,(x0,y0,x1,y1),mask)
    def heading(x,y,n,width):
        z=text(x,y,str(n),70,750,RUST)
        text(x+z+25,y,HEADINGS[n-1],70,720,maxw=width-z-25)
    a,b=HEAD
    sz=204
    while font(sz,630,True).getlength(E['title'])>RIGHT-LEFT: sz-=1
    xx=text(LEFT,198,a+', ',sz,630,INK,'l',True)
    text(LEFT+xx,198,b,sz,630,RUST,'l',True)
    text(LEFT,314,SUB,68,485,SEC,maxw=RIGHT-LEFT)
    line(LEFT,369,RIGHT,INK,5)

    # Clockwise connections. Each stop occupies the gap between two arcs.
    arrow((1125,494),(1500,368),(1875,494))
    arrow((2550,883),(3080,1125),(2550,1334))
    arrow((1985,1788),(1500,1930),(1015,1788))
    arrow((450,1334),(-80,1125),(450,883),True)
    def center(x,y,t,s,w=540,c=INK,ser=False,limit=1230):
        text(x,y,t,s,w,c,'m',ser,limit,48)
    lx,rx=697,2303
    center(lx,506,ANT+'’s stock',88,735,RUST)
    center(lx,590,f'{BILLION} in {month("Q17")}',66,555)
    center(lx,746,TRILLION,154,660,INK,True)
    center(lx,834,'at the '+month('Q16')+' IPO price',63,545,SEC)
    center(rx,506,CG,88,735,RUST)
    center(rx,590,FUNDERS,64,555)
    center(rx,746,mil(new),154,660,GREEN,True)
    center(rx,834,f'for {AI} in {SPAN} · {mil(old)} in {YEARS[0]["period"]}–{YEARS[-3]["period"][-2:]}',62,545,SEC)
    center(390,1129,NONE,62,715,MUT)
    for j,t in enumerate(ASK.replace(' if ','\nif ').splitlines()):
        center(W//2,1065+j*162,t,151,645,INK,True,1930)
    center(lx,1440,IL,88,735,RUST)
    center(lx,1563,'Yearly outside audits from '+START,99,640,INK,True)
    words=FIRST.split(' first ')
    center(lx,1658,ANT+' is “'+words[0],63,530)
    center(lx,1732,'first '+words[1]+'”',63,530)
    center(rx,1440,'Groups that test, study and report',80,735,RUST)
    epoch,red=RANKED[:2]
    center(rx,1563,f"{epoch['who']} {short(D(epoch))} · {red['who'].split()[0]} {short(D(red))}",94,660,GREEN,True,1220)
    center(rx,1658,f'{AVERI} {short(D(AV))} for audit advocacy',63,580)
    center(rx,1732,f'{TBNAME} {short(total(TB))} since {TB[0]["day"][:4]} for {AI} reporters',63,530)
    center(1500,1797,AVERI+' backed the bill',52,680,RUST)
    line(LEFT,1905,EDGE,INK,5)
    line(MID,1905,RIGHT,INK,5)
    heading(LEFT,2005,1,EDGE-LEFT)
    heading(MID,2005,2,RIGHT-MID)
    # All labels show exact dollars. Use one linear scale per chart.
    peak=max(map(D,YEARS))
    for i,row in enumerate(YEARS):
        y=2095+64*i
        recent=row['period'] in YR
        col=GREEN if recent else SEC
        text(LEFT,y,row['period'],52,710 if recent else 530,col)
        x=LEFT+165
        line(x,y-18,x+(EDGE-380-x)*D(row)/peak,GREEN if recent else OLD,35)
        text(x+(EDGE-380-x)*D(row)/peak+25,y,money(D(row)),53,700 if recent else 560,col)
    top=RANKED[:10]
    start,bar=MID+768,338
    for j,row in enumerate(top):
        y=2095+j*70
        text(MID,y,row['who'],53,695 if j<2 else 515,INK,maxw=start-MID-15,minimum=48)
        line(start,y-18,start+bar*D(row)/D(top[0]),GREEN,32)
        text(RIGHT,y,money(D(row)),50,645,INK,'r')
    line(MID,2759,RIGHT)
    text(MID,2812,'All other recipients',50,560,SEC)
    text(RIGHT,2812,money(total(RANKED[10:])),50,640,SEC,'r')
    line(LEFT,2868,RIGHT,INK,5)
    heading(LEFT,2968,3,1370)
    text(RIGHT,2968,f"{DUSTIN} · {E['platform']} · {date(Q['Q6']['day'])}",55,570,SEC,'r')
    quote(LEFT,3078,RIGHT-LEFT,ANSWER,MARKED,73,88)
    text(RIGHT,3342,WHOIS,55,570,SEC,'r')
    line(LEFT,3415,RIGHT,INK,4)
    text(LEFT,3493,FOOT+' '+SUPPORT,60,690,maxw=RIGHT-LEFT)
    text(LEFT,3570,OUTSIDE+f' {TBNAME} says donors have no editorial control. The list lags. No award is traced to a stock sale.',54,500,SEC,maxw=RIGHT-LEFT)
    text(LEFT,3660,f"{ANT} filings and releases · {CG}, {date(E['list_read'])} · {AVERI} · {TBNAME} · {E['statute']} · {E['release']} · {Q['Q29']['who']}",49,555,MUT,maxw=RIGHT-LEFT)
    return im

def check_layout():
    for i,(a,t,s) in enumerate(bounds):
        if s<40 or a[0]<55 or a[2]>W-55 or a[1]<0 or a[3]>H-55: raise ValueError((a,t,s))
        for x,y,mask in arcs:
            if mask.crop((a[0]-x-16,a[1]-y-16,a[2]-x+16,a[3]-y+16)).getbbox():
                raise ValueError(('arrow near text',a,t))
        for b,u,_ in bounds[:i]:
            if min(a[2],b[2])-max(a[0],b[0])>2 and min(a[3],b[3])-max(a[1],b[1])>0:
                raise ValueError(('overlap',a,t,b,u))

def preview(im,w):
    return im.resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS)
def difference(im,name='CARD.png'):
    with Image.open(O/name) as old:
        if old.size!=im.size:return -1
        d=ImageChops.difference(im,old.convert('RGB'))
        return sum(ImageChops.lighter(ImageChops.lighter(*d.split()[:2]),d.split()[2]).histogram()[1:])

if __name__=='__main__':
    im=draw()
    print(len(' '.join(labels).split()),'words')
    if '--write' in sys.argv:
        im.save(O/'CARD.png')
        for w in (390,1000):preview(im,w).save(O/f'preview{w}.png')
    check_layout()
    n=difference(im)
    print('card: PASS' if n==0 else 'card: FAIL')
    sys.exit(n!=0)
