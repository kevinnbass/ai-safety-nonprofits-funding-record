"""Checks the card against the saved papers, then plants faults that must each be caught. Writes ELEMENTS.tsv."""
import copy, csv, hashlib, html, json, re, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent)); import draw_card as C
from PIL import Image, ImageChops
D, R = C.D, C.R; flat = lambda t: re.sub(r'\s+', ' ', D.norm(t)).strip()
web = flat(html.unescape(re.sub(r'(?s)<[^>]*>', '', re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', (R / 'papers/constitution_web.html').read_text()))))
md = flat(re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', (R / 'papers/constitution_20261221.md').read_text()).replace('*', '')); post = flat((R / 'papers/post_text.txt').read_text())
def check(T, cuts, drawn):
    """faults, by the text of the papers read a second way (not through the browser's word list)"""
    bad = []
    for r, c in zip(T['rows'], cuts):
        for n, t in (('website', web), ('GitHub copy', md)):
            if flat(c['seen']) not in t: bad.append(f'passage not on the {n}: {c["seen"][:50]}')
        for m in r['mark']:
            if flat(m) not in flat(c['seen']): bad.append(f'yellow not in the passage: {m}')
        if not all(c['whole']) or c['shaved']: bad.append(f'cut through: {c["seen"][:40]}')
        if flat(r['left']).strip('"') not in post: bad.append(f'not in the post: {r["left"]}')
    foot = ' '.join(T['foot'])
    if any('requires that all users of Claude.ai be 18 or over, but Claude might still end up interacting with minors in various ways' not in t for t in (web, md)) or 'Claude.ai is for adults (18 or over), but Claude "might still end up interacting with minors."' not in foot: bad.append('the age line')
    if 'Version 2 (December 21, 2026)' not in (R / 'papers/CHANGELOG.md').read_text() or T['kicker'].count('DEC. 21, 2026') != 1 or 'constitution, Dec. 21, 2026' not in foot: bad.append('the day of the version')
    if 'saved Dec. 29, 2026' not in foot: bad.append('the day it was saved')
    if hashlib.sha256((R / 'papers/constitution_web.html').read_bytes()).hexdigest() != json.loads((R / 'papers/page_words.json').read_text())['html_sha256']: bad.append('page pictures of another version')
    a, b = drawn
    if a.size != b.size or ImageChops.difference(a, b).getbbox(): bad.append('the picture is not what the program draws')
    if a.height > 1.25 * a.width: bad.append('too tall')
    return bad
T = json.loads((R / 'tables/pairs.json').read_text()); im, E, cuts = C.draw(); pic = Image.open(R / 'out/2_PICTURE_1.png').convert('RGB'); bad = check(T, cuts, (pic, im))
small = min(e[2] for e in E)
if small < 70: bad.append(f'letters of {small}')
r = subprocess.run(['python3', '-I', 'tools/figure_shape_check.py', str(R / 'out/2_PICTURE_1.png')], capture_output=True, text=True); print(r.stdout.strip()); bad += ['shape'] * bool(r.returncode)
r = subprocess.run(['python3', '-I', 'tools/title_check.py', ' '.join(t for t, _ in T['title'])], capture_output=True, text=True); print(r.stdout.splitlines()[0]); bad += ['title'] * bool(r.returncode)
def plant(name, f):
    t, c, p = copy.deepcopy(T), [dict(x) for x in cuts], pic.copy(); f(t, c, p); got = check(t, c, (p, im)); print(('caught ' if got else 'MISSED ') + name, '|', got[:1]); return bool(got)
F = [plant('one word of a passage changed', lambda t, c, p: c[2].update(seen=c[2]['seen'].replace('not always', 'never'))),
     plant('a yellow phrase that is not there', lambda t, c, p: t['rows'][0]['mark'].append('has an opinion')),
     plant('a babysitter line that is not in the post', lambda t, c, p: t['rows'][2].update(left='"I never say why."')),
     plant('a sentence cut in half', lambda t, c, p: c[3].update(whole=(True, False))),
     plant('the day moved', lambda t, c, p: t.update(kicker=t['kicker'].replace('21', '20'))),
     plant('the age changed', lambda t, c, p: t['foot'].__setitem__(0, t['foot'][0].replace('18', '13'))),
     plant('the age line cut before its "but"', lambda t, c, p: t['foot'].__setitem__(0, t['foot'][0].split(', but')[0] + '.')),
     plant('a spot on the picture', lambda t, c, p: p.paste((0, 0, 0), (1500, 1500, 1504, 1504)))]
W = 'https://www.anthropic.com/constitution'; G = 'https://github.com/anthropics/claude-constitution/blob/main/20261221-constitution.md'; place = dict(opinion='Standards of conduct, "Even-handedness"', refuse='Declining to help, last part', objector='Safe dissent, first paragraph', lie='Standards of conduct, "Honesty"')
lines = (R / 'papers/constitution_20261221.md').read_text().split('\n'); at = lambda t: next(i for i, l in enumerate(lines, 1) if flat(t) in flat(l.replace('*', '')))
PAGE = 'papers/constitution_web.html'; rows = [['role', 'on_the_picture', "the_paper's_exact_words", 'address', 'saved_file', 'place']]
for role, t, size, src in E:
    if role in ('on the page', 'yellow'): rows.append([role, t, t, W, PAGE, f'{place[src]}; same words in the GitHub copy ({G}), line {at(t)}'])
    elif role == 'babysitter': k = next(i for i, x in enumerate(T['rows']) if x['left'] == t); rows.append([role, t, 'ours, word for word in the post; it stands for: ' + cuts[k]['seen'], W, 'papers/post_text.txt', 'the post, then ' + place[T['rows'][k]['page']]])
    elif role == 'title': rows.append([role, t, 'ours: the post\'s picture. The rules are for: "Claude\'s constitution is a detailed description of Anthropic\'s intentions for Claude\'s values and behavior."', W, PAGE, 'Preface, first sentence'])
    elif role == 'kicker': rows.append([role, t, 'Version 2 (December 21, 2026)', 'https://github.com/anthropics/claude-constitution', 'papers/CHANGELOG.md', 'first heading; the website itself says "December 2026"'])
    elif '18' in t: rows.append([role, t, 'Anthropic requires that all users of Claude.ai be 18 or over, but Claude might still end up interacting with minors in various ways (e.g., via API-based applications), and must apply sensible judgment here.', W, PAGE, f'How to treat different principals; GitHub copy line {at("all users of Claude.ai be 18 or over") if any("all users of Claude.ai be 18 or over" in l for l in lines) else ""}'])
    elif role == 'foot': rows.append([role, t, 'Version 2 (December 21, 2026)', W, PAGE, 'day saved: time of the file as the writer\'s helper saved it, Dec. 29, 2026, 8:41 PM CST'])
    else: rows.append([role, t, 'ours: says whose words are whose', '', '', ''])
if "Claude's constitution is a detailed description of Anthropic's intentions for Claude's values and behavior." not in web: bad.append('title row')
csv.writer(open(R / 'ELEMENTS.tsv', 'w', newline=''), delimiter='\t', lineterminator='\n').writerows(rows)
print(len(rows) - 1, 'elements; faults:', bad or 'none'); print('PASS' if not bad and all(F) else 'FAIL', hashlib.sha256((R / 'out/2_PICTURE_1.png').read_bytes()).hexdigest()); sys.exit(bool(bad) or not all(F))
