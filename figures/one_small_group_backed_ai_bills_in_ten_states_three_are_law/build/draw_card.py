"""Draw from the local tables, outlines, fonts and evidence crop. Pass --write to save."""
import csv,sys,re
from functools import lru_cache
from pathlib import Path
from datetime import date,datetime
from PIL import Image,ImageDraw,ImageFont,ImageChops
O=Path(__file__).resolve().parents[1]
W,H,M=3000,3750,86
R=W-M
PAPER,INK,SEC,MUT,RULE='#faf9f5','#141413','#4a4843','#676359','#dcd7cb'
GREEN,RUST,OTHER,LAND,YELLOW='#2f6b4a','#9a3e20','#bfb7a5','#ebe8df','#ffe582'
TYPE=('inter.woff2','newsreader.woff2')
def table(name):
    with (O/name).open(encoding='utf8') as f:return list(csv.DictReader(f,delimiter='\t'))
def data():
    return table('tables/chronology.tsv'),table('tables/context.tsv')[0],table('tables/matches.tsv')[0]
NUM='zero one two three four five six seven eight nine ten eleven twelve'.split()
def title(b):
    return ('One small group backed AI bills',f"in {NUM[len(set(r['state'] for r in b))]} states. ",NUM[sum(r['law']=='yes' for r in b)].title()+' are law.')
HEAD=title(data()[0])
def cash(x):return f'${int(x):,}'
@lru_cache(None)
def font(size,w=550,serif=False):
    f=ImageFont.truetype(str(O/'build/fonts'/TYPE[serif]),size)
    f.set_variation_by_axes([w if b'eight' in a['name'] else min(size,a['maximum']) for a in f.get_variation_axes()])
    return f
def when(r):return date.fromisoformat(r['date']).strftime('%b %-d, %Y')
def map_layer(im,b):
    outlines=[(r['state'],[tuple(map(float,p.split(','))) for p in r['outline'].split()]) for r in table('build/states_outline.tsv')]
    xs,ys=zip(*(p for _,q in outlines for p in q))
    x0,y1=min(xs),max(ys)
    k=1790/(max(xs)-x0)
    h=int(k*(y1-min(ys)))+12
    tmp=Image.new('RGB',(W*2,h*2),PAPER)
    g=ImageDraw.Draw(tmp)
    states={r['abbr'] for r in b}
    laws={r['abbr'] for r in b if r['law']=='yes'}
    masks={}
    for st,q in outlines:
        xy=[(round(2*(555+k*(x-x0))),round(2*(4+k*(y1-y)))) for x,y in q]
        if st in states:
            if st not in masks:masks[st]=Image.new('1',(W,h))
            ImageDraw.Draw(masks[st]).polygon([(x//2,y//2) for x,y in xy],fill=1)
        g.polygon(xy,fill=GREEN if st in laws else OTHER if st in states else LAND)
        g.line(xy,fill=PAPER,width=9,joint='curve')
    im.paste(tmp.resize((W,h),Image.Resampling.LANCZOS),(0,771))
    return masks
# Outcomes are the last recorded stages in the papers. Asterisks retain the
# inherited dispositions where the papers do not give the final vote.
ORDER = ('Law','Passed Senate','Introduced','Died in committee','Lost','Postponed',"Didn't pass*")
def register(rows):
    return sorted(rows,key=lambda r:(ORDER.index(r['outcome']),r['state'],r['bill']))
def make_register(bills):
    rows=[]
    for r in register(bills):
        check=r['outside']
        value=('Yes' if check=='required' else 'Unknown' if check=='not shown here'
               else 'Check from 2028' if check.startswith('checked') else '—')
        rows.append(dict(state_and_bill=r['state']+' '+r['display'].split(' §')[0],
                         duty=r['duty'],outcome=r['outcome'],hire_or_pay=value))
    return rows
def employee_line(c):
    return f"The {c['group']} had {NUM[int(c['employees'])]} employees in {c['last_year']}."
def funding_line(c):
    millions=int(c['gifts'])/10**6
    floor=(int(c['unmatched_if_included'])-1)//10**6
    return f"${millions:.1f} million taken in. For more than ${floor} million no giver is named here."
def draw():
    b,c,q=data()
    im=Image.new('RGB',(W,H),PAPER)
    d=ImageDraw.Draw(im)
    def line(x,y,x2,y2,col=RULE,s=3):d.line((x,y,x2,y2),fill=col,width=s)
    def rule(y,col=INK,s=4):line(M,y,R,y,col,s)
    def put(x,y,t,size,w=560,col=INK,anchor='lm',serif=False,limit=None,minimum=48,mark=False):
        while True:
            f=font(size,w,serif)
            length=f.getlength(t)
            if limit is None or length<=limit:break
            size-=1
            if size<minimum:raise ValueError((t,length,limit))
        bbox=d.textbbox((x,y),t,font=f,anchor=anchor)
        if bbox[0]<30 or bbox[1]<0 or bbox[2]>W-30 or bbox[3]>H-15:raise ValueError((t,bbox))
        if mark:d.rectangle((bbox[0]-4,bbox[1]-3,bbox[2]+4,bbox[3]+3),fill=YELLOW)
        d.text((x,y),t,font=f,anchor=anchor,fill=col)
        return length
    def heading(i,y,t,size):
        put(M,y,str(i),size,770)
        put(M+88,y,t,size,745,limit=R-M-88)
    rows=table('tables/register.tsv')
    if rows!=make_register(b):raise ValueError('register differs from dated evidence')
    masks=map_layer(im,b)
    h=title(b)
    put(M,165,h[0],173,660,anchor='ls',serif=True)
    a=put(M,357,h[1],173,660,anchor='ls',serif=True)
    put(M+a,357,h[2],173,660,GREEN,anchor='ls',serif=True)
    put(M,424,employee_line(c),76,530,SEC)
    rule(480)
    B={s:[r for r in register(b) if r['abbr']==s] for s in sorted(set(r['abbr'] for r in b))}
    heading(1,544,f"What happened to the {len(b)} AI bills",78)
    day=datetime.strptime(c['list_day'],'%d %B %Y').strftime('%b %-d, %Y')
    put(R,548,f"Project list  ·  {day}",56,540,SEC,'rm')
    # All labels on the paper. Validate the full label rectangles against
    # the map and the lines before adding ink.
    def leader(code,x,y,*points):
        law=any(r['law']=='yes' for r in B[code])
        col=GREEN if law else SEC
        if not masks[code].getpixel((x,y-771)):raise ValueError(code+" endpoint outside state")
        assert im.getpixel((x,y))==tuple(bytes.fromhex((GREEN if law else OTHER)[1:])), code
        d.line([(x,y),*points],fill=PAPER,width=9)
        d.line([(x,y),*points],fill=col,width=4)
        d.ellipse((x-12,y-12,x+12,y+12),fill=col,outline=PAPER,width=4)
    def tag(x,y,value,size,weight,col=INK,anchor='lm'):
        a,t,z,u=d.textbbox((x,y),value,font=font(size,weight),anchor=anchor)
        box=(a-4,t-3,z+4,u+3)
        bg=im.crop(box)
        if ImageChops.difference(bg,Image.new('RGB',bg.size,PAPER)).getbbox():
            raise ValueError((value,box,'not on clear paper'))
        put(x,y,value,size,weight,col,anchor)
    def label(code,x,y,anchor='lm'):
        rows=B[code]
        tag(x,y,rows[0]['state'],70 if code=='MA' else 76,780,GREEN if rows[0]['law']=='yes' else INK,anchor)
        for j,r in enumerate(rows):
            yy=y+73+j*166
            col=GREEN if r['law']=='yes' else INK
            tag(x,yy,r['display'].split(' §')[0],61,540,SEC,anchor)
            tag(x,yy+69,r['outcome'],71,715,col,anchor)
    leader('UT',948,1215,(684,735),(350,735))
    leader('CA',644,1244,(504,1050),(448,1050))
    leader('CO',1143,1298,(870,1695),(454,1695))
    leader('NE',1338,1182,(1120,880),(1120,837))
    leader('IL',1679,1239,(1460,894),(1460,837))
    leader('MI',1839,1090,(1920,885),(1920,837))
    leader('NY',2117,1056,(2306,735),(2375,735))
    leader('MA',2237,1062,(2375,1062))
    leader('NJ',2156,1162,(2325,1365),(2375,1365))
    leader('TN',1815,1436,(2198,1680),(2375,1680))
    label('UT',M,662)
    label('CA',M,978)
    label('CO',M,1622)
    for code,x in zip(('NE','IL','MI'),(1120,1460,1920)):
        label(code,x,637,'mm')
    for code,y in zip(('NY','MA','NJ','TN'),(662,977,1292,1607)):
        label(code,2405,y)
    # Compare the verbatim quotation to the marked image from the Senate PDF.
    rule(1912)
    heading(2,1976,f"The same {q['count']} words in two states",91)
    il,ma=B['IL'][0],B['MA'][0]
    section=re.search(r'subsection (\(\w+\)) of Section (\d+)',c['il_section'])
    put(M,2061,f"{il['state']} law  ·  {il['display']} §{section[2]}{section[1]}  ·  {when(il)}",56,715,GREEN)
    right=1290
    put(right,2061,f"{ma['state']} Senate  ·  {ma['display']}  ·  {when(ma)}  ·  p. {c['ma_page']}",56,685,SEC,limit=R-right)
    lines=[]
    for t in ('“'+q['words']+'”').split():
        if not lines or font(54,510).getlength(lines[-1]+' '+t)>1158:lines.append(t)
        else:lines[-1]+=' '+t
    if len(lines)>7:raise ValueError('quote overflow')
    for j,t in enumerate(lines):put(M,2129+j*61,t,54,510,mark=True)
    crop=Image.open(O/'build/audit.png')
    height=round(crop.height*(R-right)/crop.width)
    im.paste(crop.resize((R-right,height),Image.Resampling.LANCZOS),(right,2315-height//2))
    rule(2550)
    n=sum(r['outside']=='required' for r in b)
    heading(3,2611,f"At least {NUM[n]} bills would require an outside checker",75)
    cols=[M,900,1910,2390,R]
    for x,t in zip(cols,['State and bill','What the companies would have to do','Outcome']):
        put(x,2688,t,53,650,SEC)
    for i,t in enumerate(['Hire or pay an','outside checker?']):
        put((cols[3]+R)//2,2634+i*54,t,52,685,SEC,'mm')
    rule(2722,SEC,3)
    for i,(r,row) in enumerate(zip(register(b),rows)):
        y=2752+63*i
        status=row['hire_or_pay']
        name=put(cols[0],y,r['state'],57,700)
        put(cols[0]+name+24,y,row['state_and_bill'][len(r['state'])+1:],55,505,SEC,limit=cols[1]-cols[0]-name-46)
        put(cols[1],y,row['duty'],57,505,limit=cols[2]-cols[1]-25)
        put(cols[2],y,row['outcome'],57,680,GREEN if r['law']=='yes' else INK,limit=cols[3]-cols[2]-20)
        x=(cols[3]+R)//2
        if status=='Yes':
            d.line([(x-85,y),(x-71,y+14),(x-40,y-18)],fill=RUST,width=10,joint='curve')
            put(x-16,y,status,57,780,RUST)
        else:
            put(x,y,status,54,530,SEC,'mm')
        if i+1<len(b):rule(y+36,OTHER if r['outcome'] in ('Law','Introduced') and rows[i+1]['outcome']!=r['outcome'] else RULE,2)
    rule(3490)
    heading(4,3540,funding_line(c),77)
    xx=M+round((R-M)*int(c['award'])/int(c['gifts']))
    d.rectangle((M,3604,R-1,3630),fill=SEC)
    d.rectangle((M,3604,xx-1,3630),fill=OTHER)
    put(M,3662,f"{c['first_year']}–{c['last_year']} gifts, assuming the {cash(c['award'])} award is included. Donor names may legally be withheld. Shared words don’t prove authorship.",44,565,SEC,limit=R-M,minimum=40)
    uncertain=' and '.join(r['state'] for r in b if r['outcome'].endswith('*'))
    foot=f"* {uncertain}: outcome from Frontier Ledger. Neither is in the five."
    put(M,3710,foot,43,530,SEC)
    sources=table('sources.tsv')
    news=[r['what'].split(', ')[-1].replace(' News','') for r in sources if r['source_id'] in ('S22','S24')]
    source_line=f"Sources   Project list, state records, {', '.join(news)}, IRS, fund."
    put(R,3710,source_line,43,535,SEC,'rm',limit=R-M-font(43,530).getlength(foot)-42,minimum=40)
    return im
def difference(im):
    """how many pixels of CARD.png are not as drawn"""
    from PIL import Image, ImageChops
    with Image.open(O / 'CARD.png') as f:
        old = f.convert('RGB')
    if old.size != im.size:
        return im.size[0] * im.size[1]
    r, g, b = ImageChops.difference(old, im).split()
    return im.size[0] * im.size[1] - ImageChops.lighter(ImageChops.lighter(r, g), b).histogram()[0]


if __name__ == '__main__':
    card = draw()
    if '--write' in sys.argv:
        card.save(O / 'CARD.png')
        for w in (390,1000):
            card.resize((w,round(w*card.height/W)),Image.Resampling.LANCZOS).save(O/f'preview{w}.png')
        print('card written', card.size)
    else:
        n = difference(card)
        print(n, 'pixels differ')
        print('card: FAIL' if n else 'card: PASS')
        sys.exit(1 if n else 0)
