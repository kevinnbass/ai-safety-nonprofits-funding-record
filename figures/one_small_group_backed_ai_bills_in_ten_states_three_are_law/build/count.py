"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --check --papers FOLDER  (needs pdftotext)"""
import hashlib, html, re, subprocess, sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(O / 'build'))
import draw_card
F = []


def ok(x, w):
    if not x:
        F.append(w)


def norm(t):
    return re.sub(r'[\W_]+', '', t).lower()


T, LI, AL = ((O / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
B, M, P, Q = (draw_card.table('tables/' + n + '.tsv') for n in ('bills', 'money', 'people', 'quotations'))
S = draw_card.table('sources.tsv')
AD = {z['address'] for z in S}
TITLE = 'One small group backed AI bills in ten states. Three are law.'
ok(T.split('\n')[0] == '# ' + TITLE and ' '.join(x.strip() for x in draw_card.HEAD) == TITLE and TITLE in AL, 'the title')
ok(f'![{AL}](CARD.png)' in T, 'the words under the picture')
# the count, worked out again from the rows
ai = [r for r in B if r['about'] == 'AI']
law = sorted(r['state'] for r in ai if r['law'] == 'yes')
ok(len(B) == 14 and len(ai) == 12 and len({r['bill'] for r in B}) == 14, 'the bills')
ok(len({r['state'] for r in ai}) == 10 and {r['state'] for r in B} == {r['state'] for r in ai}, 'ten states')
ok(law == ['California', 'Illinois', 'New York'] and all(r['status'].startswith('Signed') == (r['law'] == 'yes') for r in B), 'three laws')
ok(sorted(r['state'] for r in ai if r['checkers'] == 'required') == ['California', 'Illinois', 'Massachusetts', 'Michigan', 'New Jersey'], 'five with checkers')
ok(all(s in AL for s in {r['state'] for r in ai}), 'the states in the words under the picture')
m = {r['what']: int(r['value']) for r in M}
took = m['Taken in, 2024'] + m['Taken in, 2025']
for v in (m['Taken in, 2024'], m['Taken in, 2025'], took, took - 520000, m['Paid for lobbying, 2025'], m['Spent in all, 2025']):
    ok(f'${v:,}' in T, f'the sum {v}')
ok(2 * m['Paid for lobbying, 2025'] > m['Spent in all, 2025'], 'half for lobbying')
ok(took - 520000 > 5 * 10**6 and round(took / 10**6, 1) == 5.5, 'more than $5 million')
try:
    for a, b in draw_card.lines():
        ok(a in AL and b in AL, 'a line of the card: ' + a)
except (ValueError, KeyError) as x:
    F.append('the lines of the card: ' + str(x))
for r in B:
    ok(f"| {r['state']} | {r['bill']} | {r['about']} | {r['status']} | [{r['its_part']}]({r['paper']}) |" in T, 'the row ' + r['bill'])
    for k in ('paper', 'checkers_paper'):
        ok(r[k] == '-' or r[k] in AD, 'no source: ' + r[k])
for r in M + P + Q:
    ok(r['paper'] in AD, 'no source: ' + r['paper'])
for a in re.findall(r'\]\(([^)\s]+)\)', T + LI):
    ok(a in AD if a.startswith('http') else (O / a).exists(), 'address ' + a)
for z in S:
    ok(re.fullmatch('[0-9a-f]{64}', z['sha256_of_the_saved_file']), 'hash of ' + z['source_id'])
w = re.search(r'\bbought\b|\bcoordinat|\bon the payroll|\bshell\b|\billegal|/home/|/mnt/', T + AL + LI, re.I)
ok(not w, 'a word that must not stand')
try:
    n = draw_card.difference(draw_card.draw())
except (ValueError, KeyError, OSError) as x:
    n = -1
    F.append('the card cannot be drawn: ' + str(x))
ok(n == 0, f'the card: {n} pixels differ')
print(n, 'pixels of the card differ')
if '--papers' in sys.argv:
    D = Path(sys.argv[sys.argv.index('--papers') + 1])
    text = {}
    for z in S:
        p = D / z['file']
        raw = p.read_bytes()
        ok(hashlib.sha256(raw).hexdigest() == z['sha256_of_the_saved_file'], 'another copy: ' + z['file'])
        if raw[:4] == b'%PDF':
            t = subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, check=True).stdout.decode()
            t = re.sub(r'(?m)^\s*\d+\s{2,}', '', t)
        elif raw[:2] == b'PK':
            t = ''
        else:
            t = raw.decode('utf-8', 'replace')
            if '<' in t[:300]:
                t = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', t)))
        text[z['address']] = norm(t)
    c = [(r['exact_words'], r['paper']) for r in B + P] + [(r['words'], r['paper']) for r in Q] + [(r['checkers_words'], r['checkers_paper']) for r in B if r['checkers_words'] != '-']
    c += [(str(m['Taken in, 2024']), M[0]['paper']), (str(m['Taken in, 2025']), M[1]['paper']), ('$383,000 Speculation: ($520,000)', M[2]['paper']), ('A6453', B[1]['paper']), (str(m['Paid for lobbying, 2025']), M[6]['paper']), (str(m['Spent in all, 2025']), M[7]['paper']),
          ('12/14/2026 vetoed memo.40', next(z['address'] for z in S if 'A3283' in z['what'])), ("Secure AI Project", B[8]['paper']), ("Secure AI Project", B[10]['paper']), ("Secure AI Project", B[11]['paper'])]
    for q, a in c:
        ok(norm(q) in text[a], 'not in the paper: ' + q[:70])
    ok(norm('words that stand in no paper at all') not in ''.join(text.values()), 'the control')
    print(len(c), 'passages looked up in', len(S), 'papers')
print(len(B), 'bills,', len(ai), 'on AI,', len({r['state'] for r in ai}), 'states,', len(law), 'laws')
for x in F[:30]:
    print('FAULT', x)
print('count: FAIL' if F else 'count: PASS')
sys.exit(1 if F else 0)
