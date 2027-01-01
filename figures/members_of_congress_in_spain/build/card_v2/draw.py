"""Draws CARD__v2.png: python3 -IB build/card_v2/draw.py OUT.png
Every sum is added up from tables/travelers.tsv and held against tables/by_kind.tsv. Needs pillow (drawn with 12.1.1)."""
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
CARD='CARD__v2.png'
T=[r for r in table('travelers.tsv') if r['chamber']=='House']; n=sum(r['companion']!='none' for r in T)
S={(w,k):sum(int(r[f'{w}_{k}'] or 0) for r in T) for k in ('transport','lodging','meals','other') for w in ('member','companion')}
assert {(r['who'],r['kind']):int(r['dollars']) for r in table('by_kind.tsv')}=={({'member':'members','companion':'relatives'}[w],k):v for (w,k),v in S.items()},'tables/by_kind.tsv'
assert sum(S.values())==sum(int(r['together']) for r in T)
NAME={'transport':'transportation','lodging':'lodging','meals':'meals','other':'other expenses'}; fly=S['companion','transport']
text(f'Transportation for {n} relatives alone cost ${fly:,}',serif(104),INK,1.08); y+=16
text(f'That is ${fly/n:,.0f} each on average. The bars show what the ${sum(S.values()):,} for {len(T)} House members and their {n} relatives paid for. Relatives in color.',inter(50),INK2,1.3); y+=24; rule(); y+=28
fv=inter(58,700); room=max(fv.getlength(f'${v:,}') for v in S.values())+30
for (w,k),v in S.items():
    on=w=='companion'; text(('Relatives' if on else 'Members')+"' "+NAME[k],inter(54,600 if on else 500),ACCT if on else INK,1.25); y+=4; b=max(4,(CW-room)*v/max(S.values()))
    d.rectangle([M,y,M+b,y+74],fill=ACC if on else INK2); d.text((M+b+22,y+37),f'${v:,}',font=fv,fill=INK,anchor='lm'); y+=108
rule(); y+=22
text('Aspen Institute trip to Spain, May 2025. The forms enter lodging under the member alone. Other: meeting space, AV, conference services. The House ethics committee approved the trip. Source: '+f'{len(T)} House travel filings.',inter(48),MUTED,1.32)
out=im.crop((0,0,W,y+66)); out.save(sys.argv[1]); old=Image.open(ROOT/CARD).convert('RGB')
same=old.size==out.size and ImageChops.difference(old,out).getbbox() is None
print(CARD+(': SAME, pixel by pixel' if same else ': DIFFERENT')); sys.exit(not same)
