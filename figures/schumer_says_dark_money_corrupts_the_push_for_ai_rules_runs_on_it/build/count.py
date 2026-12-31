"""count.py : counts the three shares again, compares them with the card, the page and the limits, and draws the card again."""
import csv, json, subprocess, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parents[1]
bad = []
need = lambda ok, what: ok or bad.append(what)
N = list(csv.DictReader(open(R/'tables/the_155.tsv', encoding='utf-8'), delimiter='\t'))
need(len(N) == 155, '155 networks')
share = lambda r: round(100*int(r['from_nonprofits_without_names'])/int(r['money_from_outside']), 1)
for r in N:
    need(abs(share(r)-float(r['share'])) < .11, 'share of '+r['network'])
by = {r['network']: r for r in N}
pf, lf, middle = share(by['Public First']), share(by['Leading the Future']), sorted(float(r['share']) for r in N)[77]
need((pf, lf, middle) == (84.6, 5.0, 7.3), str((pf, lf, middle)))
need(sum(float(r['share']) > pf for r in N) == 12, 'twelve with a larger share')
T = {r['super_pac']: r for r in csv.DictReader(open(R/'tables/the_three_super_pacs.tsv', encoding='utf-8'), delimiter='\t')}
a = T['All three, each dollar counted once']
need(round(float(a['money_in'])) == int(by['Public First']['money_from_outside']) and round(float(a['from_Public_First_Action'])) == int(by['Public First']['its_dollars']), 'the three super PACs')
total = sum(int(r['money_from_outside']) for r in N); dark = sum(int(r['from_nonprofits_without_names']) for r in N)
need(round(100*dark/total) == 26, 'all dollars')
c = json.loads((R/'build/card.json').read_text(encoding='utf-8'))
need([r['value'] for r in c['bars']['rows']] == [pf, middle, lf] and [r['label'] for r in c['bars']['rows']] == ['85%', '7%', '5%'], 'the bars')
p = (R/'README.md').read_text(encoding='utf-8'); l = (R/'LIMITS.md').read_text(encoding='utf-8')
for s in ('$28,766,318', '$24,334,053', '84.6%', '$79,850,000', '$4,000,000', '5.0%', '7.3%'):
    need(s in p, 'the page lacks '+s)
need('26 percent' in l and 'Twelve networks' in l, 'the limits')
with tempfile.TemporaryDirectory() as d:
    subprocess.run([sys.executable, '-B', str(R/'build/bigcard.py'), str(R/'build/card.json'), d+'/CARD.png'], check=True, stdout=subprocess.DEVNULL)
    from PIL import Image, ImageChops
    need(ImageChops.difference(Image.open(d+'/CARD.png').convert('RGB'), Image.open(R/'CARD.png').convert('RGB')).getbbox() is None, 'the card is drawn differently')
print(f'{len(N)} networks, ${total:,}; Public First {pf}%, middle {middle}%, Leading the Future {lf}%')
sys.exit('FAIL: '+'; '.join(bad)) if bad else print('count: PASS')
