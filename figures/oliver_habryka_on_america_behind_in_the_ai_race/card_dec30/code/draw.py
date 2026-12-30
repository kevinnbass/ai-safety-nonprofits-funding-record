"""python3 -I draw.py CARD_FOLDER OUT.png [FONTS_FOLDER]
80 squares = 8 billion people, 16 of them = 20 percent. The quotations and the numbers come from the two tables in CARD_FOLDER/tables. Needs pillow (drawn with 12.1.1).
At the end it holds the new picture against CARD.png in the same folder."""
import csv,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
def fonts(card):
    """the two fonts lie in build/fonts of the page; a third argument names another folder"""
    return Path(sys.argv[3]) if len(sys.argv)>3 else card.resolve().parent/'build/fonts'
CARD,OUT=Path(sys.argv[1]),Path(sys.argv[2]); F=fonts(CARD)
T={r['id']:r for r in csv.DictReader(open(CARD/'tables/the_words.tsv',encoding='utf-8',newline=''),delimiter='\t',quoting=csv.QUOTE_NONE)}
S={r['what']:int(r['number']) for r in csv.DictReader(open(CARD/'tables/the_squares.tsv',encoding='utf-8',newline=''),delimiter='\t')}
Q1a,Q1b=T['war']['on_the_card'].split(' ... '); Q2=T['europe']['on_the_card']
for q,k in ((Q1a,'war'),(Q1b,'war'),(Q2,'europe')): assert q in T[k]['whole_passage'],'the words on the card are not in the passage: '+q[:40]
WORLD,UNIT=S['people in the world'],S['people a square']; N=WORLD//UNIT; K=N*S['percent']//100; assert (N,K)==(80,16) and K*UNIT==1_600_000_000
PAPER,INK,SEC,MUT,HAIR,ACC,ACCT='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#c96442','#9a3e20'
W=3000; M=135; im=Image.new('RGB',(W,3700),PAPER); d=ImageDraw.Draw(im)
def inter(z,w=400): f=ImageFont.truetype(str(F/'inter.woff2'),z); f.set_variation_by_axes([min(32,max(14,z/4)),w]); return f
def news(z,w=650): f=ImageFont.truetype(str(F/'newsreader.woff2'),z); ax=f.get_variation_axes(); f.set_variation_by_axes([w if b'eight' in a['name'] else a['maximum'] for a in ax]); return f
def wrap(t,f,w):
    out=['']
    for x in t.split():
        c=(out[-1]+' '+x).strip()
        if d.textlength(c,font=f)<=w: out[-1]=c
        else: out.append(x)
    return out
def para(t,f,y,lh,fill,x=M,w=W-2*M):
    for l in wrap(t,f,w): d.text((x,y),l,font=f,fill=fill); assert x+d.textlength(l,font=f)<=W-M+1; y+=lh
    return y
def rule(y): d.rectangle((M,y,W-M,y+3),fill=HAIR)
y=120; h=news(186)
for l in ('\u201cLess than 20% of humanity\u201d','is up to 1.6 billion dead'): assert M+d.textlength(l,font=h)<=W-M,'headline runs off the card'
d.text((M,y),'\u201cLess than 20% of humanity\u201d',font=h,fill=INK); y+=212
d.text((M,y),'is up to 1.6 billion dead',font=h,fill=ACCT); y+=275
y=para('Each square is 100 million people. All 80 together are humanity, 8 billion.',inter(80),y,100,SEC)+50
G=18; C=16; c=(W-2*M-G*(C-1))//C; gy=y
for i in range(N):
    r,k=divmod(i,C); x=M+k*(c+G); yy=gy+r*(c+G); d.rectangle((x,yy,x+c-1,yy+c-1),fill=ACC if i<K else SEC)
y=gy+(N//C)*(c+G)+30
f=inter(78,600); d.rectangle((M,y+14,M+62,y+76),fill=ACC); d.text((M+90,y),'20 percent: 1.6 billion',font=f,fill=INK)
x=M+90+d.textlength('20 percent: 1.6 billion',font=f)+130; d.rectangle((x,y+14,x+62,y+76),fill=SEC); d.text((x+90,y),'Everybody else: 6.4 billion',font=f,fill=INK)
y+=165; rule(y); y+=50
lab=inter(74,600); q=inter(80); 
d.text((M,y),'Oliver Habryka on nuclear war, Nov. 2, 2026',font=lab,fill=MUT); y+=108
y=para('\u201c'+Q1a+' ... '+Q1b+'\u201d',q,y,104,INK)+42; rule(y); y+=50
d.text((M,y),'Habryka on how to slow AI down, Nov. 3, 2026',font=lab,fill=MUT); y+=108
y=para('\u201c... '+Q2+'\u201d',q,y,104,INK)+42; rule(y); y+=46
y=para('Habryka runs LessWrong, a forum with a strong interest in AI safety. Sources: two comments on LessWrong; United Nations, 8 billion people on Nov. 15, 2022.',inter(70),y,90,MUT)
H=int(y+90); print('height',H,'ratio',round(H/W,3)); im2=Image.new('RGB',(W,H),PAPER); im2.paste(im.crop((0,0,W,H)),(0,0)); assert H<=3700,'taller than the canvas'
# scale check, counted from the pixels of the drawn grid, not from the loop
px=im2.crop((M,gy,W-M,gy+(N//C)*(c+G))).getcolors(1<<24); hx=lambda s: tuple(int(s[i:i+2],16) for i in (1,3,5)); a=dict((v,k) for k,v in px)
share=a[hx(ACC)]/(a[hx(ACC)]+a[hx(SEC)]); print('accent share of the squares by pixels',share); assert abs(share-.2)<1e-9
im2.save(OUT)
old=CARD/'CARD.png'
if old.exists(): print('card: SAME, pixel by pixel' if Image.open(old).convert('RGB').tobytes()==im2.tobytes() else 'card: DIFFERENT')
