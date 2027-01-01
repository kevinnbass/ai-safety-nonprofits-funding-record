#!/usr/bin/env python3
"""Situational Awareness LP: makes the tables from sources/ and tests every number of the post and the card.
  python3 build/count.py           writes tables/*.tsv, then tests
  python3 build/count.py --check   writes nothing; exit 1 when a number or a table has changed
Python 3, standard library only."""
import csv, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def tsv(n):
    with open(f'{ROOT}/sources/{n}.tsv', encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t'))
Q = tsv('quarters'); H = tsv('holdings_three_reports'); D = tsv('form_d')
I = lambda r, k: int(r[k])
def rising(r): return I(r, 'shares_dollars') + I(r, 'calls_dollars')
def hold(day): return {(r['cusip'], r['kind']): r for r in H if r['report_date'] == day}
def gone():
    """June positions by June value: kept = the share count of September as a part of June's"""
    a, b = hold('2026-06-30'), hold('2026-09-30'); o = []
    for k, r in a.items():
        keep = min(1, int(b[k]['shares']) / int(r['shares'])) if k in b else 0; v = int(r['value_dollars']); o.append((r['company'], r['kind'], r['shares'], b[k]['shares'] if k in b else '0', v, round(v * (1 - keep))))
    return o
POWER = ('VISTRA CORP', 'TALEN ENERGY CORP', 'CONSTELLATION ENERGY CORP')
def tables():
    o = {'1_reported_positions_by_quarter.tsv': [['report_date', 'filing', 'lines', 'shares_dollars', 'calls_dollars', 'on_the_card_shares_and_calls_dollars', 'puts_dollars_not_on_the_card', 'whole_report_dollars']] + [[r['report_date'], r['filing'], r['lines'], r['shares_dollars'], r['calls_dollars'], rising(r), r['puts_dollars'], r['cover_total_dollars']] for r in Q]}
    o['2_first_report_december_31_2024.tsv'] = [['company', 'shares', 'value_dollars', 'sells_electricity']] + [[r['company'], r['shares'], r['value_dollars'], 'yes' if r['company'] in POWER else 'no'] for r in H if r['report_date'] == '2024-12-31']
    o['3_what_was_left_of_june_2026_in_september.tsv'] = [['company', 'kind', 'shares_june_30', 'shares_september_30', 'value_june_30_dollars', 'value_at_june_prices_of_what_was_gone_dollars']] + [list(x) for x in gone()]
    return {k: '\n'.join('\t'.join(map(str, r)) for r in v) + '\n' for k, v in o.items()}
def check():
    bad = []
    def ok(what, got, want=True): print('OK ' if got == want else 'BAD', what, got, '' if got == want else f'wanted {want}'); got == want or bad.append(what)
    for n, x in tables().items():
        with open(f'{ROOT}/tables/{n}', encoding='utf-8') as f: ok('table ' + n, f.read() == x)
    q = {r['report_date']: r for r in Q}; whole = lambda d: I(q[d], 'cover_total_dollars')
    ok('eight reports', len(q), 8)
    ok('June 30 and September 30, 2026, billion', (round(whole('2026-06-30') / 1e9, 1), round(whole('2026-09-30') / 1e9, 1)), (20.2, 1.6))
    ok('cover totals in dollars', (whole('2024-12-31'), whole('2026-06-30'), whole('2026-09-30')), (254813765, 20242292228, 1577454028))
    ok('shares, calls and puts add up to the cover, to the rounding', all(abs(rising(r) + I(r, 'puts_dollars') - I(r, 'cover_total_dollars')) < 30000 for r in Q))
    ok('the lines added up again', [d for d in ('2024-12-31', '2026-06-30', '2026-09-30') if len([r for r in H if r['report_date'] == d]) != I(q[d], 'lines') or abs(sum(int(r['value_dollars']) for r in H if r['report_date'] == d) - whole(d)) >= 30000], [])
    ok('lines and shares agree with the second copy', all(r['lines'] == r['lines_at_13f_info'] and abs(I(r, 'shares_dollars') / 1000 - I(r, 'shares_at_13f_info_thousand')) < 30 for r in Q))
    ok('bars of the card, billion', [round(rising(r) / 1e9, 1) for r in Q], [0.3, 1.0, 1.6, 3.3, 5.5, 5.2, 20.2, 1.6])
    ok('puts of March 31, 2026, billion', round(I(q['2026-03-31'], 'puts_dollars') / 1e9, 1), 8.5)
    f = [r for r in H if r['report_date'] == '2024-12-31']; ok('first report: companies, sellers of electricity', (len({r['company'] for r in f}), sum(r['company'] in POWER for r in f)), (6, 3))
    g = gone(); drop = whole('2026-06-30') - whole('2026-09-30'); part = sum(x[5] for x in g) / sum(x[4] for x in g)
    ok('of the June positions gone by September, at June prices, percent', round(100 * part), 97); ok('that is most of the drop', sum(x[5] for x in g) > .5 * drop)
    ok('newest form of 2025: dollars, investors', (I(D[-1], 'sold_dollars'), I(D[-1], 'investors')), (1025510000, 66)); ok('in billion', round(I(D[-1], 'sold_dollars') / 1e9, 2), 1.03)
    print('ALL OK' if not bad else f'{len(bad)} BAD'); return bool(bad)
if __name__ == '__main__':
    if '--check' not in sys.argv:
        for n, x in tables().items():
            with open(f'{ROOT}/tables/{n}', 'w', encoding='utf-8') as f: f.write(x)
    sys.exit(check())
