"""Draw the three panels from the tables. Use --write to save all three sizes."""
import sys, datetime as dt
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageChops
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import ROOT, table, require

W,H=3000,3744
L,R=90,W-90
PAPER,INK,SEC,MUT,RULE='#faf9f5','#141413','#4a4843','#736f66','#d6d1c6'
RUST,BAR,GREEN,PALE,YELLOW='#9a3e20','#c8603f','#2f6b4a','#99b4a0','#ffe486'
FONTS=('inter.woff2','newsreader.woff2')
C={r['item']:r['text'] for r in table('card.tsv')}
Q={r['id']:r for r in table('quotations.tsv')}
EVENTS=table('timeline.tsv')
E={r['event']:r for r in EVENTS}
loan=[r for r in table('the_loan.tsv') if r['use']=='bar']
who=lambda name:[r for r in EVENTS if r['who'].startswith(name)]
sage=who(C['sage'])
tg=[r for r in EVENTS if r['kind']=='award' and r['who'] not in [C['sage'],C['village']] and not r['who'].startswith(C['center'])]
tb=who(C['center'])
av,=[r for r in EVENTS if r['kind']=='award' and r['who']==C['village']]
dollars=lambda r:int(r['dollars'])
usd=lambda r:f'${dollars(r):,}'
date=dt.date.fromisoformat
def day(s):
    t=date(s)
    return (t.strftime('%b.') if t.month not in (5,6,7) else t.strftime('%B'))+f' {t.day}, {t.year}'
def when(r):return day(r['day'])
def month(r):return date(r['day']).strftime('%B %Y')
def x(r):
    start=date(C['start']+'-01')
    end=(date(C['end']+'-01')+dt.timedelta(days=32)).replace(day=1)
    return round(L+(R-L)*(date(r['day'])-start)/(end-start))

@lru_cache(None)
def font(sz,weight,serif):
    f=ImageFont.truetype(str(ROOT/'build'/'fonts'/FONTS[serif]),sz)
    f.set_variation_by_axes([weight if b'eight' in a['name'] else a['maximum'] for a in f.get_variation_axes()])
    return f

labels=[]
boxes=[]
marks=[]
bars=[]
def draw():
    for seq in (labels,boxes,marks,bars):seq.clear()
    im=Image.new('RGB',(W,H),PAPER)
    d=ImageDraw.Draw(im)
    def text(x,y,t,s=54,w=520,c=INK,align='l',ser=False,limit=None,highlight=''):
        while limit and s>48 and font(s,w,ser).getlength(t)>limit:s-=1
        f=font(s,w,ser)
        require(not limit or f.getlength(t)<=limit,'width '+t)
        box=d.textbbox((x,y),t,font=f,anchor=align+'s')
        if highlight:
            a=t.index(highlight)
            left=x+f.getlength(t[:a])
            right=x+f.getlength(t[:a+len(highlight)])
            d.rectangle((left-5,y-s*.79,right+5,y+s*.14),fill=YELLOW)
        d.text((x,y),t,font=f,anchor=align+'s',fill=c)
        labels.append(t)
        boxes.append((box,t,s))
        return f.getlength(t)
    def line(x,y,r,b,c=RULE,w=4):
        d.line((x,y,r,b),fill=c,width=w)
        marks.append((min(x,r),min(y,b),max(x,r)+1,max(y,b)+1))
    def rule(y,l=L,r=R):line(l,y,r,y,INK,5)
    def head(x,y,i,t,limit):
        z=text(x,y,str(i),76,780)
        text(x+z+30,y,t,75,715,limit=limit-z-30)
    def block(pos,lines,align='l'):
        a,y=pos
        for step,t,s,w,c in lines:
            text(a,y+step,t,s,w,c,align)
    A=C['amount']
    first,last=C['title'].split(A)
    text(L,174,first.rstrip(),175,635,INK,'l',True,R-L)
    text(L,375,A+last,175,635,RUST,'l',True,R-L)
    text(L,475,C['donor']+'’s main funders are '+C['couple']+'. '+C['foundation']+" is the couple's foundation.",60,485,SEC,limit=R-L)
    rule(520)
    total=sum(map(dollars,tb))
    head(L,617,1,f"The same donor awarded the {C['center']} ${total:,}",R-L)
    span=' – '.join(date(C[k]+'-01').strftime('%b. %Y') for k in ('start','end'))
    text(R,617,span,53,595,MUT,'r')
    # Equal time and dollar intervals. Stacked, equal May awards match the
    # return. A single stack keeps the payment out of the award sum.
    base=1370
    sc=45/1e6
    def bar(r,side,color,width=116,offset=0):
        mid=x(r)
        start=base+side*offset*sc
        end=start+side*dollars(r)*sc
        bars.append((r['event'],mid,start,end))
        # Pixel coverage for subpixel values. No minimum bar height.
        a,b=sorted([start,end])
        l=mid-width//2
        for yy in range(int(a),int(b)+1):
            fraction=min(b,yy+1)-max(a,yy)
            if fraction>0:im.paste(color,(l,yy,l+width,yy+1),Image.new('L',(width,1),round(255*fraction)))
        marks.append((l,a,l+width,b))
        return round(end)
    def stem(r,start,finish,c=MUT,w=4):
        line(x(r),start,x(r),finish,c,w)
    for row in tb:bar(row,1,GREEN,145 if row==tb[-1] else 116)
    for row in tg:bar(row,1,PALE,88)
    bar(sage[0],-1,BAR)
    sy=bar(sage[1],-1,RUST,offset=dollars(sage[0]))
    bar(sage[2],-1,BAR)
    bar(sage[3],-1,BAR)
    bar(av,-1,BAR,145)
    for year in range(date(E['return']['day']).year,date(av['day']).year+1):
        for m in range(1,13):
            k=x({'day':dt.date(year,m,1).isoformat()})
            if all(abs(k-z[1])>80 for z in bars):
                h=23 if m==1 else 10
                line(k,base-h,k,base+h,MUT,4)
    rule(base)
    # Above the line
    text(L,755,C['sage']+' makes the '+C['village'],66,735,RUST)
    text(L,885,usd(E['return'])+' paid',112,650,RUST,'l',True)
    text(L,966,C['foundation']+' · year to '+when(E['return']),54,560,SEC)
    text(L,1030,'The same money,',54,680)
    text(L,1092,'awarded '+when(sage[0]),54,680)
    for i,label in enumerate(['Forecasting','AI explainers']):
        text(L,1160+i*70,label,56,510)
        text(760,1160+i*70,usd(sage[i]),57,695,RUST,'r')
    stem(sage[0],1262,sy,RUST)
    stem(sage[2],1322,base)
    block((x(sage[2]),1070),[(0,'Forecasting',50,550,SEC),(57,'contract',50,550,SEC),(127,usd(sage[2]),63,720,RUST)],'m')
    text(x(sage[2]),1297,when(sage[2]),48,560,SEC,'m')
    stem(E['start'],938,base)
    block((x(E['start']),810),[(0,month(E['start']),54,700,INK),(70,'Village starts',61,580,INK)],'m')
    block((x(sage[3])-80,1080),[(0,C['sage']+' · forecasting',51,570,SEC),(85,usd(sage[3]),72,720,RUST),(152,when(sage[3]),51,550,SEC)],'m')
    cash=E['campaign']
    stem(cash,1240,base)
    block((x(cash)-24,1000),[(0,month(cash),51,690,INK),(66,'A bot team',54,535,INK),(131,'raises '+usd(cash),62,740,INK),(201,'for charity',54,530,INK)],'m')
    text(x(av)-22,750,usd(av),109,650,RUST,'m',True)
    text(x(av)-108,907,when(av),57,650,RUST,'r')
    text(x(av)-108,837,C['village'],62,710,RUST,'r')
    # Below the line
    training=tg[0]['who']
    text(L,1502,training,59,680,SEC)
    text(L,1587,usd(tg[0]),72,720,SEC)
    text(L,1655,when(tg[0]),53,550,SEC)
    text(L,1734,'“'+tg[0]['detail'].split(' and ')[0]+' and',51,515,SEC)
    text(L,1796,tg[0]['detail'].split(' and ')[1]+'”',51,515,SEC)
    for i,(k,y) in enumerate([(989,1515),(1370,1645),(1710,1515)]):
        text(k,y,usd(tb[i]),63,720,GREEN,'m')
        text(k,y+65,when(tb[i]),49,560,SEC,'m')
    stem(tg[1],1393,1435,PALE,5)
    line(x(tg[1]),1435,1160,1435,PALE,5)
    line(1160,1435,1160,1840,PALE,5)
    line(1160,1840,950,1840,PALE,5)
    line(950,1840,950,1901,PALE,5)
    text(L,1985,training+' · '+tg[1]['detail'].split(' and ')[1],52,630,SEC)
    text(L,2070,usd(tg[1]),71,720,SEC)
    text(459,2066,when(tg[1]),51,540,SEC)
    story=E['story']
    stem(story,base,1740,INK,5)
    text(x(story)+30,1822,when(story),56,735,INK,'r')
    text(x(story)+30,1904,C['magazine']+'’s story on the Village',62,600,INK,'r')
    text(x(tb[-1])-105,2078,C['center'],68,730,GREEN,'r')
    text(x(tb[-1])-105,2183,usd(tb[-1]),115,650,GREEN,'r',True)
    text(x(tb[-1])-105,2259,when(tb[-1]),58,610,GREEN,'r')
    for k in ('borrow','refuse'):stem(E[k],base,1468,INK)
    text(2280,1550,month(E['borrow']).split()[0]+'–'+month(E['refuse']),54,715)
    for i,t in enumerate(['A '+E['borrow']['who'].split()[0]+' bot borrows','play money and','refuses to repay','the rest.']):
        text(2280,1620+i*63,t,55,510)
    stem(E['memory'],base,1945)
    text(2280,2020,when(E['memory']),54,705)
    text(2280,2094,'The charity reports',54)
    text(2280,2164,'“'+Q['loops']['highlight']+'”',61,680)
    line(L,2203,L+66,2203,PALE,35)
    text(L+90,2220,training,50,590,SEC)
    line(L+515,2203,L+581,2203,GREEN,35)
    text(L+605,2220,C['center'],50,610,GREEN)
    rule(2410,L,1430)
    rule(2410,1520,R)
    head(L,2514,2,"The bot kept the loan",1340)
    text(L,2612,'PLAY MONEY, by the bot’s own account',66,745,SEC)
    for i,r in enumerate(loan):
        y=2705+i*87
        text(L,y,r['item'],54,560,limit=710)
        a=834
        b=round(a+382*float(r['mana'])/max(float(z['mana']) for z in loan))
        line(a,y-19,b,y-19,INK,34)
        val=f"{float(r['mana']):,}".removesuffix('.0')
        text(1430,y,('≈' if r['precision']=='about' else '')+val,54,710,INK,'r')
    head(1520,2514,3,'In their own words',R-1520)
    for k,y,caption,split in [
        ('refusal',2625,E['borrow']['who']+' · '+Q['loan']['words'],'balance'),
        ('profile',2892,C['magazine']+'’s page on the writer · saved','the'),
        ('loops',3159,C['village']+' · '+Q['memory']['words'].split(' in the ')[0],'call')]:
        row=Q[k]
        text(1520,y,caption+(' ' if k=='profile' else ' · ')+day(row['date_or_copy']),52,650,SEC,limit=R-1520)
        v='“'+row['words']+'”'
        at=v.index(' '+split+' ')+len(split)+1
        for i,t in enumerate((v[:at],v[at+1:])):
            m=row['highlight']
            text(1520,y+84+i*73,t,65,510,limit=R-1520,highlight=m if m in t else '')
    rule(3410)
    foot=['No paper found says that anybody asked for the story. '+C['center'].split()[0]+' stands on '+C['magazine']+"'s page on the writer, not in the story.",
          "Awards aren't payments. The "+A+' came '+C['months']+' months after the '+usd(cash)+" and wasn't for raising money.",
          'A fresh copy of the bot later wrote that it was sorry.']
    for i,v in enumerate(foot):text(L,3490+i*68,v,56,670 if i==0 else 505,INK,limit=R-L)
    text(L,3686,'Sources   '+C['foundation']+' · Awards, '+C['list']+' · '+C['magazine']+' · '+C['village']+' · '+C['center'],48,550,MUT,limit=R-L)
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
