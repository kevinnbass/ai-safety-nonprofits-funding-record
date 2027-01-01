"""Draws CARD__v3.png: python3 -IB build/card_v3/draw.py OUT.png
passage.png is a cut of two lines from page 20 of the filing 500031286, as the paper has them; passage.json says where the marked words stand in it.
The 17 is counted in tables/invitations.tsv. Needs pillow (drawn with 12.1.1)."""
import csv,json,sys
from pathlib import Path
from PIL import Image,ImageChops,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2]; FONTS=ROOT/'build/fonts'
PAPER,INK,INK2,MUTED,LINE,ACC,ACCT,YELLOW='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#c96442','#9a3e20',(255,226,122)
W,M,CW=2000,90,1820
def font(name,size,*axes): f=ImageFont.truetype(str(FONTS/name),size); f.set_variation_by_axes(list(axes)); return f
def inter(size,weight=400): return font('inter.woff2',size,min(32,max(14,size)),weight)
def serif(size,weight=650): return font('newsreader.woff2',size,weight,72)
def table(name): return list(csv.DictReader(open(ROOT/'tables'/name,encoding='utf-8',newline=''),delimiter='\t'))
def wrap(text,f,width):
    out,cur=[],''
    for w in text.split():
        t=(cur+' '+w).strip()
        if f.getlength(t)<=width: cur=t
        else: out.append(cur); cur=w
    out.append(cur)
    return out if max(map(f.getlength,out))<=width else None
def lines(text,f,width):
    """as few lines as fit, and those as even as they get"""
    L=wrap(text,f,width); lo,hi=width*.5,width
    if len(L)>1:
        for _ in range(10):
            mid=(lo+hi)/2; q=wrap(text,f,mid)
            if q and len(q)<=len(L): hi=mid; L=q
            else: lo=mid
    return L
im=Image.new('RGB',(W,4000),PAPER); d=ImageDraw.Draw(im); y=78
def text(t,f,fill,lh):
    global y
    for l in lines(t,f,CW): d.text((M,y),l,font=f,fill=fill); y+=round(f.size*lh)
def rule():
    global y
    d.rectangle([M,y,W-M,y+3],fill=LINE); y+=4
CARD='CARD__v3.png'
I=table('invitations.tsv'); n=sum(r['invitation_with_the_line_on_expenses']=='yes' for r in I); HERE=Path(__file__).resolve().parent
J=json.loads((HERE/'passage.json').read_text()); ws=J['words']; cut=Image.open(HERE/'passage.png').convert('RGB')
def mark(p,boxes):
    lay=Image.new('RGB',p.size,'white'); q=ImageDraw.Draw(lay)
    for b in boxes: q.rectangle([round(v) for v in b],fill=YELLOW)
    return ImageChops.multiply(p,lay)
def panel(p,bar=False):
    global y
    w=CW-60-(24 if bar else 0); p=p if p.width==w else p.resize((w,round(p.height*w/p.width)),Image.LANCZOS); h=p.height+60
    d.rectangle([M,y,W-M,y+h],fill='white' if bar else p.getpixel((2,2)),outline=LINE,width=4)
    if bar: d.rectangle([M,y,M+13,y+h],fill=ACC)
    im.paste(p,(M+30+(24 if bar else 0),y+30)); y+=h+26
def touches(c,h):
    """a letter reaches the upper or lower border of its cut"""
    g=c.convert('L'); dark=max(60,g.resize((1,1),Image.BOX).getpixel((0,0))*.55)
    for row in (0,g.height-1):
        run=0
        for x in range(g.width+1):
            if x<g.width and g.getpixel((x,row))<dark: run+=1
            elif run:
                if run<h*2: return True
                run=0
    return False
def enlarge(letter,width):
    """the marked words once more, cut out of the same picture; only the line breaks are ours"""
    h=ws[0][4]-ws[0][2]; k=letter/h; gap=letter*.24; L,cur,x=[],[],0
    for w in ws:
        ww=(w[3]-w[1])*k
        if cur and x+gap+ww>width: L.append(cur); cur,x=[],0
        cur.append(w); x+=ww+(gap if x else 0)
    L.append(cur); lh=letter*1.22; out=Image.new('RGB',(width,round(lh*len(L))),'white'); boxes=[]
    for i,l in enumerate(L):
        x=8.; top=lh*i+(lh-letter)/2; e=h*.10
        for w in l:
            c=cut.crop([round(w[1]-e/2),round(w[2]),round(w[3]+e/2),round(w[4])]); more=0
            while more<h*.12 and touches(c,h): more+=max(1,round(h*.03)); c=cut.crop([round(w[1]-e/2),round(w[2]-more),round(w[3]+e/2),round(w[4]+more)])      # no letter loses its top or tail
            c=c.resize((max(1,round(c.width*k)),max(1,round(c.height*k))),Image.LANCZOS)
            at=(round(x-e/2*k),round(top-more*k)); out.paste(ImageChops.darker(out.crop((*at,at[0]+c.width,at[1]+c.height)),c),at); end=x+(w[3]-w[1])*k; x=end+gap
        boxes.append([0,lh*i+3,end+8,lh*(i+1)-3])
    return mark(out,boxes)
text("The Aspen Institute's invitation to its AI conference in Spain, May 2025",inter(60,600),INK2,1.2); y+=14; rule(); y+=40
h=ws[0][4]-ws[0][2]; panel(mark(cut,[[ws[0][1]-h*.15,ws[0][2],ws[-1][3]+h*.15,ws[-1][4]]])); panel(enlarge(112,CW-84),True); y+=22
text('The flights were offered in business class.',serif(84),INK,1.1); y+=14
text(f"{n} House members' filings have this line. The House ethics committee approved the trip. A charity, the Center for Responsible Innovation, helped to fund it. Source: travel filing {J['filing']}, page {J['page']}. Yellow added.",inter(48),MUTED,1.35)
out=im.crop((0,0,W,y+66)); out.save(sys.argv[1]); old=Image.open(ROOT/CARD).convert('RGB')
same=old.size==out.size and ImageChops.difference(old,out).getbbox() is None
print(CARD+(': SAME, pixel by pixel' if same else ': DIFFERENT')); sys.exit(not same)
