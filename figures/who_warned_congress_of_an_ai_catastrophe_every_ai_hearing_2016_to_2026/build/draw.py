"""Render both cards with Pillow 12.1.1 and the bundled fonts."""
import sys
sys.dont_write_bytecode = True
from PIL import Image, ImageDraw, ImageFont
from count import ROOT, totals, read

S = 3000 / 390
L, R = 13, 377
INK, PAPER, SEC = '#141413', '#faf9f5', '#4a4843'
RED, GRAY, OLD, RULE = '#9a3e20', '#62615c', '#c6b99e', '#d9d4c8'
years = totals(read('tables/hearings.tsv'), read('tables/appearances.tsv'))
all_years = years[-2]
labels = ('tie', 'none', 'old')
colors = (RED, GRAY, OLD)
titles = [('Witnesses tied to one', 'billionaire warned of', 'catastrophe five times as often'),
          ('Before 2023, one clear', 'warning. Since then, 34.')]


def card(second=False):
    im = Image.new('RGB', (3000, round(484*S)), PAPER)
    g = ImageDraw.Draw(im)

    def box(x, y, w, h, color):
        x, y = round(x*S), round(y*S)
        g.rectangle((x, y, x+round(w*S)-1, y+round(h*S)-1), fill=color)

    def text(x, y, s, size, weight=550, color=INK, serif=False, align='l', edge=R):
        f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')),round(size*S))
        f.set_variation_by_axes([weight,48] if serif else [24,weight])
        loc = round(x*S), round(y*S)
        a, b, c, d = g.textbbox(loc,s,font=f,anchor=align+'s')
        if a < (L-2)*S or c > (edge+1)*S or b < 0 or d > im.height:
            raise ValueError((s,a/S,c/S,edge))
        g.text(loc,s,font=f,anchor=align+'s',fill=color)

    def lines(y, strings, size=12, step=14, weight=500, color=SEC, serif=False):
        for j,s in enumerate(strings):
            text(L,y+j*step,s,size,weight,color,serif)

    if not second:
        a,b,c,d = (all_years[k+'_'+v] for k in labels[:2] for v in ('warnings','base'))
        assert round((a/b)/(c/d)) == 5
        lines(31,titles[0],24,26.5,655,INK,True)
        lines(104,['Every outside witness at 158 hearings of Congress on AI,',
                   '2016 to 2026. One square is one appearance.'],12.6,15)
        for y,name,w,n in [(149,"From Anthropic, or funded by Dustin Moskovitz's giving",a,b),
                            (231,'Everybody else',c,d)]:
            box(L,y-20,R-L,0.8,RULE)
            text(L,y,name,13.8,690)
            text(L,y+37,f'{w} of {n}',23.6,660,INK,True)
            text(R,y+39,f'{w/n:.0%}',40,695,RED,True,'r')
            for i in range(n):
                box(L+(i%58)*6.29,y+49+(i//58)*6.4,5.46,5.46,RED if i<w else '#cccac2')
        box(L,341,5.46,5.46,RED)
        text(24,347,'Red squares show clear warnings.',12.6,650,RED)
        box(L,357,R-L,.8,RULE)
        lines(375,['Funded: by Open Philanthropy (now Coefficient Giving) or',
                   'Good Ventures, the giving of Dustin Moskovitz and Cari Tuna,',
                   'in the five years before the hearing. Eight appearances with',
                   'older funding stand apart, one with a clear warning.'],12.1,14)
        lines(439,['A majority of two or three AI readers judged that the',
                   'witness warned of mass death, easier access to weapons',
                   'of mass destruction or loss of human control over AI.'],12.1,14)
    else:
        assert sum(y['warnings'] for y in years[:7])==1 and sum(y['warnings'] for y in years[7:-2])==34
        text(L,23,'U.S. CONGRESS    /    AI HEARINGS    /    2016–2026',11.6,690,SEC)
        lines(60,titles[1],32,32,655,INK,True)
        text(L,117,'One square per clear warning of AI catastrophe',14.3,670)
        for j,(label,color) in enumerate(zip(("From Anthropic, or funded by Moskovitz's giving",'Everybody else','Older funding'),colors)):
            x= L if j<2 else 196
            y=138 if j==0 else 157
            box(x,y-10,10,10,color)
            text(x+16,y,label,12.8,580,SEC)
        x0, step, total = 74, 24.6, 355
        box(335,171,0.8,210,RULE)
        for j,row in enumerate(years[:-2]):
            x=x0+step*j
            marks=[color for k,color in zip(labels,colors) for _ in range(row[k+'_warnings'])]
            for m,color in enumerate(marks):
                box(x-3.65,287-8.55*m,7.3,7.3,color)
            text(x,315,'’'+row['year'][2:],13.4,650,INK,False,'m')
            for y,key in [(344,'hearings'),(373,'readable')]:
                text(x,y,str(row[key]),13,630,INK,False,'m')
        for y,k in [(294,'warnings'),(344,'hearings'),(373,'readable')]:
            text(total,y,str(all_years[k]),24 if k=='warnings' else 18,710,INK,False,'m')
        text(total,315,'Total',13.3,700,INK,False,'m')
        box(L,299,R-L,.85,RULE)
        for y,label in [(315,'Year'),(344,'Hearings'),(373,'Read')]:
            text(L,y,label,11,660,SEC)
        for y in (323,352,382):
            box(L,y,R-L,.7,RULE)
        lines(401,['“Read” counts appearances by outside witnesses with',
                   f"a usable reading. That covers {all_years['readable']} of {all_years['appearances']} appearances."],12.2,15)
        lines(440,['The donor is Open Philanthropy (now Coefficient Giving)',
                   'and Good Ventures. Funding counts for five years.',
                   'The 35 warnings came from 31 people.'],12.2,15)
    return im


if __name__ == '__main__':
    for j,name in enumerate(('CARD','CARD_2')):
        card(bool(j)).save(ROOT/(name+'.png'))
