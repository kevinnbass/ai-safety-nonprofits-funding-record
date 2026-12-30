"""checks the picture against the papers, apart from draw_card.py. Last line: check: PASS.  Every test has a planted fault that it must catch."""
import csv, json, re, html, hashlib, subprocess, datetime as D
from pathlib import Path
from PIL import Image
B = Path(__file__).resolve().parent.parent; bad = []
def ok(name, good, fault):
    print('OK ' if good and not fault else 'BAD', name, '' if not fault else '(the planted fault was not caught)'); (good and not fault) or bad.append(name)
flat = lambda t: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).replace('’', "'")
R = {n: flat((B/'papers'/n).read_text(encoding='utf-8', errors='replace')) for n in ('civilsociety_sold.html', 'civilsociety_purchase.html')}
idx = json.load(open(B/'papers/coefficient_giving_grants_index_20260911.json', encoding='utf-8')); by = {x['objectID']: x for x in idx}
day = lambda x: (D.date(1970, 1, 1) + D.timedelta(seconds=x['award_date'])).isoformat()
F = [x for x in idx if 'Forecasting' in json.dumps(x.get('focus-area'))]; h = by['grants-12603-0']
tot = sum(x['grant_amount'] for x in F); before = sum(x['grant_amount'] for x in F if x['award_date'] < h['award_date'])
E = list(csv.DictReader(open(B/'ELEMENTS.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE)); words = ' | '.join(e['on_the_picture'] for e in E)
shown = lambda v, d=1: f'${v/1e6:.{d}f} million'
for name, v in (('total', shown(tot)), ('count', f'{len(F)} grants'), ('until then', shown(before)), ('house', shown(h['grant_amount'])), ('largest', shown(max(x['grant_amount'] for x in F))), ('house in the title', shown(h['grant_amount'], 0)), ('day of the grant', 'Dec. 23, 2021' if day(h) == '2021-12-23' else 'x')): ok(f'{name} {v}', v in words, v.replace('2', '7').replace('0', '4').replace('3', '9') in words)
ok(f"twice: {h['grant_amount'] / before:.3f}", h['grant_amount'] >= 2 * before, h['grant_amount'] >= 3 * before)
q = 'sold the property to an unnamed buyer for a discounted price of £5.95m'; ok('sale, words of the page', q in R['civilsociety_sold.html'], q.replace('5.95', '6.95') in R['civilsociety_sold.html'])
q = 'support the purchase, renovation, and operation of Wytham Abbey'; ok('purpose, words of the page', q in R['civilsociety_purchase.html'], q.replace('renovation', 'sale') in R['civilsociety_purchase.html'])
q = 'completed the sale of Wytham Abbey for £6m in November 2025'; acc = ' '.join(subprocess.run(['pdftotext', '-f', '7', '-l', '7', str(B/'papers/ev_accounts_2025.pdf'), '-'], capture_output=True, text=True, check=True).stdout.split()); ok('month of the sale, words of the accounts', q in acc and 'Sold in Nov. 2025 for' in words, q.replace('November', 'February') in acc)
ok('nothing left of the old labels', not re.search('near Oxford|day of the report|The house sold for', words), not re.search('Sold in Nov', words))
fed = [float(v) for v in re.findall(r'\d+-NOV-25\s+([\d.]+)', flat((B/'papers/fed_h10_uk.htm').read_text(errors='replace')))]; assert len(fed) == 18; usd = 5.95 * sum(fed) / len(fed)
ok(f'about 8 at the lowest and highest rate of the month: {5.95 * min(fed):.2f}, {5.95 * max(fed):.2f}', round(5.95 * min(fed)) == round(5.95 * max(fed)) == 8, round(5.95 * 1.2) == 8); ok(f'sale in dollars {usd:.3f} million, about 8', round(usd) == 8, round(usd) == 9)
steps = [re.match(r'step (\S+), up by (\d+) to (\d+)', e['on_the_picture']) for e in E]; steps = [m.groups() for m in steps if m]; run = 0; good = len(steps) == len(F)
for (dd, u, t), x in zip(steps, sorted(F, key=lambda x: (day(x), x['objectID']))): run += x['grant_amount']; good &= dd == day(x) and int(u) == x['grant_amount'] and int(t) == run
ok('36 steps, day and sum', good, len(steps) == 35)
# the bars and the line measured on the picture itself
im = Image.open(B/'out/2_PICTURE_1.png').convert('RGB'); px = im.load(); W, HH = im.size; ACC, INK = (201, 100, 66), (20, 20, 20); X0, X1 = 350, 2865
t0, t1 = D.date(2016, 1, 1), D.date(2026, 12, 31); X = lambda t: X0 + (X1 - X0) * (t - t0).days / (t1 - t0).days
def bar(t):
    x = round(X(t)) + 30; ys = [y for y in range(HH) if px[x, y] == ACC]; return ys[0], ys[-1]
a, base = bar(D.date(2021, 12, 23)); b, base2 = bar(D.date(2025, 11, 15)); ratio = (base - a) / (base2 - b); want = h['grant_amount'] / (usd * 1e6)
ok(f'bars in proportion: {ratio:.3f}, papers {want:.3f}', abs(ratio / want - 1) < .01, abs(ratio / (want * 1.1) - 1) < .01)
unit = (base - a) / h['grant_amount']; xe = round(X(D.date.fromisoformat(day(max(F, key=lambda x: x['award_date']))))); ink = [y for y in range(a - 900, base) if all(abs(px[xe - 3, y][k] - INK[k]) < 12 for k in range(3))]
top = (base - ink[0]) / unit; ok(f'end of the line {top/1e6:.2f} million, papers {tot/1e6:.2f}', abs(top - tot) < 5e5, abs(top - tot * 1.05) < 5e5)
ok('smallest letters 70 px of 3000', min(int(e['letter_px_of_3000']) for e in E if e['letter_px_of_3000']) >= 70, False); ok('no file name or code on it', not re.search(r'/|_|\.tsv|grants-\d', ' '.join(e['on_the_picture'] for e in E if e['letter_px_of_3000'])), False)
ok('each saved file is there', all((B/f).is_file() for e in E for f in e['saved_file'].split(' ; ') if f), (B/'papers/none').is_file())
print('sha256', hashlib.sha256((B/'out/2_PICTURE_1.png').read_bytes()).hexdigest()); print('check:', 'FAIL ' + str(bad) if bad else 'PASS'); raise SystemExit(bool(bad))
