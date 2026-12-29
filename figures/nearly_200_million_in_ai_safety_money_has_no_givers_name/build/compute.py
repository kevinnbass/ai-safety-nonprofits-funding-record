"""The count, out of the tables alone.
python3 -IB build/compute.py --write  writes tables/groups.tsv and tables/results.tsv again

A giver counts as named when a payer's own tax return, a funder's public list or the group itself names one, with a sum.
For each group and each funder the larger of the two sums is taken, never both, and never more than the group took in.
A payment through a fund of other people's money (a donor-advised fund, for example) names no giver.
careful: an award counts from a year before the group's first return, METR's $17 million through The Audacious Project counts as named, and so does the whole list of contributors of the Machine Intelligence Research Institute.
strict: an award counts only inside a period for which there is a return, and the Audacious money counts as not named."""
import datetime as D
import sys
from collections import defaultdict
from pathlib import Path
O = Path(__file__).resolve().parent.parent
day = D.date.fromisoformat
CUT = D.date(2024, 12, 31)
BERI = 'Berkeley Existential Risk Initiative'


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(x) != len(lines[0]) for x in lines):
        raise ValueError('cells of ' + name)
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def count(rule, cut=None):
    """{group: (took in, named, not named)}"""
    slack = D.timedelta(365 if rule == 'careful' else 0)
    periods, took = defaultdict(list), defaultdict(int)
    for r in table('returns.tsv'):
        a, b = day(r['period_begin']), day(r['period_end'])
        if cut and b > cut:
            continue
        periods[r['group']].append((a, b))
        took[r['group']] += int(r['contributions']) - int(r['government_grants'])
    paid, listed = defaultdict(int), defaultdict(int)
    for r in table('payments.tsv'):
        a, b = day(r['payer_period_begin']), day(r['payer_period_end'])
        if r['kind'] == 'giver' and any(a <= q and b >= p for p, q in periods[r['group']]):
            paid[r['group'], r['family']] += int(r['dollars'])
    for r in table('awards_on_public_lists.tsv'):
        P, d = periods[r['group']], r['date']
        if d == '-':
            ok = bool(P)
        elif len(d) == 4:
            ok = any((p - slack).year <= int(d) <= q.year for p, q in P)
        else:
            d = day(d if len(d) == 10 else d + '-15')
            ok = any(p - slack <= d <= q for p, q in P)
        if ok:
            listed[r['group'], r['family']] += int(r['dollars'])
    named = defaultdict(int)
    for k in set(paid) | set(listed):
        named[k[0]] += max(paid[k], listed[k])
    # the Berkeley initiative prints its own list, and the list of 2025 isn't full yet: for each year the larger of its list and ours
    ours = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r in table('payments.tsv'):
        if r['group'] == BERI and r['kind'] == 'giver':
            ours[int(r['payer_period_end'][:4])][r['family']][0] += int(r['dollars'])
    for r in table('awards_on_public_lists.tsv'):
        if r['group'] == BERI and r['date'] != '-':
            ours[int(r['date'][:4])][r['family']][1] += int(r['dollars'])
    years = {q.year for p, q in periods[BERI]}
    by_year = {q.year: 0 for p, q in periods[BERI]}
    for r in table('returns.tsv'):
        if r['group'] == BERI and int(r['period_end'][:4]) in years:
            by_year[int(r['period_end'][:4])] = int(r['contributions']) - int(r['government_grants'])
    own = sum(min(by_year[int(r['year'])], max(int(r['with_a_name']), sum(max(x) for x in ours[int(r['year'])].values()))) for r in table('beri_own_list_by_year.tsv') if int(r['year']) in years)
    named[BERI] = max(named[BERI], own)
    for r in table('named_by_the_groups.tsv'):
        if r['rule'] in ('both', rule):
            named[r['group']] += took[r['group']] if r['dollars'] == 'all' else int(r['dollars'])
    if rule == 'careful':     # a group's own list of givers, whole, but never the gift that the group itself calls anonymous
        for r in table('named_by_the_groups.tsv'):
            if r['rule'] == 'careful, at least':
                named[r['group']] = max(named[r['group']], int(r['dollars']))
        for r in table('named_by_the_groups.tsv'):
            if r['rule'] == 'careful, without a name':
                named[r['group']] = min(named[r['group']], took[r['group']] - int(r['dollars']))
    return {g: (took[g], min(took[g], named[g]), took[g] - min(took[g], named[g])) for g in took}


def results():
    out = []
    for rule in ('careful', 'strict'):
        for name, cut in (('all returns, to March 2026', None), ('returns to December 2024 alone', CUT)):
            c = count(rule, cut)
            w, n, u = (sum(x[i] for x in c.values()) for i in range(3))
            out.append([rule, name, len(c), w, n, u, f'{100 * u / w:.1f}%'])
    return out


def groups():
    c, s = count('careful'), count('strict')
    return [[g, *c[g], f'{100 * c[g][2] / c[g][0]:.0f}%', s[g][2]] for g in sorted(c, key=lambda g: (-c[g][2], g))]


HEADS = {'results.tsv': ['rule', 'returns', 'groups', 'took_in', 'giver_named', 'no_giver_named', 'share'],
         'groups.tsv': ['group', 'took_in', 'giver_named', 'no_giver_named', 'share', 'no_giver_named_strict_rule']}
MADE = {'results.tsv': results, 'groups.tsv': groups}
if __name__ == '__main__':
    for n, f in MADE.items():
        L = ['\t'.join(map(str, r)) for r in [HEADS[n]] + f()]
        if '--write' in sys.argv:
            (O / 'tables' / n).write_text('\n'.join(L) + '\n', encoding='utf-8')
        print('\n'.join(L[:12]))
