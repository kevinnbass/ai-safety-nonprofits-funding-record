"""What California's Proposition 12 did to the price of pork, who paid for the campaign, and what the same fund gave to a group on AI laws.
python3 -IB data/count_bacon.py FOLDER     FOLDER holds the saved papers of sources.tsv; needs pdftotext
Prices and the $352.8 million are read out of two papers of the Agricultural Risk Policy Center, the campaign out of the state's register, the fund's payments out of its tax returns."""
import csv
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

FUND, GROUP = '812644663', '933248564'    # Open Philanthropy Action Fund, now Coefficient Giving Action Fund; Americans for Responsible Innovation
CAMPAIGN = ('2210948', '2242740', '2296908', '2313069', '2349298')    # the reports of committee 1399103, Yes on Prop 12
RETURNS = {2024: ('X0420__form_990_for_2024_open_philanthropy_action_fund_no__532d78e8e0.xml', 'X0419__form_990_for_2024_americans_for_responsible_innova__0640156ddd.xml'),
           2025: ('X0230__form_990_for_2025_coefficient_giving_action_fund__82bf9ea14e.xml', 'X0229__form_990_for_2025_americans_for_responsible_innova__247d22b3b5.xml')}
usd = lambda v: f'${v:,.0f}'


def tsv(folder, name):
    return list(csv.DictReader(open(Path(folder) / name, encoding='utf-8', errors='replace'), delimiter='\t'))


def study(folder):
    """the paper of April 2026 as text"""
    return subprocess.run(['pdftotext', '-layout', str(Path(folder) / 'arpc_2026_06.pdf'), '-'], capture_output=True, check=True).stdout.decode('utf-8', 'replace')


def prices(folder):
    """cut, percent by the paper of 2025, percentage points by the paper of 2026"""
    t = ' '.join((Path(folder) / 'ndsu_white_paper_2025_03.txt').read_text(encoding='utf-8').split())
    m = re.search(r'about ([\d.]+) percent for loins, ([\d.]+) percent for ribs, ([\d.]+) percent for shoulders, and ([\d.]+) percent for bacon', t)
    a = dict(zip(('loins', 'ribs', 'shoulders', 'bacon'), m.groups()))
    b = {k.lower(): v for k, v in re.findall(r'^\s+(Loins|Ribs|Shoulders?|Bacon)\s+[+-][\d.]+\s+[+-][\d.]+\s+\+([\d.]+)\s*$', study(folder), re.M)}
    return [(k, a[k], b.get(k) or b[k.rstrip('s')]) for k in a]


def more(folder):
    """California: million pounds, dollars a pound more, million dollars more"""
    m = re.search(r'^\s+California\s+([\d.]+)\s+[\d,.]+\s+[\d.]+\s+([\d.]+)\s+([\d.]+)\s*$', study(folder), re.M)
    return tuple(map(float, m.groups()))


def campaign(folder):
    """the givers of the campaign for the law, biggest first; private people without their names"""
    R = [r for r in tsv(folder, 'campaign_gifts_yes.tsv') if r['filing_id'] in CAMPAIGN]
    last = defaultdict(int)
    for r in R:
        last[r['filing_id']] = max(last[r['filing_id']], int(r['amend_id']))
    t = defaultdict(float)
    for r in R:
        if int(r['amend_id']) == last[r['filing_id']] and r['form_type'] in ('A', 'C') and not r['memo_code']:
            t['a private person ' + str(hash((r['ctrib_naml'], r['ctrib_namf']))) if r['ctrib_namf'] else r['ctrib_naml']] += float(r['amount'] or 0)
    return [('a private person' if k.startswith('a private person') else k, v) for k, v in sorted(t.items(), key=lambda x: -x[1])]


def whose(folder):
    """the fund's own report to California: day, dollars, contributor, for the money of October 2018"""
    L = [l.rstrip('\n').split('\t') for l in open(Path(folder) / 'action_fund_own_reports_2018.tsv', encoding='utf-8')]
    return [('2018-10-' + r[6].split('/')[1].zfill(2), float(r[7]), ' '.join(reversed(r[5].split(', ')))) for r in L if r[0] == 'gift' and r[1] == '2312533']


def paid(folder):
    """year, dollars, receiver, purpose as the fund's returns print it"""
    out = []
    for l in open(Path(folder) / 'payments.tsv', encoding='utf-8'):
        c = l.rstrip('\n').split('\t')
        if c[1] == FUND and ('EATS ACT' in l or 'Prop 12 Campaign' in l):
            out.append((int(c[2]), float(next(x for x in c[7:] if x.isdigit())), c[7], next(x for x in c[8:] if x and not x[0].isdigit())))
    for y, (f, _) in RETURNS.items():
        for m in re.findall(r'<RecipientTable>.*?</RecipientTable>', (Path(folder) / f).read_text(encoding='utf-8', errors='replace'), re.S):
            if GROUP in m:
                out.append((y, float(re.search(r'<CashGrantAmt>(\d+)<', m)[1]), 'AMERICANS FOR RESPONSIBLE INNOVATION', re.search(r'<PurposeOfGrantTxt>(.*?)<', m)[1]))
    return sorted(out, key=lambda r: (r[0], -r[1]))


def group(folder):
    """year, all gifts to Americans for Responsible Innovation by its own return, from the fund by the fund's return"""
    P = paid(folder)
    out = []
    for y, (_, f) in RETURNS.items():
        t = (Path(folder) / f).read_text(encoding='utf-8', errors='replace')
        out.append((y, float(re.search(r'<CYContributionsGrantsAmt>(\d+)<', t)[1]), sum(r[1] for r in P if r[0] == y and r[2].startswith('AMERICANS'))))
    return out


def awards(folder):
    """what the donor's list has on the law and on the bill against it"""
    R = [r for r in tsv(folder, 'funder_list_2026-12-23.tsv') if re.search(r'Prop 12|Save Our Bacon', r['title'])]
    return [(r['dated'], usd(float(r['dollars'])), 'a lawyer' if '(Contract)' in r['title'] else r['grantee'], r['title']) for r in sorted(R, key=lambda r: r['dated'])]


def tables(folder):
    P, G = paid(folder), group(folder)
    a, b = sum(g[1] for g in G), sum(g[2] for g in G)
    return {
        'prices.tsv': (['cut', 'percent_dearer_by_the_paper_of_2025', 'points_more_by_the_paper_of_2026'], prices(folder)),
        'the_fund_paid.tsv': (['year', 'dollars', 'to', 'for'], [(y, usd(v), {'Y': 'Yes on Prop 12', 'C': 'Competitive Markets Action', 'F': 'Farm Action Fund', 'A': 'Americans for Responsible Innovation'}[w[0]], f) for y, v, w, f in P]),
        'the_donors_list.tsv': (['day', 'dollars', 'to', 'title'], awards(folder)),
        'the_group.tsv': (['year', 'all_gifts', 'from_the_fund', 'share'], [(y, usd(x), usd(z), f'{100 * z / x:.0f} percent') for y, x, z in G] + [('both', usd(a), usd(b), f'{100 * b / a:.0f} percent')]),
        'the_funds_own_report.tsv': (['day', 'dollars', 'contributor'], [(d, usd(v), n) for d, v, n in whose(folder)]),
    }


if __name__ == '__main__':
    F = sys.argv[1]
    print('California, million pounds, dollars a pound, million dollars:', more(F))
    print('the two biggest givers of the campaign:', campaign(F)[:2])
    for n, (h, L) in tables(F).items():
        print(n, h)
        for r in L:
            print('  ', r)
