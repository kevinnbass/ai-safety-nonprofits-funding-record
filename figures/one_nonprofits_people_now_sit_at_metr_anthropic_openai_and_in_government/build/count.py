"""Holds this page against its tables.
python3 -IB build/count.py --check            draws the card again, compares every pixel, counts again; the last line is "count: PASS"
python3 -IB build/count.py --controls FOLDER  spoils copies of this page in multiple ways, in a new empty FOLDER, and shows that each is caught"""
import re
import hashlib
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path
O = Path(__file__).resolve().parent.parent
TITLE = "One nonprofit's people now sit at METR, Anthropic, OpenAI and in government."
PLACES = ['METR', 'ARC', 'Anthropic', 'Government', 'AI bills', 'Donors', 'Elsewhere', 'Not found']
NAMED = {'Beth Barnes', 'Chris Painter', 'Hjalmar Wijk', 'Paul Christiano', 'Jacob Hilton', 'Holden Karnofsky', 'Eric Neyman', 'Buck Shlegeris'}
F = []


def ok(x, w):
    if not x:
        F.append(w)


def rows(n):
    L = [x.split('\t') for x in (O / n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    ok(all(len(r) == len(L[0]) for r in L), n + ': a line with too few or too many cells')
    return [dict(zip(L[0], r)) for r in L[1:]]


def check():
    T, LI, AL = ((O / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
    P, C, G, D, Q, S = (rows(n) for n in ('tables/where_the_36_are.tsv', 'tables/counts.tsv', 'tables/team_pages.tsv',
                                          'tables/days.tsv', 'tables/quotations.tsv', 'sources.tsv'))
    A = {s['address'] for s in S}
    # the people
    n = Counter(r['where_today'] for r in P)
    ok([r['where_today'] for r in C] == PLACES and {r['where_today']: int(r['people']) for r in C} == dict(n), 'counts.tsv is not the count of the rows')
    ok(len(P) == 36 and [r['row'] for r in P] == [f'{i:02d}' for i in range(1, 37)], 'the 36 rows')
    ok({r['person'] for r in P} == NAMED | {'staff, not named'}, 'a name that is not a public one')
    for r in P:
        if r['where_today'] == 'Not found':
            ok(not r['address'] and not r['paper'], 'row ' + r['row'] + ': not found, but with a paper')
        else:
            ok(r['address'] in A or r['address'].startswith('kept with the desk'), 'row ' + r['row'] + ': its address is not in sources.tsv')
            ok(re.fullmatch(r'202[56](-\d\d-\d\d)?', r['day_of_the_paper']) and r['how_the_person_was_matched'], 'row ' + r['row'] + ': day or match')
    ok(sum(r['address'].startswith('kept') for r in P) == 11 and '11 rows rest on papers' in LI, 'the rows without an address')
    # the team pages
    so = 0
    for r in G:
        so += int(r['new_people'])
        ok(so == int(r['people_so_far']) and int(r['new_people']) <= int(r['people_on_it']), 'team page of ' + r['day'])
        ok(r['address'].split('/')[4][:8] == r['day'].replace('-', ''), 'the day of the page ' + r['day'])
        ok(f"| {r['day']} | [{r['whose_page']}]({r['address']}) | {r['people_on_it']} | {r['new_people']} | {r['people_so_far']} |" in T, 'team page not on the page: ' + r['day'])
    ok(so == len(P) and len(G) == 16, 'the pages and the rows do not give the same number')
    # the page
    ok(T.startswith('# ' + TITLE + '\n\n![' + AL.strip() + '](CARD.png)\n'), 'title or picture text')
    for r in C:
        ok(f"| {r['where_today']} | {r['people']} |" in T, 'count not on the page: ' + r['where_today'])
    for r in D:
        ok(f"| {r['day']} | [{r['what']}]({r['address']}) |" in T, 'day not on the page: ' + r['day'])
    ok([r['day'] for r in D] == sorted((r['day'] for r in D), key=lambda d: '2024-04-17' if d == '2024-04' else d), 'the order of the days')
    ok([r['day'] for r in D].count('2023-09-19') == 3, 'three papers of September 19, 2023')
    ok('They show 36 people.' in T and 'Three of the 36 are at Anthropic.' in T and n['Anthropic'] == 3
       and 'Eight people at METR were on that team' in T and n['METR'] == 8 and 'seven of the 36' in LI and n['Not found'] == 7, 'a number in the sentences')
    # sources and addresses
    ok([s['source_id'] for s in S] == [f'S{i + 1}' for i in range(len(S))] and len(A) == len(S), 'the ids of the sources')
    ok(all(re.fullmatch('[0-9a-f]{64}', s['sha256_of_the_saved_file']) for s in S), 'a hash')
    ok(all(q['address'] == next((s['address'] for s in S if s['source_id'] == q['source_id']), '') for q in Q), 'the source of a quotation')
    ok({r['address'] for r in G + D} <= A, 'an address that is not in sources.tsv')
    for a in re.findall(r'\]\(([^)\s]+)\)', T + LI):
        ok(a in A if a.startswith('http') else (O / a).exists(), 'address ' + a)
    # what must stand and what must not
    for x in ('METR is hard on Anthropic', 'METR has not accepted funding from AI companies', "One day after another isn't one because of the other."):
        ok(x in T, 'missing: ' + x)
    own = re.sub(r'\]\(http[^)]*\)', ']', T + LI + AL)
    for q in Q:
        own = own.replace(q['words'], ' ')
    w = re.search(r'\bhidden\b|\bsecret(ly)?\b|\bcoordinat|\bshell\b|\bbought\b|\bpayroll\b|\b(he|him|his|she|her|hers)\b', own, re.I)
    ok(not w, 'a word that must not stand: ' + (w[0] if w else ''))
    for p in O.rglob('*'):
        if p.is_file() and p.suffix in ('.md', '.txt', '.tsv', '.py'):
            ok(not re.search('/' + r'(home|mnt|tmp|staging)/', p.read_text(encoding='utf-8')), 'a path of a computer in ' + p.name)
    # the card
    sys.path.insert(0, str(O / 'build'))
    import draw_card
    import make_tables
    ok(draw_card.TITLE.replace("’","'")==TITLE, 'the title of the card')
    flow = draw_card.FLOW
    ok(sorted(b['key'] for b in flow)==sorted(PLACES), 'eight destinations')
    ids = []
    for b in flow:
        which=b['rows'].split(',')
        ids.extend(which)
        ok(len(which)==int(b['people'])==n[b['key']], 'changed flow count for '+b['key'])
        ok(which==[r['row'] for r in P if r['where_today']==b['key']], 'wrong destination')
        ok(b['label']+', '+b['people']+'.' in AL, 'alt text count for '+b['key'])
    ok(sorted(ids)==[r['row'] for r in P], 'each person once')
    ok(n['ARC']+len(draw_card.C['note_refs'].split(','))==6 and draw_card.C['note_refs']=='11,19', 'six listed by ARC')
    ok(int(draw_card.C['total'])==len(P), 'wrong total')
    ok(all(z['month']+', '+z['event'] in AL for z in draw_card.STEPS),'timeline in alt text')
    ok(G[10]['day']=='2024-01-19' and G[10]['address']==S[10]['address'], 'capture for S11')
    q={r['id']:r['words'] for r in Q}
    proof=draw_card.PROOF
    ok(q['Q1'] in proof[0]['text'] and proof[1]['text']==q['Q4'] and q['Q6'] in proof[2]['text'], 'September excerpts')
    ok(' '.join(r['words'] for r in draw_card.STRIPS)==q['Q4'],'policy strips out of order')
    for r in draw_card.STRIPS:
        ok(r['page']=='1' and r['source']=='S23' and hashlib.sha256((O/'tables'/r['file']).read_bytes()).hexdigest()==r['sha256'],'policy crop '+r['file'])
    ok(q['Q19'] in draw_card.words() and q['Q4'] in AL,'quotations')
    ok(len(draw_card.STEPS)==5 and len(proof)==3, 'passage or date omitted')
    words=draw_card.word_count()
    ok(200<=words<=350, f'{words} words on the card')
    try:
        make_tables.generate()
    except (ValueError,AssertionError) as err:
        ok(False,'regeneration failed '+str(err))
    for line in (O/'MANIFEST.sha256').read_text().splitlines():
        expected,name=line.split('  ',1)
        ok(hashlib.sha256((O/name).read_bytes()).hexdigest()==expected,'manifest mismatch '+name)
    if not F:
        ok(draw_card.main([])==0, 'card pixels differ')
    print(len(P),'people,',len(G),'team pages,',len(proof),'passages,',len(draw_card.STEPS),'milestones,',len(S),'sources,',words,'words on the card')


def controls(folder):
    folder.mkdir(parents=True)
    spoil = [('tables/counts.tsv', 'METR\t8', 'METR\t9'), ('tables/where_the_36_are.tsv', '\tDonors\t', '\tAnthropic\t'),
             ('tables/where_the_36_are.tsv', '04\tstaff, not named', '04\tSome Name'), ('tables/team_pages.tsv', '2023-03-01\ttest team\t8\t7', '2023-03-01\ttest team\t8\t6'),
             ('README.md', '| Anthropic | 3 |', '| Anthropic | 4 |'), ('README.md', 'METR is hard on Anthropic', 'METR is mild on Anthropic'),
             ('tables/days.tsv', '2024-04-30', '2024-05-30'), ('sources.tsv', 'https://metr.org/about\t', 'https://metr.org/abouts\t'),
             ('ALT.txt', 'Government, 2.', 'Government, 3.'), ('tables/timeline.tsv','Sept. 2026','Sept. 2025'),
             ('tables/flow.tsv','METR\t8','METR\t9'), ('tables/passages.tsv','substantial advice','some advice'),
             ('tables/strips.tsv','ARC Evals','ARC'), ('tables/card.tsv','ARC still lists 6','ARC still lists 7')]
    shutil.copytree(O, folder / 'whole')
    r = subprocess.run([sys.executable, '-IB', str(folder / 'whole' / 'build' / 'count.py'), '--check'], capture_output=True, text=True)
    if r.returncode:
        print('the page itself fails, so the controls show nothing')
        return 1
    good = 0
    for i, (f, a, b) in enumerate(spoil):
        c = folder / str(i)
        shutil.copytree(O, c)
        t = (c / f).read_text(encoding='utf-8')
        if a not in t:
            print('the control does not fit:', f, a)
            continue
        (c / f).write_text(t.replace(a, b, 1), encoding='utf-8')
        r = subprocess.run([sys.executable, '-IB', str(c / 'build' / 'count.py'), '--check'], capture_output=True, text=True)
        hit = r.returncode == 1 and r.stdout.rstrip().endswith('count: FAIL')
        good += hit
        print('caught' if hit else 'MISSED', f, '|', next((x for x in r.stdout.split('\n') if x.startswith('FAULT')), '')[:110])
    print('controls:', 'PASS' if good == len(spoil) else 'FAIL')
    return 0 if good == len(spoil) else 1


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--controls':
        sys.exit(controls(Path(sys.argv[2])))
    if sys.argv[1:] not in ([], ['--check']):
        raise SystemExit(__doc__)
    try:
        check()
    except (KeyError, ValueError, IndexError, TypeError, OSError) as x:
        F.append('a cell or a file: ' + repr(x)[:100])
    for x in F:
        print('FAULT', x)
    print('count: FAIL' if F else 'count: PASS')
    sys.exit(1 if F else 0)
