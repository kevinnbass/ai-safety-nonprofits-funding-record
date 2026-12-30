"""python3 -I draw.py CARD_FOLDER OUT.png [FONTS_FOLDER]
Every bar and every sum comes from CARD_FOLDER/tables/travelers.tsv, only the labels are typed. Needs pillow (drawn with 12.1.1).
At the end it holds the new picture against CARD.png in the same folder."""
import csv,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
def fonts(card):
    """the two fonts lie in build/fonts of the page; a third argument names another folder"""
    return Path(sys.argv[3]) if len(sys.argv)>3 else card.resolve().parent/'build/fonts'
CARD,OUT=Path(sys.argv[1]),Path(sys.argv[2]); F=str(fonts(CARD))+'/'
PAPER,INK,INK2,MUTED,LINE,ACC,SLATE='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#c96442','#3b4a5e'
W,H,X=3000,3640,140
def inter(s,w=400):
    f=ImageFont.truetype(F+'inter.woff2',s); f.set_variation_by_axes([min(32,max(14,s)),w]); return f
def news(s,w=650):
    f=ImageFont.truetype(F+'newsreader.woff2',s)
    ax=f.get_variation_axes(); f.set_variation_by_axes([w if b'eight' in a['name'] else a['maximum'] for a in ax]); return f
rows=[r for r in csv.DictReader(open(CARD/'tables/travelers.tsv',encoding='utf-8'),delimiter='\t') if r['chamber']=='House']
D=[(r['name'],r['state'],int(r['member_dollars']),int(r['companion_dollars'] or 0)) for r in rows]
D.sort(key=lambda r:-(r[2]+r[3])); M=sum(r[2] for r in D); C=sum(r[3] for r in D); n=sum(r[3]>0 for r in D)
assert (len(D),n,M,C)==(19,17,174028,132790)
im=Image.new('RGB',(W,H),PAPER); d=ImageDraw.Draw(im)
def t(x,y,s,f,c=INK,a='la'):
    b=d.textbbox((x,y),s,font=f,anchor=a); assert b[0]>=X-12 and b[2]<=W-X+12 and b[3]<=H-40,(s,b); d.text((x,y),s,font=f,fill=c,anchor=a); return b
h=news(196); y=120
for l in (f'{len(D)} House members went to','Spain to learn about AI.','Their relatives cost',f'${C:,}.'): t(X,y,l,h,ACC if l.startswith('$') else INK); y+=208
y+=50; t(X,y,f'The Aspen Institute\'s trip of May 2025: ${M+C:,} for all {len(D)+n}',inter(80,500),INK2); y+=140
full=W-2*X; gap=10; a=round((full-gap)*M/(M+C)); BH=170
d.rectangle((X,y,X+a,y+BH),fill=SLATE); d.rectangle((X+a+gap,y,W-X,y+BH),fill=ACC)
t(X+36,y+BH//2,f'{len(D)} members ${M:,}',inter(84,700),'#ffffff','lm'); t(X+a+gap+36,y+BH//2,f'{n} relatives ${C:,}',inter(84,700),'#141413','lm')
y+=BH+80; d.line((X,y,W-X,y),fill=LINE,width=4); y+=34
t(X,y,'Cost per member, relative included',inter(76,700)); f=inter(72,500)
lx=1700
for c,s in ((SLATE,'the member'),(ACC,'the relative')):
    d.rectangle((lx,y+14,lx+58,y+72),fill=c); b=t(lx+80,y+2,s,f,INK2); lx=b[2]+70
y+=130; bx=1330; bw=W-X-300-bx; top=max(r[2]+r[3] for r in D); step=88
for nme,st,m,c in D:
    t(X,y+step//2,f'{nme}, {st}',inter(70,500),INK,'lm'); w=round(bw*m/top); d.rectangle((bx,y+16,bx+w,y+step-16),fill=SLATE)
    if c: d.rectangle((bx+w+6,y+16,bx+round(bw*(m+c)/top),y+step-16),fill=ACC)
    t(W-X,y+step//2,f'${m+c:,}',inter(70,700),INK,'rm'); y+=step
y+=30; d.line((X,y,W-X,y),fill=LINE,width=4); y+=30
s=inter(70)
for l in ('Sara Jacobs and John Joyce brought nobody. Three senators went, too, not counted.','The House ethics committee approved the trip. A charity, the Center for','Responsible Innovation, helped to fund it. Sources: 19 House travel filings, Aspen\'s report.'):
    t(X,y,l,s,MUTED); y+=88
print('bottom',y,'of',H); im.save(OUT)
old=CARD/'CARD.png'
if old.exists(): print('card: SAME, pixel by pixel' if Image.open(old).convert('RGB').tobytes()==im.tobytes() else 'card: DIFFERENT')
