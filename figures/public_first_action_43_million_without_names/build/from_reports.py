"""python3 -IB build/from_reports.py [--dir FOLDER]   loads the reports from the FEC (or reads them from FOLDER), and takes every payment and every name from them again."""
import csv, re, sys, time, urllib.request
from pathlib import Path
P = Path(__file__).resolve().parents[1]
def rd(n):
    with open(P / n, encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
D = Path(sys.argv[sys.argv.index('--dir') + 1]) if '--dir' in sys.argv else None
OWN = {'C00928374', 'C00928390', 'C00930503'}; iso = lambda d: d[:4] + '-' + d[4:6] + '-' + d[6:]
pay, ppl, size = [], [], 0
for r in rd('tables/reports.tsv'):
    if D: raw = (D / (r['report'] + '.fec')).read_bytes()
    else: raw = urllib.request.urlopen(urllib.request.Request(r['address'], headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read(); time.sleep(1)
    size += len(raw); lines = [l.rstrip('\r').split('\x1c') for l in raw.decode('latin-1').split('\n') if l.strip()]; h = lines[1]
    if (h[1], iso(h[13]), iso(h[14])) != (r['committee_id'], r['from'], r['through']): raise SystemExit('from_reports: FAIL the head of ' + r['report'])
    for x in lines:
        if not x[0].startswith('SA'): continue
        i = next(j for j, v in enumerate(x) if j > 12 and re.fullmatch(r'20\d{6}', v)); who = (x[6] or x[8] + ' ' + x[7]).strip(); usd = '{:.2f}'.format(float(x[i + 1]))
        if 'PUBLIC FIRST ACTION' in who.upper(): pay.append((r['report'], iso(x[i]), usd, x[0]))
        elif r['committee_id'] in OWN and x[5] == 'IND': ppl.append((r['report'], who, x[i + 4].strip(), iso(x[i]), usd))
a = sorted((r['report'], r['day'], r['dollars'], r['line']) for r in rd('tables/from_public_first_action.tsv')); b = sorted((r['report'], r['name'], r['employer_as_printed'], r['day'], r['dollars']) for r in rd('tables/people_in_the_super_pacs.tsv'))
if sorted(pay) != a or sorted(ppl) != b: raise SystemExit('from_reports: FAIL the lines are not the tables')
print(len(pay), 'payments,', len(ppl), 'gifts by name,', '{:.1f} MB'.format(size / 1e6)); print('from_reports: PASS')
