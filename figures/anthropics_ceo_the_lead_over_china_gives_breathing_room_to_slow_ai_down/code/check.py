#!/usr/bin/env python3
"""THE CHECK BY PROGRAM of the picture lab. It trusts neither the maker nor draw.py's own report.   check.py DIR [--card SHA256 ...]
Draws every picture again from SPEC.json and the saved papers and compares: so the words of the SPEC are the words on the picture, and those it holds against the papers' text, taken out a second way.
Prints one row a check: OK, LOOK (the second reader answers it by name) or BAD. Writes DIR/CHECK.json. Exit 0 no BAD, 1 BAD, 2 it could not check.
It can't see a face, a signature without letters, or whether the sentence under the mark is fair: that is the second reader's and law's."""
import ast, fnmatch, json, os, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageChops
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw as D
UNIT = {'': 1, '%': 1, 'percent': 1, 'thousand': 1e3, 'million': 1e6, 'billion': 1e9, 'trillion': 1e12}
NUM = re.compile(r'\$?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:\s?(?:%|percent|thousand|million|billion|trillion)\b|%)?')
PRIVATE = ('*/manual_pull/*', '*/from_kevin/*', '*/private/*', '*/closed/*', '*/loops_build/opus/fw_*', '*/loops_build/opus/tn_*', '*/loops_build/trials/*', '*/.lane-logins/*', '*/.claude/*')
ROAD = r'(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd|Terrace|Parkway|Pkwy|Highway|Hwy)'
SEEN = (('a street address', re.compile(r"\b\d{1,6}\s+(?:[NSEW]\.?\s+)?(?:[A-Z0-9][\w.'-]*\s+){1,4}" + ROAD + r'\b')), ('a post box or postcode', re.compile(r'\bP\.?\s?O\.?\s+Box\s+\d|\b[A-Z]{2}\s+\d{5}(?:-\d{4})?\b')), ('a phone number', re.compile(r'(?<![\d-])(?:\+?\d{1,2}[ .-]?)?(?:\(\d{3}\)\s?|\d{3}[ .-])\d{3}[ .-]\d{4}(?![\d-])')),
        ('a mail address', re.compile(r'[\w.+-]+@[\w-]+\.[\w.]+')), ('a Social Security number', re.compile(r'(?<![\d-])\d{3}-\d{2}-\d{4}(?![\d-])')), ('a birthday', re.compile(r'(?i)\b(?:date of birth|DOB|born on)\b')), ('a signature', re.compile(r'(?i)/s/|\bsignature\b|\bsigned by\b|\bsincerely\b')))
OFFICE = ('a street address', 'a post box or postcode', 'a phone number')      # an office's own may stay, if the SPEC says whose it is; a person's never
HARD = re.compile(r'(?i)\b(bought|bribed?|lied|lies|secret(?:ly)?|hid|hidden|coordinated|front|scheme|fraud|infiltrat\w*|covered up)\b')
NARROW = re.compile(r"(?i)\b(consider(?:ing)?|might|may|could|would|some|most|many|in most cases|if|unless|except|only|up to|at least|about|proposed|draft|recommended|selected|expected|alleged(?:ly)?|concerns|suspect|suggests?|appears?|until|estimated|planned)\b")      # words that make a sentence smaller: law refused titles that left them out
OURS = re.compile(r'/home/|/mnt/|\.tsv\b|\.csv\b|\.json\b|\b[a-z]+_[a-z_]+\b|\b(?:SPEC|TODO|sha256)\b')

def text_of(f, pg=None):
    """a paper's words, not through draw.py's way"""
    e = f.suffix.lower()
    if e == '.pdf': t = subprocess.run(['pdftotext', '-layout'] + (['-f', str(pg), '-l', str(pg)] if pg else []) + [str(f), '-'], check=True, capture_output=True, text=True).stdout
    elif e in ('.html', '.htm'): import html as H; t = H.unescape(re.sub(r'(?s)<[^>]*>', '\x00', re.sub(r'(?is)<(script|style|noscript)\b.*?</\1>', ' ', f.read_text(encoding='utf-8', errors='replace'))))
    elif e in ('.txt', '.tsv', '.csv', '.md', '.json'): t = f.read_text(encoding='utf-8', errors='replace')
    else: return ''
    return D.norm(t)
def flat(t): return re.sub(r'(?:(?!(?<=\d)\.(?=\d))[\W_])+', '', D.norm(t).lower())      # letters, digits and the point inside a number ($2.5 is not $25): line ends, hyphens and columns don't count
def quoted(x, t):
    """does the quotation stand in the text, from the beginning of a word to the end of one ("able to pay" is not in "unable to pay")"""
    q = [flat(w) for w in re.findall(r'\S+', x)]; q = [w for w in q if w]
    return bool(q) and re.search(r'(?<![^\W_])' + r'[\W_]*'.join(re.escape(c) for c in ''.join(q)) + r'(?![^\W_])', D.norm(t).lower()) is not None
def value(tok):
    m = re.match(r'\$?([\d,]*\.?\d+|[\d,]+)\s?([%\w]*)', tok); d = m[1].replace(',', ''); return float(d), UNIT.get(m[2].lower(), 1), len(d.split('.')[1]) if '.' in d else 0
def fits(tok, x):
    """is the number on the picture this value, rounded as it is printed"""
    v, u, d = value(tok); return abs(round(x / u, d) - v) < 10 ** -d * 1e-6 or abs(x / u - v) <= .5 * 10 ** -d * (1 + 1e-9)
def numbers_in(t): return {float(m.replace(',', '')) for m in re.findall(r'(?:\d{1,3}(?:,\d{3})+(?!\d)|\d+)(?:\.\d+)?', t)}
def reckon(d, o, default):
    """an own sum: only + - * / of named parts, each out of a table or standing in a paper"""
    parts = {}
    for k, v in o.items():
        if k not in ('is', 'why'): parts[k] = D.pick(d, v, default)
    def go(n):
        if isinstance(n, ast.Expression): return go(n.body)
        if isinstance(n, ast.Name): return parts[n.id]
        if isinstance(n, ast.Constant) and n.value in (100, 1): return float(n.value)
        if isinstance(n, ast.BinOp): a, b = go(n.left), go(n.right); return {ast.Add: lambda: a + b, ast.Sub: lambda: a - b, ast.Mult: lambda: a * b, ast.Div: lambda: a / b}[type(n.op)]()
        raise D.Bad('an own sum may only have + - * / and named parts')
    return go(ast.parse(o['is'], mode='eval')), {k: v for k, v in parts.items() if isinstance(o[k], (int, float))}
def differs(a, b):
    """the largest difference of any small field, both at 1000 px"""
    if a.size[0] != b.size[0] or abs(a.size[1] - b.size[1]) > 12: return 255.
    z = (1000, round(a.size[1] / 2)); q = ImageChops.difference(a.convert('L').resize(z, Image.BOX), b.convert('L').resize(z, Image.BOX)); return q.resize((z[0] // 16, max(1, z[1] // 16)), Image.BOX).getextrema()[1]
def bands(im):
    """heights of the yellow lines, measured on the picture itself: the words of the mark are at most as tall"""
    p = im.convert('RGB').resize((500, im.height), Image.NEAREST).load(); on = [sum(p[x, y][2] < 150 and p[x, y][0] > 235 and p[x, y][1] > 205 for x in range(500)) > 4 for y in range(im.height)]; out = []; n = 0
    for v in on + [False]:
        if v: n += 1
        elif n: out.append(n); n = 0
    return out

def check(d, cards=()):
    d = Path(d).resolve(); R = []; say = lambda n, what, how, why='': R.append(dict(picture=n, check=what, result=how, why=why)); S = D.spec(d); T = json.loads((d / 'STRIP.json').read_text())
    P = S['pictures']; ours = S.get('ours') or {}; allow = {D.norm(a['words']): a.get('why', '') for a in S.get('allow') or []}
    if not P: say('', 'pictures', 'BAD', 'none in the SPEC')
    if T.get('spec_sha256') != D.sha(d / 'SPEC.json'): say('', 'same version', 'BAD', 'the SPEC was changed after the drawing: draw.py again')
    srcs = []
    for p in P:
        for f in [p['source']['file'], p['source'].get('text')] + [v.get('file') for r in p.get('rows', []) for v in [r['value']] if isinstance(v, dict)] + [v.get('file') for v in [p.get('whole')] if isinstance(v, dict)] + [v.get('file') for o in ours.values() for v in o.values() if isinstance(v, dict)]:
            if f and f not in srcs: srcs.append(f)
    srcs += [f for f in S.get('papers', []) if f not in srcs]; texts = {}
    for f in srcs:
        q = (d / f); real = os.path.realpath(q)
        if not q.is_file(): say('', 'paper ' + f, 'BAD', 'missing'); continue
        if not Path(real).is_relative_to(d): say('', 'paper ' + f, 'BAD', 'it lies outside the folder: copy it in')
        if any(fnmatch.fnmatch(x, g) for x in (real, str(S.get('from', {}).get(f, ''))) for g in PRIVATE): say('', 'paper ' + f, 'BAD', 'a private or sealed file')
        texts[f] = text_of(q)
    allt = '\n'.join(texts.values()); allf = flat(allt); alln = numbers_in(allt); marks = []
    for p in P:
        n = p['n']; s = p['source']; f = d / f'2_PICTURE_{n}.png'; own = [str(p.get(k) or '') for k in ('top', 'below', 'foot')] + [x for r in p.get('rows', []) for x in (r['label'], r['shown'])]; said = D.norm('\n'.join(own)); B = lambda what, ok, why, how='BAD': say(n, what, 'OK' if ok else how, '' if ok else why)
        if not f.is_file(): say(n, 'file', 'BAD', 'not there'); continue
        im = Image.open(f).convert('RGB'); w, h = im.size
        B('same version', T['pictures'].get(f.name) == D.sha(f), 'the file is not the one of STRIP.json'); B('size', 1600 <= w <= 2400, f'{w} wide, 1,600 to 2,400'); B('shape', h <= 1.25 * w + 1, f'{h / w:.2f} times as tall as wide, at most 1.25'); B('new', D.sha(f) not in cards, 'the same file is on the post already')
        try: again, words, info = D.draw(d, p); g = differs(im, again); B('drawn from this SPEC', g < 5, f'it differs from what the SPEC gives (by {g:.0f} of 255)')
        except Exception as e: say(n, 'drawn from this SPEC', 'BAD', f'{type(e).__name__}: {e}'); continue
        small = min(z for *_, z in words) * 390 / w; B('letters on a phone', small >= 9, f'{small:.1f} px at 390')
        B('address', bool(re.match(r'https?://[^/]+\.[a-z]', str(s.get('address', '')))), f"no public address: {s.get('address')!r}", 'LOOK'); B('day', bool(s.get('day')) and flat(s['day']) in flat(said) + allf, f"the paper's day {s.get('day')!r} stands neither on the picture nor in a paper", 'LOOK')
        if p['kind'] == 'page':
            y = sorted(bands(im)); B('the mark can be read on a phone', bool(y) and y[-1] * 390 / w >= 12, f'the tallest yellow line is {(y or [0])[-1] * 390 / w:.1f} px at 390, at least 12'); t = texts.get(s.get('text') or s['file'], '')
            here = flat(text_of(d / s['file'], s.get('page')) if s['file'].endswith('.pdf') and not s.get('text') else t); miss = [m for m in info['marks'] if not flat(m) or flat(m) not in here]
            B('marked words stand in the paper', not miss, f'not found: {miss[:2]}' if t else 'no text of this paper was saved: source.text'); marks += [(n, flat(m)) for m in info['marks']]
            for q in info['cuts']:
                a, z = q['whole']; how = 'LOOK' if q['part'] else 'BAD'; B('whole sentences', a and z, f"the passage {'begins' if not a else 'ends'} in the middle of a sentence: {(q['seen'][:50] if not a else q['seen'][-50:])!r}" + (f", kept: {q['part']}" if q['part'] else ''), how); B('no letter cut through', not q['shaved'], f"ink on the border {', '.join(q['shaved'])}: more room")
                small = sorted({x[0].lower() for t_ in re.split(r'(?<=[.!?;])\s+', q['seen']) if any(flat(m)[:40] in flat(t_) or flat(t_) in flat(m) for m in q['marks']) for x in NARROW.finditer(t_)} - {x[0].lower() for x in NARROW.finditer(said)}); B('words that make it smaller', not small, f'the marked sentence says {small}, our words don\'t: is our line larger than the page?', 'LOOK')
            off = [w_ for l in own[:2] for w_ in re.findall(r"(?<![.!?:“\"] )(?<!^)\b[A-Z][a-zA-Z'’-]{2,}", l) if flat(re.sub(r"['’]s$", '', w_)) not in here + flat(own[2]) + flat(s['file']) + flat(s.get('day') or '')]; B('names stand on the page shown', not off, f'neither on this page nor in the line under it: {sorted(set(off))[:6]}', 'LOOK')
            if s.get('text') or s['file'].endswith(('.png', '.jpg')): say(n, 'a scan', 'LOOK', 'places set by hand: read the marked words in the picture yourself, and that "seen" has every word in view')
            if s['file'].endswith(('.html', '.htm')) and not json.loads((d / (s['file'] + '.shot.json')).read_text())['styles_from']: say(n, 'look of the page', 'LOOK', 'plain browser type, not the look of the site')
        if p['kind'] == 'bars':
            bad = [r['shown'] for r, v in zip(p['rows'], info['values']) if not NUM.search(r['shown']) or not fits(NUM.search(r['shown'])[0], v)]; B('numbers of the bars', not bad, f'not what the table gives: {bad[:3]}'); B('foot names the source', 'ource' in p.get('foot', ''), 'the line under a chart begins "Source:"')
            if p.get('whole') is None: say(n, 'the bars are all there is', 'LOOK', 'no "whole" given: is something left out?')
        q = [x for x in re.findall(r'"([^"]{2,})"', said) if flat(x) not in allf or not quoted(x, allt)]; B('quotations', not q, f'not in the papers word for word: {q[:2]}')
        lost = []; calc = []; page_no = {float(x) for x in re.findall(r'\d+', f"{s.get('page', '')} {s.get('printed', '')}")}; vals = [r['shown'] for r in p.get('rows', [])]
        for k in dict.fromkeys(m[0].strip() for m in NUM.finditer(said)):
            if k in vals or any(k in x and p['kind'] == 'bars' for x in vals): continue
            if k in ours:
                try: x, loose = reckon(d, ours[k], s['file']); ok = fits(k, x) and all(v in alln for v in loose.values()); (calc if ok else lost).append(f"{k} = {ours[k]['is']} = {x:,.10g} ({ours[k].get('why', '')})")
                except (D.Bad, KeyError, SyntaxError, ZeroDivisionError) as e: lost.append(f'{k}: {e}')
            elif not (value(k)[0] in alln and (value(k)[1] == 1 or flat(k) in allf) or value(k)[0] in page_no or flat(k) in flat(s.get('day') or '')): lost.append(k)
        B('numbers', not lost, f'in no paper and no own sum: {lost[:4]}')
        if calc: say(n, 'own sums', 'LOOK', '; '.join(calc))
        names = [w for l in own for w in re.findall(r"(?<![.!?:“\"] )(?<!^)\b[A-Z][a-zA-Z'’-]{2,}", l) if flat(re.sub(r"['’]s$", '', w)) not in allf + flat(s['file'])]; B('names', not names, f'in no saved paper: {sorted(set(names))[:8]}', 'LOOK')
        hw = [x[0] for x in HARD.finditer(re.sub(r'"[^"]*"', '', said))]; B('hard words', not hw, f'{hw}: only if the paper has it', 'LOOK'); B('nothing of our own files', not OURS.search(said), f'{(OURS.search(said) or [""])[0]!r} stands on the picture')
        nv = [x for x in S.get('never', []) if flat(x) and flat(x) in flat(said)]; B('what must not be said', not nv, f'it is said: {nv[:2]}')
        view = '\n'.join(info['seen'] + [said])
        for what, rx in SEEN:
            for m in rx.finditer(D.norm(view)):
                w_ = next((a for a in allow if m[0] in a or a in m[0]), None); fine = w_ is not None and what in OFFICE and allow[w_]; say(n, what, 'LOOK' if fine else 'BAD', f'{m[0]!r}' + (f', kept: {allow[w_]}' if fine else ': cut it off or cover it'))
        if p['kind'] == 'page' and s['file'].endswith(('.pdf', '.png', '.jpg')): say(n, 'faces and signatures', 'LOOK', 'look at the full picture: no photo of a person, no signature, no login name')
    if len({m for _, m in marks}) < len(marks): say('', 'two proofs', 'BAD', 'the same words are marked on two pictures')
    J = dict(ok=not any(r['result'] == 'BAD' for r in R), pictures=T['pictures'], spec_sha256=D.sha(d / 'SPEC.json'), kit=[D.sha(D.__file__)[:12], D.sha(__file__)[:12]], rows=R); (d / 'CHECK.json').write_text(json.dumps(J, ensure_ascii=False, indent=1) + '\n', encoding='utf-8'); return J
def main(v):
    if not v or v[0].startswith('-'): print(__doc__); return 2
    try: J = check(v[0], v[2:] if v[1:2] == ['--card'] else ())
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as e: print(f'NOT CHECKED: {type(e).__name__}: {e}'); return 2
    for r in J['rows']:
        if r['result'] != 'OK': print(f"{r['result']}\tpicture {r['picture'] or 'all'}\t{r['check']}\t{r['why']}")
    n = [r['result'] for r in J['rows']]; print(f"{'PASS' if J['ok'] else 'FAIL'}: {n.count('OK')} ok, {n.count('LOOK')} for the second reader, {n.count('BAD')} bad")
    if J['ok']: d = Path(v[0]).resolve(); print('files for RESULT.json: ' + json.dumps(sorted(str(f.relative_to(d.parent)) for f in d.rglob('*') if f.is_file() and '__pycache__' not in f.parts and not f.name.startswith('look_390'))))
    return 0 if J['ok'] else 1
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
