"""The saved page of the rules, drawn by a browser at phone width: one picture a paragraph, with the place of every word.
Same way as the lab's shoot.py (scripts out, only the site's own styles and fonts, hosts asked first); by paragraph because the page is too long for one shot."""
import hashlib, json, os, re, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, 'lab'); sys.dont_write_bytecode = True
JS = re.search(r'JS = """(.*?)"""', Path('lab/shoot.py').read_text(), re.S)[1].replace('\\\\', '\\')
WANT = {'opinion': 'Asked directly, Claude can also', 'refuse': 'when Claude declines, it should be transparent', 'objector': 'act as a conscientious objector', 'lie': 'This includes “white lies,”'}
A = 'https://www.anthropic.com/constitution'; raw = (R / 'papers/constitution_web.html').read_bytes(); body = re.sub(rb'(?is)<script\b.*?</script>', b'', raw); ok = {}; got = set(); no = set(); K = 5; VW = 704
def ask(h):
    if h not in ok: ok[h] = subprocess.run(['python3', '-I', 'tools/refused_hosts.py', f'https://{h}/x.css'], capture_output=True, text=True, env={**os.environ, 'XPAY_NOTE_ONLY': '1'}).stdout.startswith('ASK')
    return ok[h]
def route(r, q):
    if q.url.split('#')[0] == A: return r.fulfill(status=200, content_type='text/html; charset=utf-8', body=body)
    if q.url.startswith('data:'): return r.continue_()
    h = q.url.split('/')[2]
    if q.resource_type in ('stylesheet', 'font') and ask(h): got.add(h); return r.continue_()
    no.add(h); return r.abort()
with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'] if '--no-sandbox' in sys.argv else []); g = b.new_context(viewport={'width': VW, 'height': 1600}, device_scale_factor=K, color_scheme='light').new_page(); g.route('**/*', route); g.goto(A, timeout=0, wait_until='load'); g.wait_for_timeout(1500)
    g.evaluate("document.querySelectorAll('*').forEach(e=>{const q=getComputedStyle(e).position;if(q=='fixed'||q=='sticky')e.style.visibility='hidden'})")
    out = dict(html_sha256=hashlib.sha256(raw).hexdigest(), address=A, width=VW, scale=K, words={})
    for k, t in WANT.items():
        # the smallest element that holds the whole sentence
        h = g.evaluate_handle("t=>[...document.querySelectorAll('p,li')].filter(e=>e.textContent.includes(t)).sort((a,b)=>a.textContent.length-b.textContent.length)[0]", t); e = h.as_element()
        if not e: sys.exit('not found: ' + t)
        e.scroll_into_view_if_needed(); e.screenshot(path=str(R / f'papers/page_{k}.png')); f = e.evaluate("e=>{const c=e.getBoundingClientRect(),s=getComputedStyle(e);return [c.left+scrollX,c.top+scrollY,c.width,c.height,s.fontSize,s.fontFamily.slice(0,60)]}")
        W = e.evaluate("(e)=>{" + JS.strip()[len('()=>{'):].replace('document.body', 'e')); out['words'][k] = [[w[0], *(round((v - f[i % 2]) * K, 1) for i, v in enumerate(w[1:]))] for w in W]; print(k, len(W), f)
    b.close()
out['font_px'] = float(f[4][:-2]); out.update(styles_from=sorted(got), closed=sorted(no)); (R / 'papers/page_words.json').write_text(json.dumps(out, ensure_ascii=False)); print(out['styles_from'], out['closed'])
