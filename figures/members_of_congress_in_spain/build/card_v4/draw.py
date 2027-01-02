"""Draws CARD__v4.png: python3 -IB build/card_v4/draw.py OUT.png
Every sum is added up from tables/travelers.tsv. Needs pillow (drawn with 12.1.1)."""
import csv,sys
from pathlib import Path
from PIL import Image,ImageChops,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2]; FONTS=ROOT/'build/fonts'; CARD='CARD__v4.png'
PAPER,INK,INK2,MUTED,LINE,ACC,ACCT='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#c96442','#9a3e20'
W,M,CW=2000,90,1820
def font(name,size,*axes): f=ImageFont.truetype(str(FONTS/name),size); f.set_variation_by_axes(list(axes)); return f
def inter(size,weight=400): return font('inter.woff2',size,min(32,max(14,size)),weight)
def serif(size,weight=650): return font('newsreader.woff2',size,weight,72)
def wrap(text,f,width):
    out,cur=[],''
    for w in text.split():
        t=(cur+' '+w).strip()
        if f.getlength(t)<=width: cur=t
        else: out.append(cur); cur=w
    return out+[cur]
def lines(text,f):
    """as few lines as fit, and those as even as they get"""
    L=wrap(text,f,CW); lo,hi=CW*.5,CW
    if len(L)>1:
        for _ in range(10):
            mid=(lo+hi)/2; q=wrap(text,f,mid)
            if len(q)<=len(L): hi,L=mid,q
            else: lo=mid
    return L
im=Image.new('RGB',(W,9000),PAPER); d=ImageDraw.Draw(im); y=78
def text(t,f,fill,lh):
    global y
    for l in lines(t,f): d.text((M,y),l,font=f,fill=fill); y+=round(f.size*lh)
def rule():
    global y
    d.rectangle([M,y,W-M,y+3],fill=LINE); y+=4
# one bar a state: the relatives of its members, added up
S={}
for r in csv.DictReader(open(ROOT/'tables/travelers.tsv',encoding='utf-8',newline=''),delimiter='\t'):
    if r['chamber']=='House' and r['companion']!='none': S.setdefault(r['state'],[]).append((r['name'].split()[-1],int(r['companion_dollars'])))
B=sorted(((f"{s}: {', '.join(n for n,_ in v)}",sum(x for _,x in v)) for s,v in S.items()),key=lambda b:-b[1])
people=sum(map(len,S.values())); total=sum(v for _,v in B)
text(f"{people} House members' relatives cost ${total:,} on an AI trip to Spain",serif(104),INK,1.08); y+=16
text("In May 2025 each member named here brought a spouse or a grown child. A nonprofit, the Aspen Institute, paid. Each bar is the relatives' cost, by the members' home state.",inter(50),INK2,1.3); y+=24; rule(); y+=28
fv=inter(58,700); room=max(fv.getlength(f'${v:,}') for _,v in B)+30
for label,v in B:
    text(label,inter(54,600),ACCT,1.25); w=(CW-room)*v/B[0][1]; y+=4
    d.rectangle([M,y,M+w,y+74],fill=ACC); d.text((M+w+22,y+37),f'${v:,}',font=fv,fill=INK,anchor='lm'); y+=108
rule(); y+=22
text('The House ethics committee approved the trip. A charity, the Center for Responsible Innovation, helped to fund it. Source: House travel filings, costs as Aspen reported them.',inter(48),MUTED,1.32)
out=im.crop((0,0,W,y+66)); out.save(sys.argv[1]); old=Image.open(ROOT/CARD).convert('RGB')
same=old.size==out.size and ImageChops.difference(old,out).getbbox() is None
print(CARD+(': SAME, pixel by pixel' if same else ': DIFFERENT')); sys.exit(not same)
