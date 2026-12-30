"""makes tables/ from the saved papers. No number is typed: each is read from its paper."""
import json, re, html, subprocess, datetime as D
from pathlib import Path
B = Path(__file__).resolve().parent.parent; P = B/'papers'
def num(x): return int(x)
def rows(name, head, R):
    with open(B/'tables'/name, 'w', encoding='utf-8') as f:
        f.write('\t'.join(head)+'\n'); [f.write('\t'.join(str(r[h]) for h in head)+'\n') for r in R]
idx = json.load(open(P/'coefficient_giving_grants_index_20260911.json', encoding='utf-8'))
day = lambda t: D.datetime.fromtimestamp(t, D.timezone.utc).date().isoformat()
G = []
for x in idx:
    labels = [v for k, v in x.items() if 'focus' in k]; labels = [y for v in labels for y in (v if isinstance(v, list) else [v])]
    if 'Forecasting' in labels: G.append(dict(id=x['objectID'], date=day(x['award_date']), usd=num(x['grant_amount']), grantee='; '.join(x['organization_name']), title=x['title'], address=x['url']))
G.sort(key=lambda r: (r['date'], r['id'])); s = 0
for r in G: s += r['usd']; r['running_total'] = s
rows('forecasting_grants.tsv', ['date', 'usd', 'running_total', 'grantee', 'title', 'id', 'address'], G)
H = [x for x in idx if x['objectID'] == 'grants-12603-0']; assert len(H) == 1; h = H[0]
fed = (P/'fed_h10_uk.htm').read_text(encoding='utf-8', errors='replace'); fx = dict(re.findall(r'(\d{1,2}-[A-Z]{3}-\d{2})\s*</t[hd]>\s*<td[^>]*>\s*([\d.]+)', fed))
page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', (P/'civilsociety_sold.html').read_text(encoding='utf-8'))))
m = re.findall(r'sold the property to an unnamed buyer for a discounted price of £([\d.]+)m', page); assert set(m) == {'5.95'}, m
pounds = round(float(m[0])*1e6)
acc = re.sub(r'\s+', ' ', subprocess.run(['pdftotext', '-f', '7', '-l', '7', '-layout', str(P/'ev_accounts_2025.pdf'), '-'], capture_output=True, text=True, check=True).stdout)
m = re.findall(r'completed the sale of Wytham Abbey for £6m in (\w+) (\d{4})\.', acc); assert len(m) == 1, m
month = D.datetime.strptime(' '.join(m[0]), '%B %Y').date(); daily = [float(v) for k, v in fx.items() if k.endswith(month.strftime('-%b-%y').upper())]; assert len(daily) == 18, daily
rate = round(sum(daily)/len(daily), 4)
rows('house.tsv', ['what', 'date', 'usd', 'pounds', 'rate', 'note'], [
 dict(what='committed', date=day(h['award_date']), usd=num(h['grant_amount']), pounds='', rate='', note=f"{h['title']} | {h['organization_name'][0]} | {h['url']}"),
 dict(what='sold', date=month.replace(day=15).isoformat(), usd=round(pounds*rate), pounds=pounds, rate=rate, note=f'the accounts give only the month, drawn at its middle; mean of the {len(daily)} daily Federal Reserve rates of that month, {min(daily)} to {max(daily)}')])
until = sum(r['usd'] for r in G if r['date'] < day(h['award_date']))
print(len(G), s, 'house', h['grant_amount'], 'until then', until, 'times', h['grant_amount']/until, 'sale', pounds*rate, rate)
