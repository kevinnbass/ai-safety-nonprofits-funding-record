"""The votes and the money, out of the papers.  python3 -IB data/count_ban.py FOLDER"""
import collections
import csv
import re
import subprocess
import sys
from pathlib import Path


def house(p):
    t = Path(p).read_text(encoding='utf-8', errors='replace')
    return re.findall(r'party="(\w)" state="(\w+)"[^>]*>([^<]*)</legislator>\s*<vote>([^<]*)', t)


def committee(p, name):
    """in which column of the committee's vote sheet the X of a member of the left half stands"""
    t = subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, text=True, check=True).stdout.split('\n')
    head = next(x for x in t if 'REPRESENTATIVE' in x)
    row = next(x for x in t if x.strip().startswith(name))
    x = row.index('X')
    at = {k: head.index(k) for k in ('YEAS', 'NAYS', 'PRESENT')}
    return min(at, key=lambda k: abs(at[k] - x)), ' '.join(next(x for x in t if 'DISPOSITION' in x).split())


def tables(folder):
    F = Path(folder)
    H = house(F / 'house_roll_145_20250522.xml')
    v = {(n, s): x for _, s, n, x in H}
    where, what = committee(F / 'ec_vote_14.pdf', 'Mr. Evans')
    if (where, what) != ('NAYS', 'DISPOSITION: Not agreed to, by a roll call vote of 24 yeas to 29 nays.'):
        raise ValueError(('the committee', where, what))
    s = (F / 'vote_119_1_00363.xml').read_text(encoding='utf-8', errors='replace')
    if '(99-1)' not in s or 'To strike the section relating to support for artificial intelligence' not in s:
        raise ValueError('the Senate')
    q = 'H.R. 1 with the ten-year ban, on passage'
    votes = [('Celeste Maloy', 'Utah', 'House, roll call 145', 'May 22, 2025', q, v['Maloy', 'UT'], '215 to 214'),
             ('Kevin Hern', 'Oklahoma', 'House, roll call 145', 'May 22, 2025', q, v['Hern (OK)', 'OK'], '215 to 214'),
             ('Gabe Evans', 'Colorado', 'House, roll call 145', 'May 22, 2025', q, v['Evans (CO)', 'CO'], '215 to 214'),
             ('Gabe Evans', 'Colorado', 'Energy and Commerce Committee, vote 14', 'May 13, 2025', 'an amendment to strike the ban', 'Nay', '24 to 29')]
    C = {r['name']: r for r in csv.DictReader(open(F / 'our_candidates.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE)}
    day = lambda t: f"{'January February March April May June July August September October November December'.split()[int(t[5:7]) - 1]} {int(t[8:])}, {t[:4]}"
    money = [(n, C[n]['pac'], C[n]['for_or_against'], f"${float(C[n]['dollars']):,.0f}", day(C[n]['first_day']), day(C[n]['last_day']), C[n]['in_the_end']) for n in ('Celeste Maloy', 'Kevin Hern', 'Gabe Evans')]
    k = collections.Counter((p, x) for p, _, _, x in H)
    party = [(p, str(k[a, 'Yea']), str(k[a, 'Nay']), str(k[a, 'Present']), str(k[a, 'Not Voting'])) for p, a in (('Republicans', 'R'), ('Democrats', 'D'))]
    return {'the_votes.tsv': (['member', 'state', 'where', 'day', 'on', 'vote', 'result'], votes),
            'the_money.tsv': (['member', 'super_pac', 'for_or_against', 'dollars', 'first_report', 'last_report', 'in_november'], money),
            'the_house_by_party.tsv': (['party', 'yes', 'no', 'present', 'not_voting'], party)}


if __name__ == '__main__':
    for n, (h, L) in tables(sys.argv[1]).items():
        print(n, h, *L, sep='\n  ')
