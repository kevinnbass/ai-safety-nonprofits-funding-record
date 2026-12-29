"""Who gave to Leading the Future, out of its six reports.  python3 -IB data/count_words.py FOLDER"""
import collections
import sys
from pathlib import Path

REPORTS = (('1939734', 'August 15 to December 31, 2025'), ('1963186', 'January 1 to March 31, 2026'), ('1993396', 'April 1 to June 30, 2026'),
           ('2022785', 'July 1 to September 30, 2026'), ('2035844', 'October 1 to 14, 2026'), ('2057215', 'October 15 to November 23, 2026'))


def tables(folder):
    F = Path(folder)
    give, out, total = collections.Counter(), [], 0
    for n, span in REPORTS:
        L = [x.replace('"', '').split('\x1c') for x in (F / f'ltf_{n}.fec').read_text(encoding='utf-8', errors='replace').split('\n')]
        head = next(x for x in L if x[0].startswith('F3X'))
        named = 0
        for x in L:
            if x[0].startswith('SA11AI') and x[42] != 'X':  # X: the two partners behind the firm's gift, not a second gift
                who = x[6] or f'{x[8]} {x[7]}'.title()
                give[who] += float(x[20])
                named += float(x[20])
        if named != float(head[29]):
            raise ValueError((n, named, head[29]))
        total += named
        out.append((n, span, f'${named:,.0f}'))
    who = {'A16Z CAPITAL MANAGEMENT, LLC': 'Andreessen Horowitz, as A16Z Capital Management', 'Greg Brockman': 'Greg Brockman, president of OpenAI', 'Anna Brockman': 'Anna Brockman, wife of Greg Brockman', 'PERPLEX AI INC.': 'Perplexity, as Perplex AI'}
    rows = [(who[k], f'${v:,.0f}', 'yes' if v > 10**6 else 'no') for k, v in give.most_common()]
    if sum(give.values()) != total:
        raise ValueError('the sum')
    return {'who_gave_to_leading_the_future.tsv': (['giver', 'dollars', 'on_the_card'], rows),
            'its_reports.tsv': (['report', 'days', 'gifts'], out)}


if __name__ == '__main__':
    for n, (h, L) in tables(sys.argv[1]).items():
        print(n, h, *L, sep='\n  ')
