"""Donations that two PACs passed on, out of the receivers' own reports to the Federal Election Commission, and what the two PACs' own reports show.
python3 -IB data/count_passed_on.py FOLDER     FOLDER holds the saved reports, NUMBER.fec
Prints no names of givers: each has a letter."""
import re
import sys
from pathlib import Path

PACS = {'C00904532': "The AI Policy Network's PAC", 'C00893883': "Americans for Responsible Innovation's PAC"}
RECEIVERS = {  # report: receiver, party, candidate or leadership PAC
    '1997470': ('Pete Ricketts', 'R', 'candidate'), '1994264': ('Don Beyer', 'D', 'candidate'), '2024876': ('Mike Rogers, Michigan', 'R', 'candidate'), '2048467': ('Mike Rogers, Michigan', 'R', 'candidate'), '2059491': ('Jim Risch', 'R', 'candidate'),
    '2024655': ('Seth Magaziner', 'D', 'candidate'), '2038066': ('Seth Magaziner', 'D', 'candidate'), '2023168': ('Jennifer McClellan', 'D', 'candidate'), '2025678': ('Deb Fischer', 'R', 'candidate'), '2026063': ('Christina Hines', 'D', 'candidate'),
    '1981253': ('American Excellence PAC', 'R', 'leadership PAC'), '2027109': ('American Excellence PAC', 'R', 'leadership PAC'), '2022706': ('Fighting for Missouri PAC', 'R', 'leadership PAC'), '1961911': ('LATTA PAC', 'R', 'leadership PAC'), '1973055': ("Let's Get to Work PAC", 'R', 'leadership PAC'), '2023766': ('JMAC PAC', 'D', 'leadership PAC')}
clean = lambda x: x.strip().strip('"').strip()


def lines(path):
    return [[clean(c) for c in l.split('\x1c')] for l in Path(path).read_text(encoding='latin-1').split('\n') if l.strip()]


def gifts(folder):
    """every gift of a person that a receiver says came through one of the two PACs: the entry of the person whose neighbour, or whose own note, names the PAC"""
    out = []
    for n, (who, party, kind) in RECEIVERS.items():
        L = [c for c in lines(Path(folder) / (n + '.fec')) if c[0] == 'SA11AI']
        by = {c[2]: c for c in L}
        seen = {}
        for c in L:
            t = ' '.join(c)
            pac = next((k for k in PACS if k in t), 'C00904532' if re.search(r'AI POLICY NETWORK|AIPN PAC', t, re.I) else 'C00893883' if re.search(r'AMERICANS FOR RESPONSIBLE INNOVATION', t, re.I) else None)
            if not pac:
                continue
            if c[5] == 'IND':
                seen[c[2]] = (c, pac)
            else:           # the PAC's own memo line: the person's entry is the one it points at, or the ones that point at it
                if c[3] in by and by[c[3]][5] == 'IND':
                    seen[c[3]] = (by[c[3]], pac)
                for d in L:
                    if d[3] == c[2] and d[5] == 'IND':
                        seen[d[2]] = (d, pac)
        for c, pac in seen.values():
            i = next(k for k in range(17, 23) if re.fullmatch(r'20\d{6}', c[k]))
            out.append(dict(pac=pac, receiver=who, party=party, kind=kind, report=n, day=c[i], dollars=float(c[i + 1]), giver=(c[7].upper(), c[8].upper().split(' ')[0]), employer=c[23]))
    return out


def own(folder, pac):
    """the reports of the PAC itself: number, days, lines, lines with a word for a donation passed on, dollars to politicians"""
    out = []
    for p in sorted(Path(folder).glob('*.fec')):
        L = lines(p)
        if L[1][1] != pac or not L[1][0].startswith('F3X'):
            continue
        d = [x for x in L[1] if re.fullmatch(r'20\d{6}', x)]
        words = sum(bool(re.search(r'earmark|conduit|intermediar', ' '.join(c), re.I)) for c in L)
        give = sum(float(c[20] if re.fullmatch(r'20\d{6}', c[19]) else c[next(k for k in range(17, 23) if re.fullmatch(r'20\d{6}', c[k])) + 1]) for c in L if c[0] == 'SB23')
        out.append(dict(report=p.stem, days=d[-3:] if len(d) > 3 else d, entries=sum(c[0][:2] in ('SA', 'SB') for c in L), passed_on=words, gave=give, sb23=sum(c[0] == 'SB23' for c in L)))
    return out


def tables(folder):
    """the three tables of the page that come out of the reports"""
    G = sorted(gifts(folder), key=lambda g: (g['day'], g['report'], g['receiver'], g['giver']))
    letters = {}
    for g in G:
        if g['giver'] not in letters:
            n = len(letters)
            letters[g['giver']] = (chr(65 + n // 26 - 1) if n > 25 else '') + chr(65 + n % 26)
    money = lambda x: f'${x:,.0f}'
    day = lambda x: f'{x[:4]}-{x[4:6]}-{x[6:]}'
    url = 'https://docquery.fec.gov/dcdev/posted/{}.fec'
    one = [(PACS[g['pac']], g['receiver'], g['party'], g['kind'], day(g['day']), money(g['dollars']), letters[g['giver']], 'yes' if 'ANTHROPIC' in g['employer'].upper() else 'no', g['report'], url.format(g['report'])) for g in G]
    two = []
    for r in sorted({(g['receiver'], g['party'], g['kind']) for g in G}, key=lambda r: (r[2], -sum(g['dollars'] for g in G if g['receiver'] == r[0]), r[0])):
        X = [g for g in G if g['receiver'] == r[0]]
        part = [sum(g['dollars'] for g in X if g['pac'] == p) for p in PACS]
        two.append((r[0], r[1], r[2], len(X), money(sum(part)), money(part[0]), money(part[1])))
    three = []
    for p, name in PACS.items():
        for o in own(folder, p):
            three.append((name, o['report'], day(o['days'][0]), day(o['days'][1]), o['entries'], o['sb23'], money(o['gave']), o['passed_on'], url.format(o['report'])))
    return {'the_donations_passed_on.tsv': (['through', 'receiver', 'party', 'kind', 'day', 'dollars', 'giver', 'lists_anthropic', 'report_of_the_receiver', 'address'], one),
            'by_receiver.tsv': (['receiver', 'party', 'kind', 'donations', 'dollars', 'through_the_ai_policy_networks_pac', 'through_aris_pac'], two),
            'the_pacs_own_reports.tsv': (['pac', 'report', 'from', 'to', 'entries', 'payments_to_candidates_and_pacs', 'dollars_of_these', 'lines_that_name_a_donation_passed_on', 'address'], three)}


if __name__ == '__main__':
    G = gifts(sys.argv[1])
    for pac, name in PACS.items():
        X = [g for g in G if g['pac'] == pac]
        print(name, len(X), 'gifts', sum(g['dollars'] for g in X), len({g['giver'] for g in X}), 'people | to candidates', sum(g['kind'] == 'candidate' for g in X), sum(g['dollars'] for g in X if g['kind'] == 'candidate'))
        for r in sorted({g['receiver'] for g in X}):
            Y = [g for g in X if g['receiver'] == r]
            print('   ', r, len(Y), sum(g['dollars'] for g in Y), len({g['giver'] for g in Y}), 'people', min(g['day'] for g in Y), max(g['day'] for g in Y), '| Anthropic', sum(g['dollars'] for g in Y if 'ANTHROPIC' in g['employer'].upper()))
        A = [g for g in X if 'ANTHROPIC' in g['employer'].upper()]
        print('    list Anthropic', len({g['giver'] for g in A}), sum(g['dollars'] for g in A))
        O = own(sys.argv[1], pac)
        for o in O: print('   own', o)
        print('    own reports', len(O), 'entries', sum(o['entries'] for o in O), 'passed on', sum(o['passed_on'] for o in O), 'gave', sum(o['gave'] for o in O), sum(o['sb23'] for o in O))
    C = [g for g in G if g['kind'] == 'candidate']
    print('candidates', len({g['receiver'] for g in C}), len(C), sum(g['dollars'] for g in C), 'people', len({g['giver'] for g in C}), 'Anthropic', len({g['giver'] for g in C if 'ANTHROPIC' in g['employer'].upper()}), '| all', len(G), sum(g['dollars'] for g in G), len({g['giver'] for g in G}))
