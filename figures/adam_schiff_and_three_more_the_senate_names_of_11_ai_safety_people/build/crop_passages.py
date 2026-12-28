"""Renders a saved copy of a LessWrong page offline with its own style sheets, marks a passage in it and photographs the paragraph.
python crop_passages.py SAVED_PAGE CSS_FOLDER OUT.png 'words in the paragraph' 'words to mark' ...   needs playwright"""
import json,re,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
f,cssdir,out,find,*marks=sys.argv[1:]
h=Path(f).read_text(errors='replace'); own='\n'.join(json.loads('"'+m[2]+'"') for m in re.finditer(r'_embedStyles\("([^"]+)",-?\d+,"((?:[^"\\]|\\.)*)"\)',h))
h=re.sub(r'(?is)<script\b.*?</script>','',h); h=re.sub(r'<link rel="stylesheet"[^>]*>','',h); h=h.replace('<div hidden id="S:','<div id="S:')
css='\n'.join(p.read_text() for p in sorted(Path(cssdir).glob('*.css')))+'\n'+own; h=h.replace('</head>','<style>'+css+'</style></head>',1)
JS="""([w,marks])=>{const n=s=>s.replace(/\u2019/g,"'").replace(/\u00a0/g,' ');
let e=[...document.querySelectorAll('p,li')].find(e=>n(e.innerText||'').includes(w)&&e.getBoundingClientRect().height>5&&!e.querySelector('p'));
const N=[];const it=document.createTreeWalker(e,NodeFilter.SHOW_TEXT);let x;while(x=it.nextNode())N.push(x);
let all='',pos=[];for(const t of N)for(let i=0;i<t.data.length;i++){all+=n(t.data[i]);pos.push([t,i])}
let done=[];for(const m of marks){const a=all.indexOf(m);if(a<0){done.push(null);continue}const r=document.createRange();r.setStart(...pos[a]);r.setEnd(pos[a+m.length-1][0],pos[a+m.length-1][1]+1);
const R=[...r.getClientRects()].filter((q,i,L)=>!L.some((o,j)=>j!=i&&o.x<=q.x+1&&o.y<=q.y+3&&o.right>=q.right-1&&o.bottom>=q.bottom-3&&(o.width*o.height>q.width*q.height||j<i)));
for(const q of R){const d=document.createElement('div');d.style.cssText=`position:absolute;left:${q.x+scrollX-1}px;top:${q.y+scrollY}px;width:${q.width+2}px;height:${q.height}px;background:#ffe694;mix-blend-mode:multiply;pointer-events:none;z-index:9`;document.body.appendChild(d)}done.push(m.length)}
const q=e.getBoundingClientRect();return [q.x+scrollX,q.y+scrollY,q.width,q.height,done]}"""
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_context(viewport={'width':760,'height':1400},device_scale_factor=4).new_page(); g.route('**/*',lambda r: r.abort()); g.set_content(h,wait_until='domcontentloaded'); g.wait_for_timeout(500)
    r=g.evaluate(JS,[find,marks]); print(r); g.screenshot(path=out,full_page=True,clip={'x':max(r[0]-4,0),'y':r[1]-2,'width':r[2]+8,'height':r[3]+4}); b.close()
