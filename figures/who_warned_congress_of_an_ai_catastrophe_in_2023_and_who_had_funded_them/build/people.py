"""The people of tables/WHOLE.tsv: one entry a person from outside government, over all of that person's appearances."""
import csv


def people(path):
    P = {}
    for r in csv.DictReader(open(path, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
        if r['group'] == 'government':
            continue
        p = P.setdefault(r['person'], {'group': r['group'], 'warned': False, 'clear': False, 'loose': False, 'times': 0})
        assert p['group'] == r['group'], r['person']
        p['times'] += 1
        p['warned'] |= r['mark'] == 'A'
        p['clear'] |= r['mark'] == 'A' and r['second_mark'] == '-'
        p['loose'] |= 'A' in (r['mark'], r['second_mark'])
    return P
