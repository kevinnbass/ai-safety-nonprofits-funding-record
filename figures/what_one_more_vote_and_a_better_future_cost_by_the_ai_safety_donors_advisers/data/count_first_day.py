"""Counts the first day of Alex Bores's campaign, October 20, 2025, by the employer that the campaign's report prints.
python3 -I data/count_first_day.py REPORT     REPORT is the raw report 1958064.fec of the Federal Election Commission
employers.tsv beside this program has the 47 employers of the AI safety world and how each one is found. OpenAI and Google DeepMind aren't in it."""
import collections, re, sys
from pathlib import Path
DAY = '20251020'


def employers():
    lines = [x.split('\t') for x in (Path(__file__).resolve().parent / 'employers.tsv').read_text(encoding='utf-8').rstrip('\n').split('\n')[1:]]
    return [(n, re.compile(p)) for n, p in lines]


def world(printed, table):
    """the name of the employer when it is one of the 47, or None"""
    e = re.sub(r'[ .]+$', '', re.sub(r'\s+', ' ', printed.upper().strip()))
    return next((n for n, r in table if r.fullmatch(e)), None)


def people(report):
    """every person of that day: dollars and employer"""
    table, out = employers(), {}
    for x in Path(report).read_text(encoding='utf-8', errors='replace').split('\n'):
        r = [c.strip('"') for c in x.split('\x1c')] + [''] * 50
        if r[0] == 'SA11AI' and r[5] == 'IND' and r[19] == DAY and r[42] != 'X':
            first = (re.sub(r'[^A-Z ]', '', r[8].upper()).split() or [''])[0]
            k = re.sub(r'[^A-Z]', '', r[7].upper()), first, r[15]
            d, w = out.get(k, (0, None))
            out[k] = d + float(r[20] or 0), w or world(r[23], table)
    return out


def groups(report):
    """(who, people, dollars, how many of them gave exactly $7,000)"""
    p = list(people(report).values())
    ours, rest = [d for d, w in p if w], [d for d, w in p if not w]
    return [(n, len(g), round(sum(g)), sum(d == 7000 for d in g)) for n, g in (('the AI safety world', ours), ('everybody else', rest))]


def by_employer(report):
    c = collections.defaultdict(list)
    for d, w in people(report).values():
        if w:
            c[w].append(d)
    return sorted(((w, len(g), round(sum(g)), sum(d == 7000 for d in g)) for w, g in c.items()), key=lambda z: (-z[2], z[0]))


if __name__ == '__main__':
    for z in groups(sys.argv[1]) + by_employer(sys.argv[1]):
        print(*z, sep='\t')
