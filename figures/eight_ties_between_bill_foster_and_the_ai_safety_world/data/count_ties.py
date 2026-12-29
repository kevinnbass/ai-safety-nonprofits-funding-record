"""The gifts, the campaign's total and who lobbied on the bill, out of the papers.  python3 -IB data/count_ties.py FOLDER"""
import hashlib
import json
import sys
from pathlib import Path

CAMPAIGN = ('1886955', '1902395', '1920283', '1940529', '1951787', '1966195', '1995834', '2052903', '2052923', '2056307')  # every report of 2025 and 2026 up to November 23, 2026
COMMITTEES = {'C00435099': 'campaign', 'C00571943': 'Fostering Progress PAC'}
# what the page counts under each tie: report and line; a promised refund (report 2056307, line 318) is left out
GIFTS = (('People at Anthropic', 'one of seven people who list Anthropic', (('1955187', 3), ('1966195', 219), ('1966195', 249), ('1995834', 810), ('1995834', 882), ('2056307', 272), ('2056307', 312), ('2056307', 353), ('2056307', 32), ('2055914', 5), ('2055914', 3), ('2055914', 4), ('2055914', 7))),
         ("Anthropic's lobbyist", 'Stuart Chapman, Thorn Run Partners', (('1480123', 33), ('1422080', 736), ('1613861', 291), ('1712636', 14), ('1819261', 267), ('2052903', 253))),
         ('A trustee of Anthropic', 'Christopher Stubbs, Harvard', (('402626', 333), ('522071', 328), ('722302', 477), ('728018', 484), ('763556', 260), ('959126', 1199), ('1003975', 377), ('1613861', 44), ('1712636', 289))),
         ('Stuart Russell', 'Stuart Russell, UC Berkeley', (('728018', 445), ('763533', 125), ('763566', 259), ('769413', 163), ('828229', 289), ('995353', 313), ('1035771', 127), ('1108006', 246), ('1480133', 1042), ('1652162', 367), ('1966195', 222))),
         ('Responsible Innovation PAC', 'Responsible Innovation PAC', (('1827648', 2057),)))
M = 'January February March April May June July August September October November December'.split()


def cells(F, n, i):
    return (F / f'fec_{n}.fec').read_text(encoding='utf-8', errors='replace').split('\n')[i - 1].strip('\r').replace('"', '').split('\x1c')


def day(x):
    return f'{M[int(x[4:6]) - 1]} {int(x[6:])}, {x[:4]}'


def tables(folder):
    F, rows, people = Path(folder), [], set()
    for tie, who, places in GIFTS:
        for n, i in places:
            f = cells(F, n, i)
            name = (f[6] or f[7] + ' ' + f[8]).upper()
            if tie == 'People at Anthropic':
                if 'ANTHROPIC' not in f[23].upper():
                    raise ValueError((n, i, 'the employer'))
                people.add(hashlib.sha256((f[7] + f[8]).upper().encode()).hexdigest())
            elif tie.split()[0] not in ('A', "Anthropic's") and tie.split()[-1].upper() not in name:
                raise ValueError((n, i, name[:3]))
            elif tie == "Anthropic's lobbyist" and ('CHAPMAN' not in name or 'THORN RUN' not in f[23].upper()):
                raise ValueError((n, i, 'the lobbyist'))
            elif tie == 'A trustee of Anthropic' and 'STUBBS' not in name:
                raise ValueError((n, i, 'the trustee'))
            if f[0] not in ('SA11AI', 'SA11C') or f[42].strip() or f[1] not in COMMITTEES:
                raise ValueError((n, i, f[0], f[1]))
            rows.append((f[19], tie, who, day(f[19]), f'${float(f[20]):,.0f}', COMMITTEES[f[1]], n))
    if len(people) != 7:
        raise ValueError(('people', len(people)))
    order = [t for t, _, _ in GIFTS]
    rows.sort(key=lambda r: (order.index(r[1]), r[0]))
    total = 0
    for n in CAMPAIGN:
        f = cells(F, n, 2)
        total += round(100 * float(f[34]))
    lob = []
    for name in ('lda_anthropic.jsonl', 'lda_three_groups.jsonl', 'lda_nvidia.jsonl'):
        for x in (F / name).read_text(encoding='utf-8').split('\n'):
            if x.startswith('{') and '3447' in x:
                r = json.loads(x)
                lob.append((r['client'].title().replace('Pbc', 'PBC').replace('Ai ', 'AI ').replace('Nvidia', 'NVIDIA'), r['registrant'].title().replace('Ai ', 'AI ').replace('Nvidia', 'NVIDIA'), r['period'].split(' (')[0] + ' ' + str(r['year']), 'https://lda.gov/filings/public/filing/' + r['filing_uuid'] + '/print/'))
    lob = sorted(set(lob))
    return {'the_gifts.tsv': (['tie', 'giver', 'day', 'dollars', 'committee', 'report'], [r[1:] for r in rows]),
            'who_lobbied_on_the_bill.tsv': (['client', 'filed_by', 'quarter', 'report'], lob),
            'all_individual_gifts.tsv': (['from', 'to', 'dollars', 'reports'], [('January 1, 2025', 'November 23, 2026', f'${total / 100:,.2f}', ', '.join(CAMPAIGN))])}


if __name__ == '__main__':
    for n, (h, L) in tables(sys.argv[1]).items():
        print(n, h, *L, sep='\n  ')
