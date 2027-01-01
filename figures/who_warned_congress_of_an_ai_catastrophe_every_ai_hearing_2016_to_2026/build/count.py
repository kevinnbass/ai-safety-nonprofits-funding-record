"""Recount the two registers. Run with --check to verify the page files."""
import argparse
from collections import Counter
import re
import struct
import csv
from datetime import date
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GROUPS = ('tie', 'none', 'old')


def read(path):
    with (ROOT / path).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def require(ok, message):
    if not ok:
        raise SystemExit('Check failed for ' + message)


def clear(r):
    return r['final'] == 'A' and r['final_clear'] == 'yes'


def pool(rows):
    return [r for r in rows if r['final'] != 'none']


def person_rows(rows):
    people = {}
    for r in pool(rows):
        people.setdefault(r['person_id'], []).append(r)
    for appearances in people.values():
        yield dict(tie=next(g for g in ('tie', 'old', 'none')
                            if any(r['tie'] == g for r in appearances)),
                   warned=any(map(clear, appearances)))


def summary(label, hearings, rows):
    counted = pool(rows)
    result = dict(year=label, hearings=len(hearings), appearances=len(rows),
                  unreadable=len(rows)-len(counted), readable=len(counted),
                  warnings=sum(map(clear, counted)))
    for g in GROUPS:
        subset = [r for r in counted if r['tie'] == g]
        result[g+'_warnings'] = sum(map(clear, subset))
        result[g+'_base'] = len(subset)
    return result


def totals(hearings, rows):
    def part(label, test):
        keys = {h['hearing'] for h in hearings if test(h)}
        return summary(label, keys, [r for r in rows if r['hearing'] in keys])
    years = sorted({h['day'][:4] for h in hearings})
    data = [part(y, lambda h: h['day'][:4] == y) for y in years]
    data.append(summary('All', hearings, rows))
    data.append(part('Without 2023', lambda h: h['day'][:4] != '2023'))
    return data


def agreement(rows, first, second, yes):
    both = [r for r in rows if all(r[k] in ('A','B','C') for k in ('m1','m2'))]
    n = len(both)
    a, b = [sum(r[k] == yes for r in both) for k in (first, second)]
    same = sum((r[first] == yes) == (r[second] == yes) for r in both)
    chance = (a*b + (n-a)*(n-b)) / n**2
    return same, n, round(100*same/n, 1), round((same/n-chance)/(1-chance), 2)


def chamber_table(hs, rows):
    out = []
    for name in ('House', 'Senate', 'Joint'):
        keys = {h['hearing'] for h in hs if h['chamber']==name}
        data = summary(name, keys, [r for r in rows if r['hearing'] in keys])
        out.append(dict(chamber=data.pop('year'), **data))
    return out


def people_table(rows):
    out = []
    for period, subset in [('2016–2026', rows),
                           ('Without 2023', [r for r in rows if r['day'][:4]!='2023'])]:
        persons = list(person_rows(subset))
        data = dict(period=period, warnings=sum(p['warned'] for p in persons),
                    people=len(persons))
        for g in GROUPS:
            group = [p for p in persons if p['tie']==g]
            data[g+'_warnings'] = sum(p['warned'] for p in group)
            data[g+'_base'] = len(group)
        out.append(data)
    return out


def verify_table(file, data, md):
    expected = [{k:str(v) for k,v in r.items()} for r in data]
    require(read('tables/'+file+'.tsv') == expected, file)
    for row in expected:
        cells = [next(iter(row.values()))]
        if 'people' in row:
            cells.append(row['warnings']+' of '+row['people'])
        else:
            cells.extend(row[k] for k in ('hearings','appearances','readable','warnings'))
        for group in GROUPS:
            n, w = row[group+'_base'],row[group+'_warnings']
            cells.append('—' if n=='0' else w+' of '+n)
        require('| '+' | '.join(cells)+' |' in md.replace('**','').splitlines(),
                'README.md '+cells[0])


def verify(hs, rows, years, chambers, people):
    md = (ROOT/'README.md').read_text(encoding='utf-8')
    # Pin every number including prose, quotations and links independently of the manifest.
    digits = ' '.join(re.findall(r'[0-9]+', md))
    require(hashlib.sha256(digits.encode()).hexdigest() ==
            'bb5cfdf798f558795c5f33724548278c684a6594dbda725d202d1ec02c8a6dbe', 'README.md numbers')
    require(len({h['hearing'] for h in hs})==len(hs)==158, 'hearings')
    require(len({r['id'] for r in rows})==len(rows)==517, 'appearances')
    for h in hs:
        b = [r for r in rows if r['hearing']==h['hearing']]
        require(h['cls']=='STRICT' and all(r['day']==h['day'] for r in b)
                and [int(h[k]) for k in ('appearances','readable','clear')] ==
                [len(b),len(pool(b)),sum(map(clear,b))], h['hearing'])
    verify_table('by_year', years, md)
    verify_table('by_chamber', chambers, md)
    verify_table('by_person', people, md)
    require([list(r.values())[1:] for r in years[-2:]] ==
            [[158,517,12,505,35,14,58,20,439,1,8],
             [121,388,12,376,25,7,37,17,333,1,6]], 'totals')
    require([list(r.values())[1:] for r in people] ==
            [[31,435,11,41,19,388,1,6],[24,341,6,29,17,306,1,6]], 'people')
    require(agreement(rows,'m1','m2','A') == (496,505,98.2,0.92), 'flag agreement')
    require(agreement(rows,'clear1','clear2','yes') == (479,505,94.9,0.69), 'clarity')
    sources = read('sources.tsv')
    ids = {r['source_id'] for r in sources}
    require(len(ids)==len(sources), 'unique sources')
    require({'LATE_A','LATE_B','LATE_KEY'} <= ids, 'additional sources')
    late = {r['late_id']:r for r in rows if r['late_id']}
    require(set(late) == {f'P{n:02}' for n in range(1,13)}
            and sum(bool(r['late_id']) for r in rows)==12, 'additional readings')
    for key,r in late.items():
        expected = {'P06':'ABB','P08':'BCC','P12':'BAA'}.get(key,'BBB')
        require(r['second_source']=='LATE_A' and r['third_source']=='LATE_B'
                and r['first_statement'] and r['read2']=='statement'
                and r['readers']=='3' and r['m1']+r['m2']+r['m3']==expected
                and r['clear2']==r['clear3']=='no'
                and r['clear1']==('yes' if key=='P06' else 'no'), key+' votes')
    require(sum(r['m3'] in ('A','B','C') for r in rows)==52, 'third readings')
    require(Counter(r['final_clear'] for r in rows if r['final']=='A') ==
            {'yes':35, 'no':30, '?':5}, 'possible warnings')
    grants = read('tables/awards.tsv')
    awards = {r['ref']:r for r in grants}
    require(len(awards)==len(grants)==518,'awards')
    for ref,grant in awards.items():
        for col,field in [('last_for','last_ref'),('other_reference_for','other_refs')]:
            require(grant[col].split()==[r['id'] for r in rows if ref in r[field].split()],ref)
    for r in rows:
        i = r['id']
        require(r['hearing'] in ids and r['tie'] in GROUPS and r['person_id'] and
                r['final'] in ('A','B','C','none'), i)
        for key in ('first_statement','second_source','third_source','award_reader_A','award_reader_B',
                    'center_reader_A','center_reader_B'):
            require(not r[key] or r[key] in ids, i+' '+key)
        require(all(p.split(':')[1] in ids for p in r['packet'].split()), i+' packet')
        if r['tie']!='none' and r['award_to']!='anthropic':
            day = date.fromisoformat(r['day'])
            last = date.fromisoformat(r['last'])
            require(last < day and (last.replace(year=last.year+5)<day) ==
                    (r['tie']=='old') and r['last_ref'], i)
        for ref in r['last_ref'].split():
            require(awards[ref]['dated']==r['last'],i+' '+ref)
        votes = [j for j in '123' if r['m'+j] in ('A','B','C')]
        if r['final']=='none':
            require(not votes and not r['words'] and not r['location'] and not r['final_clear'],i)
            continue
        require(len(votes)==int(r['readers']) and len(votes) in (2,3), i+' readers')
        # For a B/C split the first vote decides, as in the original rules.
        winner = Counter(r['m'+j] for j in votes).most_common(1)[0][0]
        require(winner==r['final'] and (winner=='A' or not r['final_clear']), i+' mark')
        flags = [j for j in votes if r['m'+j]=='A']
        yes = sum(r['clear'+j]=='yes' for j in flags)
        require(votes and (2*len(flags)>len(votes)) == (r['final']=='A'), i+' majority')
        if r['final']=='A':
            status = 'yes' if 2*yes>len(flags) else 'no' if 2*yes<len(flags) else '?'
            require(status==r['final_clear'],i+' clarity')
        if clear(r):
            require(yes>=2 and r['words'] and r['words'] in md and r['location'] and
                    r['location'].split()[1].split(':')[0] in ids, i+' quotation')
    alt = (ROOT/'ALT.txt').read_text(encoding='utf-8').splitlines()
    limits = (ROOT/'LIMITS.md').read_text(encoding='utf-8')
    all_years = years[-2]
    a,b = [all_years[g+'_warnings']/all_years[g+'_base'] for g in GROUPS[:2]]
    rates = f'{a:.1%} and {b:.1%}'
    require(rates in limits and rates in ' '.join(alt) and f'{a/b:.2f}' in limits, 'rates')
    russell = [dict(r,tie='old') if r['id']=='2023_S-028' else r for r in rows]
    older = summary('Older award',hs,russell)
    for g in GROUPS:
        require(f"{older[g+'_warnings']} of {older[g+'_base']}" in limits, 'Russell '+g)
    for row in years[:-1]:
        cells = [str(row[k]) for k in ('year','hearings','readable','warnings',
                 'tie_warnings','none_warnings','old_warnings')]
        if cells[0]=='All':
            cells[0]='Total'
        require(any(line.split()==cells for line in alt),'ALT.txt '+cells[0])
    for name in ('CARD.png','CARD_2.png'):
        w,h = struct.unpack('>II',(ROOT/name).read_bytes()[16:24])
        require(w==3000 and h<=1.25*w,name)
    checked = set()
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        digest, name = line.split('  ',1)
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name)
        checked.add(name)
    required = {'README.md','LIMITS.md','sources.tsv','CARD.png','CARD_2.png','ALT.txt',
                'build/count.py','build/draw.py','tables/README.md'}
    required.update('tables/'+k+'.tsv' for k in
                    ('appearances','hearings','awards','by_year','by_person','by_chamber'))
    required.update('build/fonts/'+f+ext for f in ('newsreader','inter')
                    for ext in ('.woff2','-license.txt'))
    require(required <= checked, 'manifest coverage')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    hs, rows = read('tables/hearings.tsv'), read('tables/appearances.tsv')
    years, chambers, people = totals(hs,rows), chamber_table(hs,rows), people_table(rows)
    for table in (years,chambers,people):
        print(*table[0],sep='\t')
        for row in table:
            print(*row.values(),sep='\t')
    if args.check:
        verify(hs,rows,years,chambers,people)
        print('Checks passed')
