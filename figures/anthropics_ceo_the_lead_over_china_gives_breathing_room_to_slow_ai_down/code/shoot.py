#!/usr/bin/env python3
"""The picture of a SAVED web page and the places of its words, for draw.py. No page is fetched again.   shoot.py PAGE.html ADDRESS [--width 430]
Leaves PAGE.html.shot.png and PAGE.html.shot.json. Scripts are out; only the site's own style sheets and fonts are let through, each host asked of refused_hosts.py first (S1).
Needs playwright with Chromium. Where it is missing (a worker computer), once, in the helper's own /tmp:
  python3 -m venv /tmp/pwv && /tmp/pwv/bin/pip install -q playwright && PLAYWRIGHT_BROWSERS_PATH=/tmp/pwb /tmp/pwv/bin/playwright install chromium-headless-shell
  PLAYWRIGHT_BROWSERS_PATH=/tmp/pwb /tmp/pwv/bin/python shoot.py ...
In a sandbox that has no user namespaces add --no-sandbox yourself; it is not the default."""
import argparse, hashlib, json, os, re, subprocess
from pathlib import Path
JS = """()=>{const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),out=[];let n,last=null;
const push=(n,a,b)=>{const r=document.createRange();r.setStart(n,a);r.setEnd(n,b);const q=[...r.getClientRects()].filter(c=>c.width>1&&c.height>1);if(!q.length)return;const c=q[0],e=q[q.length-1];
 const t=n.data.slice(a,b),P=n.parentElement;const glue=last&&last.glue&&Math.abs(last.w[2]-(c.top+scrollY))<c.height*.6&&Math.abs(last.w[3]-(c.left+scrollX))<1.5;
 if(glue){last.w[0]+=t;last.w[3]=e.right+scrollX;last.w[4]=Math.max(last.w[4],c.bottom+scrollY);last.glue=b==n.data.length;return}
 const o={w:[t,c.left+scrollX,c.top+scrollY,e.right+scrollX,c.bottom+scrollY],glue:b==n.data.length};out.push(o);last=o};
while(n=w.nextNode()){const e=n.parentElement;if(!e||e.closest('script,style,noscript,template'))continue;const s=getComputedStyle(e);if(s.visibility=='hidden'||s.display=='none'||+s.opacity==0||!e.getClientRects().length)continue;
 if(/^\\s/.test(n.data)&&last)last.glue=false;let m;const R=/\\S+/g;while(m=R.exec(n.data))push(n,m.index,m.index+m[0].length)}
return out.map(o=>o.w)}"""
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('page'); a.add_argument('address'); a.add_argument('--width', type=int, default=430); a.add_argument('--tall', type=int, default=8000); a.add_argument('--no-sandbox', action='store_true'); a = a.parse_args()
    from playwright.sync_api import sync_playwright
    raw = Path(a.page).read_bytes(); body = re.sub(rb'(?is)<script\b.*?</script>', b'', raw); ok = {}; got = set(); no = set(); K = 4
    def ask(h):
        if h not in ok: ok[h] = subprocess.run(['python3', '-I', 'tools/refused_hosts.py', f'https://{h}/x.css'], capture_output=True, text=True, env={**os.environ, 'XPAY_NOTE_ONLY': '1'}).stdout.startswith('ASK')
        return ok[h]
    def route(r, q):
        if q.url.split('#')[0] == a.address.split('#')[0]: return r.fulfill(status=200, content_type='text/html; charset=utf-8', body=body)
        if q.url.startswith('data:'): return r.continue_()
        h = q.url.split('/')[2]
        if q.resource_type in ('stylesheet', 'font'):
            if ask(h): got.add(h); return r.continue_()
            no.add(h)
        return r.abort()
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox'] if a.no_sandbox else []); g = b.new_context(viewport={'width': a.width, 'height': 900}, device_scale_factor=K, color_scheme='light').new_page(); g.route('**/*', route); g.goto(a.address, timeout=0, wait_until='load'); g.wait_for_timeout(1500)
        g.evaluate("document.querySelectorAll('*').forEach(e=>{const q=getComputedStyle(e).position;if(q=='fixed'||q=='sticky')e.style.visibility='hidden'})")
        h = min(a.tall, g.evaluate('document.documentElement.scrollHeight')); W = [w for w in g.evaluate(JS) if w[4] <= h]; g.screenshot(path=a.page + '.shot.png', full_page=True, clip=dict(x=0, y=0, width=a.width, height=h)); b.close()
    Path(a.page + '.shot.json').write_text(json.dumps(dict(html_sha256=hashlib.sha256(raw).hexdigest(), address=a.address, width=a.width, scale=K, styles_from=sorted(got), closed=sorted(no), words=[[w[0], *(round(v * K, 1) for v in w[1:])] for w in W]), ensure_ascii=False))
    print(f"{len(W)} words, {a.width} by {h}, styles from {', '.join(sorted(got)) or 'nobody: plain browser type, say so in the notes'}" + (f"; closed: {', '.join(sorted(no))}" if no else ''))
if __name__ == '__main__': main()
