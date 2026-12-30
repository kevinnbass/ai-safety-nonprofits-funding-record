"""draws out/2_PICTURE_1.png from tables/ and papers/. Every word drawn goes through say(), which writes ELEMENTS.tsv, so no word on the picture is unknown.
python3 -I build/draw_card.py     needs pillow 12.1.1; fonts, page and cut functions are the picture lab's (read only)."""
import csv, datetime as D, hashlib, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True
LAB = Path('lab'); sys.path.insert(0, str(LAB))
import draw as K
B = Path(__file__).resolve().parent.parent
PAPER, INK, INK2, MUTED, LINE, PANEL, ACC, ACCT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#e6e1d4', '#c96442', '#9a3e20'
W, M = 3000, 135
LIST = 'https://coefficientgiving.org/grants/'; LISTF = 'papers/coefficient_giving_grants_index_20260911.json'
SOLD = 'https://www.civilsociety.co.uk/news/historic-manor-house-sold-by-crypto-backed-charity-for-under-6m-amid-closure-plans.html'; SOLDF = 'papers/civilsociety_sold.html'
BUY = 'https://www.civilsociety.co.uk/news/15m-oxford-property-purchase-not-funded-by-failed-crypto-platform-says-charity.html'; BUYF = 'papers/civilsociety_purchase.html'
FED = 'https://www.federalreserve.gov/releases/h10/hist/dat00_uk.htm'; FEDF = 'papers/fed_h10_uk.htm'
ACCS = 'https://register-of-charities.charitycommission.gov.uk/en/charity-search/-/charity-details/5026843/accounts-and-annual-returns'; ACCF = 'papers/ev_accounts_2025.pdf'
tab = lambda n: list(csv.DictReader(open(B/'tables'/n, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
G = tab('forecasting_grants.tsv'); H = {r['what']: r for r in tab('house.tsv')}
usd = [int(r['usd']) for r in G]; total = sum(usd); house = int(H['committed']['usd']); sold = int(H['sold']['usd']); pounds = int(H['sold']['pounds'])
date = D.date.fromisoformat; hd, sd = date(H['committed']['date']), date(H['sold']['date'])
until = sum(u for u, r in zip(usd, G) if date(r['date']) < hd); assert house > 2 * until
mio = lambda v, d=1: f'${v / 1e6:.{d}f} million'
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
said = lambda d: f'{MON[d.month - 1]} {d.day}, {d.year}'
big = lambda who, y: next(i for i, r in enumerate(G) if who in r['grantee'] and r['date'][:4] == y)

im = Image.new('RGB', (W, 6000), PAPER); d = ImageDraw.Draw(im); E = []; BOX = []
def say(xy, t, f, fill, anchor='ls', src=('', '', '', ''), plate=False):
    """draws one line of words and writes down where each comes from: exact words of the paper, address, saved file, place"""
    b = d.textbbox(xy, t, font=f, anchor=anchor); assert b[0] >= 60 and b[2] <= W - 60, (t, b)
    for q, o in BOX: assert b[2] <= q[0] or b[0] >= q[2] or b[3] <= q[1] or b[1] >= q[3], ('touching', t, o)
    BOX.append((b, t)); plate and d.rectangle([b[0] - 12, b[1] - 8, b[2] + 12, b[3] + 8], fill=PAPER); d.text(xy, t, font=f, fill=fill, anchor=anchor); E.append([t, f.size, *src]); assert f.size >= 70, t; return b
S, I = K.serif, K.inter
row = lambda i: (f"{G[i]['date']} | {G[i]['grantee']} | {G[i]['title']} | grant_amount {G[i]['usd']}", G[i]['address'], LISTF, G[i]['id'])
SUM = ('sum of grant_amount over the 36 records whose focus-area is "Forecasting"', LIST, LISTF, 'tables/forecasting_grants.tsv, all rows')
HOUSE = (f"Event Venue | Effective Ventures Foundation | grant_amount {house} | award_date {H['committed']['date']}", H['committed']['note'].split(' | ')[-1], LISTF, 'grants-12603-0')
PURP = ('it awarded a grant of £17m to EVF in December 2021 “to support the purchase, renovation, and operation of Wytham Abbey”', BUY, BUYF, 'paragraph beginning "Open Philanthropy, a philanthropic funder"')
SALE = ('sold the property to an unnamed buyer for a discounted price of £5.95m, its recently published accounts confirm.', SOLD, SOLDF, 'paragraph beginning "The charity, formerly known as"')
MONTH = ('After the year ended, the Charity entered into a sales agreement and completed the sale of Wytham Abbey for £6m in November 2025.', ACCS, ACCF, 'PDF page 7, printed page 5')
RATE = (f"18 daily rates, 3-NOV-25 to 28-NOV-25, mean {H['sold']['rate']}", FED, FEDF, 'rows of NOV-25; 5,950,000 pounds times their mean')
CHAR = ('A charity that pays for AI safety', LIST, LISTF, 'focus-area "Navigating Transformative AI" in the same index; words of the post')

# ---- head
y = 222
say((M, y), f'{mio(total)} to predict the future.', S(160), INK, src=SUM); y += 190
say((M, y), f'{mio(house, 0)} for a manor house.', S(160), ACCT, src=(HOUSE[0] + ' || ' + PURP[0], *HOUSE[1:])); y += 112
say((M, y), 'Committed by Coefficient Giving, a charity that pays for AI safety', I(76), INK2, src=CHAR); y += 60
d.rectangle([M, y, W - M, y + 3], fill=LINE); y += 104
say((M, y), 'December 2021: one house gets twice all the forecasting money so far', I(80, 700), INK, src=(f'{house} against {until}: sum of the forecasting grants dated before {hd}', LIST, LISTF, 'own sum from the two tables')); y += 60

# ---- the time line: one scale of dollars, one of days
X0, X1, Y1, Y0 = M + 215, W - M, y + 70, y + 70 + 1360; T0, T1 = date('2016-01-01'), date('2026-12-31'); TOP = 52e6
X = lambda t: X0 + (X1 - X0) * (t - T0).days / (T1 - T0).days
Y = lambda v: Y0 - (Y0 - Y1) * v / TOP
pts = [(X(T0), Y0)]; run = 0
for r, u in zip(G, usd): pts += [(X(date(r['date'])), Y(run)), (X(date(r['date'])), Y(run + u))]; run += u
d.polygon(pts + [(pts[-1][0], Y0)], fill=PANEL)
for v in range(0, 51, 10):
    d.rectangle([X0, Y(v * 1e6) - 1, X1, Y(v * 1e6) + 2], fill=MUTED if v == 0 else LINE if v * 1e6 else LINE)
    say((X0 - 24, Y(v * 1e6)), f'${v}M' if v else '$0', I(70), MUTED, 'rm', ('scale', '', '', ''))
d.line(pts, fill=INK, width=9, joint='curve')
BW = 64
for t, v in ((hd, house), (sd, sold)): d.rectangle([X(t), Y(v), X(t) + BW, Y0 - 2], fill=ACC)
for yy in range(2016, 2027, 2): say(((X(date(f'{yy}-01-01')) + X(date(f'{yy}-12-31'))) / 2, Y0 + 82), str(yy), I(70), MUTED, 'ms', ('scale', '', '', ''))
# labels of the house
xh = X(hd) - 34
say((xh, Y(house) - 44), 'To buy, renovate and run a manor house', I(72, 600), ACCT, 'rs', PURP, True)
say((xh, Y(house) + 76), mio(house), S(124), ACCT, 'rs', HOUSE, True)
say((xh, Y(house) + 176), f'one grant, {said(hd)}', I(72, 600), ACCT, 'rs', HOUSE, True)
xs = X(sd) - 34
say((xs, Y(sold) + 14), f'Sold in {MON[sd.month - 1]} {sd.year} for', I(72, 600), ACCT, 'rs', MONTH)
say((xs, Y(sold) + 124), 'about ' + mio(sold, 0), S(96), ACCT, 'rs', RATE)
# labels of the forecasting line
xu = X(date(G[big('Applied Research', '2021')]['date'])) - 30
say((xu, Y(until) + 30), mio(until), I(72, 700), INK, 'rs', (f'sum of the grants dated before {hd}', LIST, LISTF, 'tables/forecasting_grants.tsv, running_total'), True)
say((xu, Y(until) + 112), 'all forecasting until then', I(72), INK2, 'rs', (f'sum of the grants dated before {hd}', LIST, LISTF, 'tables/forecasting_grants.tsv, running_total'), True)
i = big('Forecasting Research Institute', '2025'); x = X(date(G[i]['date'])) - 34; top = Y(int(G[i]['running_total'])); gd = date(G[i]['date'])
say((x, Y(total) + 26), f'{mio(total)} for forecasting', I(80, 700), INK, 'rs', SUM, True)
say((x, Y(total) + 122), f'{len(G)} grants, each step is one grant', I(72), INK2, 'rs', SUM)
say((x, top + 128), 'Forecasting Research Institute', I(72), INK2, 'rs', row(i), True); say((x, top + 214), f'{mio(usd[i])}, {MON[gd.month - 1]} {gd.year}', I(72, 700), INK, 'rs', row(i))
y = Y0 + 82 + 60
d.rectangle([M, y, W - M, y + 3], fill=LINE); y += 104

# ---- the paper that reports the sale, its own words
say((M, y), 'The charity that got the grant sold it: Civil Society News, Feb. 17, 2026', I(74, 700), INK, src=('purchased by the Effective Ventures Foundation (EV UK) in April 2022, with £17m in non-crypto support from Coefficient Giving ; 17 Feb 2026', SOLD, SOLDF, 'date under the headline')); y += 44
p = dict(source=dict(file=SOLDF)); pim, ws = K.page(B, p['source'])
c = K.cut(B, p, {'from': 'The charity, formerly known as', 'to': 'recently published accounts confirm.', 'mark': ['sold the property to an unnamed buyer for a discounted price of £5.95m,']}, pim, ws)
assert all(c['whole']) and not c['shaved'], (c['whole'], c['shaved'])
pad = 34; w = W - 2 * M - 2 * pad; q = c['im'].resize((w, round(c['im'].height * w / c['im'].width)), Image.LANCZOS)
d.rectangle([M, y, W - M, y + q.height + 2 * pad], fill=q.getpixel((3, 3)), outline=LINE, width=5); im.paste(q, (M + pad, y + pad)); y += q.height + 2 * pad
E.append([c['seen'], round(c['h'] * w / c['im'].width), 'page crop, original letters: ' + c['seen'], SOLD, SOLDF, 'paragraph beginning "The charity, formerly known as"'])
E.append(['yellow mark: ' + c['marks'][0], '', c['marks'][0], SOLD, SOLDF, 'same paragraph'])
# ---- foot
y += 100
for t, s in (('Grants are commitments. The house grant was to buy, renovate and run it.', PURP),
             ('The sale, £5.95 million, is at the average exchange rate of November 2025.', (SALE[0] + ' || ' + RATE[0], SOLD + ' ; ' + FED, SOLDF + ' ; ' + FEDF, SALE[3] + ' ; ' + RATE[3])),
             ('Sources: Coefficient Giving’s list of grants, saved Sept. 11, 2026;', ('name of the paper and the day it was saved', LIST, LISTF, 'file date 2026-09-11')),
             ('Effective Ventures Foundation’s accounts to June 30, 2025;', ('TRUSTEES\' REPORT (CONTINUED) FOR THE YEAR ENDED 30 JUNE 2025', ACCS, ACCF, 'head of PDF page 7')),
             ('Civil Society News, Feb. 22, 2023 and Feb. 17, 2026; Federal Reserve.', ('22 Feb 2023 ; 17 Feb 2026 ; table H.10', BUY + ' ; ' + SOLD + ' ; ' + FED, BUYF + ' ; ' + SOLDF + ' ; ' + FEDF, 'dates under the headlines'))):
    say((M, y), t, I(70), MUTED, src=s); y += 96
im = im.crop((0, 0, W, round(y - 10))); assert im.height <= 1.25 * W, im.height / W
o = B/'out'; o.mkdir(exist_ok=True); im.save(o/'2_PICTURE_1.png')
for n in (390, 1000): im.resize((n, round(im.height * n / W)), Image.LANCZOS).save(B/f'preview{n}.png')
marks = [[f"step {r['date']}, up by {r['usd']} to {r['running_total']}", '', *row(k)] for k, r in enumerate(G)] + [[f'bar at {hd}, {house} high', '', *HOUSE], [f'bar at {sd}, {sold} high', '', MONTH[0] + ' || ' + SALE[0] + ' || ' + RATE[0], ACCS + ' ; ' + SOLD + ' ; ' + FED, ACCF + ' ; ' + SOLDF + ' ; ' + FEDF, 'tables/house.tsv; the paper gives only the month, the bar begins at its middle']]
with open(B/'ELEMENTS.tsv', 'w', encoding='utf-8') as f:
    f.write('on_the_picture\tletter_px_of_3000\texact_words_of_the_paper\taddress\tsaved_file\tplace\n')
    for r in E + marks: f.write('\t'.join(str(v).replace('\t', ' ').replace('\n', ' ') for v in r) + '\n')
print(im.size, round(im.height / W, 3), 'crop letters on a 400 phone', round(c['h'] * w / c['im'].width * 400 / W, 1), hashlib.sha256((o/'2_PICTURE_1.png').read_bytes()).hexdigest())
