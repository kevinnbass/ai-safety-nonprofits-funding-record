"""Counts it again out of the two tables: python3 -I data/count_signers.py
tables/gifts_2025.tsv has every gift of the AI safety world to a member of Congress in 2025, $500 and more.
tables/other_ai_signatures.tsv has every name that was put on one of 142 other bills and resolutions about AI in 2025.
tables/members.tsv has all 553 members, the day of the first signature and what everybody else gave."""
import collections, random
from pathlib import Path
T = Path(__file__).resolve().parent.parent / 'tables'


def rows(name):
    x = [r.split('\t') for r in (T / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(x[0], r)) for r in x[1:]]


def group(m):
    return m['chamber'], 'Republican' if m['party'] == 'R' else 'Democrat'


def mean(v):
    v = list(v)
    return sum(v) / len(v)


def count(deals=2000):
    M = rows('members.tsv')
    money = collections.Counter()
    for g in rows('gifts_2025.tsv'):
        money[g['bioguide_id']] += float(g['dollars'])
    got = lambda m: money[m['bioguide_id']]
    Y, N = [m for m in M if m['first_signature']], [m for m in M if not m['first_signature']]
    out = [('the AI safety world, 2025', len(Y), mean(map(got, Y)), len(N), mean(map(got, N)))]
    for name, col in (('all other donors, 2025', 'all_other_givers_dollars_2025'), ('people at big tech companies, 2025', 'tech_company_people_dollars_2025'), ('the AI safety world, January 1 to October 14, 2026', 'ai_safety_dollars_2026_to_oct_14')):
        out.append((name, len(Y), mean(int(m[col]) for m in Y), len(N), mean(int(m[col]) for m in N)))
    for c in (('House', 'Republican'), ('House', 'Democrat'), ('Senate', 'Republican'), ('Senate', 'Democrat')):
        y, n = [m for m in Y if group(m) == c], [m for m in N if group(m) == c]
        out.append((f'{c[1]}s in the {c[0]}, 2025', len(y), mean(map(got, y)), len(n), mean(map(got, n))))
    # those who signed another bill about AI and none of the ten, and those who signed neither
    A, Z = [m for m in N if int(m['other_ai_bills_2025'])], [m for m in N if not int(m['other_ai_bills_2025'])]
    three = [(name, len(g), mean(map(got, g)), sum(got(m) > 0 for m in g)) for name, g in (('signed one of the ten chip control bills', Y), ('signed another bill or resolution about AI, and none of the ten', A), ('signed neither', Z))]
    # every other AI bill by itself, when it has 12 names or more: its signers against all others
    on = collections.defaultdict(set)
    for s in rows('other_ai_signatures.tsv'):
        on[s['bill']].add(s['bioguide_id'])
    single = sorted(((b, len(g), mean(money[i] for i in g), mean(got(m) for m in M if m['bioguide_id'] not in g)) for b, g in on.items() if len(g) >= 12), key=lambda x: -x[2] / max(x[3], 1))
    share = sum(map(got, Y)) / sum(map(got, M))
    # the five members of the same chamber and party who raise most like each signer
    raised = lambda m: int(m['all_other_givers_dollars_2025'])
    alike = sum(mean(got(x) for x in sorted((x for x in N if group(x) == group(m)), key=lambda x: (abs(raised(x) - raised(m)), x['bioguide_id']))[:5]) for m in Y)
    ai = lambda m: int(m['other_ai_bills_2025'])
    alike_ai = sum(mean(got(x) for x in sorted((x for x in N if group(x) == group(m)), key=lambda x: (abs(ai(x) - ai(m)), abs(raised(x) - raised(m)), x['bioguide_id']))[:5]) for m in Y)
    # the signatures dealt out again by lot, inside chamber, party and fifths of money raised
    cells = collections.defaultdict(list)
    for c in {group(m) for m in M}:
        q = sorted((m for m in M if group(m) == c), key=lambda m: (raised(m), m['bioguide_id']))
        for i, m in enumerate(q):
            cells[c, 5 * i // len(q)].append(m)
    rnd, most, true = random.Random(5), 0, sum(map(got, Y))
    order = sorted(cells)
    for _ in range(deals):
        most = max(most, sum(got(m) for k in order for m in rnd.sample(cells[k], sum(bool(x['first_signature']) for x in cells[k]))))
    return dict(rows=out, share=share, total=sum(map(got, M)), signers=true, times_alike=true / alike, times_alike_ai=true / alike_ai, three=three, single=single, most_by_lot=most, any_signers=sum(got(m) > 0 for m in Y), any_others=sum(got(m) > 0 for m in N))


if __name__ == '__main__':
    r = count()
    for name, a, b, c, d in r['rows']:
        print(f'{name}: {a} signers ${b:,.0f} on average, {c} others ${d:,.0f}, {b / d:.1f} times')
    for x in r['three']:
        print(*x)
    for x in r['single'][:5]:
        print(*x, round(x[2] / x[3], 1))
    for k in ('share', 'total', 'signers', 'times_alike', 'times_alike_ai', 'most_by_lot', 'any_signers', 'any_others'):
        print(k, round(r[k], 3))
