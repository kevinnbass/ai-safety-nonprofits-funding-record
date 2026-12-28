"""Counts the gifts of people who list Anthropic as their employer to the Republicans on the House Judiciary Subcommittee on Courts, Intellectual Property, Artificial Intelligence, and the Internet, and to Deborah Ross, out of the raw reports of their campaigns, PACs and joint funds.
python3 -IB data/count_panel.py FOLDER     FOLDER holds N.fec, one file a report (https://docquery.fec.gov/dcdev/posted/N.fec), and the reports are listed in tables/the_reports_read.tsv
A gift to a joint fund counts once, at the fund. A person is the last word of the last name and the first word of the first name; a last name of which one report leaves out the last letter is the same person (it happens once, and other reports print the full name with the same address). No name is printed, each person is a letter."""
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
FIRST, LAST = '2026-08-31', '2026-09-30'
MEMBERS = ('Russell Fry', 'Scott Fitzgerald', 'Ben Cline', 'Laurel Lee', 'Lance Gooden', 'Darrell Issa', 'Thomas Massie', 'Michael Baumgartner', 'Deborah Ross')
EMPLOYER = re.compile(r'ANT[HR]+R?OPIC')


def reports():
    out = defaultdict(list)
    for x in (HERE / 'tables' / 'the_reports_read.tsv').read_text(encoding='utf-8').rstrip('\n').split('\n')[1:]:
        member, committee, numbers = x.split('\t')
        out[member] += numbers.split(', ')
    return out


def gifts(folder):
    """member, day, dollars, person (last name, first name, zip code), report; every gift of a person at Anthropic, memo lines left out"""
    out = []
    for m, rs in reports().items():
        for n in rs:
            for x in (Path(folder) / f'{n}.fec').read_bytes().decode('cp1252', 'replace').replace('\r', '').split('\n'):
                p = [c.strip().strip('"') for c in x.split('\x1c')]
                if len(p) > 24 and p[0].startswith('SA11A') and p[5] == 'IND' and not (len(p) > 42 and p[42] == 'X') and EMPLOYER.search(p[23].upper()):
                    out.append((m, f'{p[19][:4]}-{p[19][4:6]}-{p[19][6:]}', float(p[20]), (p[7].upper().replace('-', ' ').split()[-1], (p[8].upper().split() or ['?'])[0], p[16][:5]), n))
    return sorted(out, key=lambda g: (g[1], MEMBERS.index(g[0]), g[3]))


def letters(g):
    """person -> letter, in the order of the first gift in the month; the gifts of the five first"""
    who, five = [], set(MEMBERS[:5])
    month = [x for x in g if FIRST <= x[1] <= LAST]
    seen = {}
    for x in [y for y in month if y[0] in five] + [y for y in month if y[0] not in five] + g:
        last, first, z = x[3]
        for k in who:
            if k[1] == first and (k[0] == last or ((k[0].startswith(last) or last.startswith(k[0])) and abs(len(k[0]) - len(last)) == 1)):
                k[2].add(z)
                break
        else:
            who.append((last, first, {z}))
            k = who[-1]
        seen[x[3]] = who.index(k)
    return {p: chr(65 + i) for p, i in seen.items()}


def month(folder):
    """the month: member, day, letter, dollars"""
    g = gifts(folder)
    a = letters(g)
    return [(x[0], x[1], a[x[3]], x[2], x[4]) for x in g if FIRST <= x[1] <= LAST]


def before(folder):
    g = gifts(folder)
    a = letters(g)
    return [(x[0], x[1], a[x[3]], x[2], x[4]) for x in g if x[1] < FIRST]



def where_it_went(folder):
    """the five: member, letter, dollars given in the month, of them seen at the member's campaign, and at the member's PAC.  The campaigns and PACs print the people behind a joint fund's transfers in line 12, as memo lines with the day of the gift."""
    a = letters(gifts(folder))
    given, seen = defaultdict(float), defaultdict(float)
    for m, d, l, v, n in month(folder):
        if m in MEMBERS[:5]:
            given[m, l] += v
    for x in (HERE / 'tables' / 'the_reports_read.tsv').read_text(encoding='utf-8').rstrip('\n').split('\n')[1:]:
        m, committee, numbers = x.split('\t')
        if m not in MEMBERS[:5]:
            continue
        kind = 'campaign' if 'FOR CONGRESS' in committee else 'PAC'
        for n in numbers.split(', '):
            for y in (Path(folder) / f'{n}.fec').read_bytes().decode('cp1252', 'replace').replace('\r', '').split('\n'):
                p = [c.strip().strip('"') for c in y.split('\x1c')]
                if len(p) < 25 or not p[7]:
                    continue
                straight = p[0].startswith('SA11AI') and p[5] == 'IND' and EMPLOYER.search(p[23].upper()) and not (len(p) > 42 and p[42] == 'X') and '20260831' <= p[19] <= '20260930' and not ('VICTORY' in committee or 'TEAM' in committee)
                if not straight and not (p[0] == 'SA12' and p[5] == 'IND' and p[19] >= '20260831'):
                    continue
                k = (re.sub('[^A-Z]', '', p[7].upper()), (p[8].upper().split() or ['?'])[0])   # a last name of two words stands as one word in one report
                for (last, first, z), l in a.items():
                    if first == k[1] and k[0].endswith(last):
                        seen[m, l, kind] += float(p[20])
                        break
    return [(m, l, v, seen[m, l, 'campaign'], seen[m, l, 'PAC']) for (m, l), v in given.items()]


if __name__ == '__main__':
    M = month(sys.argv[1])
    for m in MEMBERS:
        v = [x for x in M if x[0] == m]
        print(m, len({x[2] for x in v}), 'people', round(sum(x[3] for x in v), 2), 'dollars', [(x[1][5:], x[2], x[3]) for x in v])
    five = [x for x in M if x[0] in MEMBERS[:5]]
    print(len({x[2] for x in five}), 'people behind the five,', round(sum(x[3] for x in five), 2), 'dollars')
    print('before:', before(sys.argv[1]))
    W = where_it_went(sys.argv[1])
    print('where it went:', W)
    print(sum(x[2] for x in W), 'given,', sum(x[3] for x in W), 'at the campaigns,', sum(x[4] for x in W), 'at the PACs')
