"""count.py --check [--papers FOLDER]: counts the tables again, holds README.md, LIMITS.md and ALT.txt against them, draws the card again and checks MANIFEST.sha256.
--papers also finds every quotation and the years of the Putnam question in the saved papers. The last line is "count: PASS"."""
import argparse, csv, hashlib, html, re, sys
from collections import Counter
from pathlib import Path
from PIL import Image, ImageChops
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'build'))
SECOND = (19, 7, 3)                                                  # the second reader: sooner, not yet, on time
SOONER, NOT_YET, ON_TIME, TASKS = 20, 6, 2, 15                       # the one place where the count stands


def need(ok, what):
    if not ok:
        raise ValueError(what)


def rows(n):
    with (ROOT/n).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def plain(s):
    return re.sub(r'[^a-z0-9]+', '', s.lower())


def check(papers):
    T, A, C, S = rows('tables/the_28_dates.tsv'), rows('tables/all_103_dates.tsv'), rows('tables/card_rows.tsv'), {r['id']: r for r in rows('sources.tsv')}
    page, limits, alt = ((ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
    for r in T:
        named = float(r['year_named'])
        if r['year_done']:
            off = named-float(r['year_done'])
            need(abs(off-float(r['off_by'])) < 0.051, 'off by: '+r['task'])
            res = 'sooner' if off > 1 else 'on time' if off >= -1 else 'later'
        else:
            res = 'not yet' if named <= 2025.95 else 'open'
        need(res == r['result'], f"result: {r['survey']} {r['task']}")
        need(f"| {r['survey']} | {r['task']} | {named:.1f} |" in page, 'not on the page: '+r['task'])
    n = Counter(r['result'] for r in T)
    need((n['sooner'], n['not yet'], n['on time'], len({r['task'] for r in T})) == (SOONER, NOT_YET, ON_TIME, TASKS), f'the count: {dict(n)}')
    N, miss = len(T), SOONER+NOT_YET
    W = rows('tables/two_readers.tsv')
    second = Counter(r['second_reader'] for r in W if r['counted_by_the_second'] == 'yes')
    need((second['sooner'], second['not yet'], second['on time']) == SECOND and sum(SECOND[:2]) == miss, f'the second reader: {dict(second)}')
    need({(r['survey'], r['task'], r['result']) for r in T} == {(r['survey'], r['task'], r['first_reader']) for r in W if r['first_reader'] != 'left out'}, 'the first reader in the table of two')
    B = [r for r in rows('tables/second_reader_all_103_dates.tsv') if r['as_asked'] == 'yes' and r['result'] in ('sooner', 'not yet', 'on time')]
    tally = lambda q: tuple(sum(r['result'] == k for r in q) for k in ('sooner', 'not yet', 'on time'))
    need(tally([r for r in B if r['done_before_the_question'] != 'yes']) == (25, 7, 3) and '| 35 | 25 | 7 | 3 | 32 |' in page, 'the second reader, 35 dates')
    need(tally([r for r in B if r['done_before_the_question'] == 'no']) == SECOND, 'the second reader, 29 dates')
    need(tally([r for r in B if float(r['year_named']) < 2026]) == (10, 7, 3) and '| 20 | 10 | 7 | 3 | 17 |' in page, 'the second reader, 20 dates')
    agree = sum(r['first_reader'] in ('sooner', 'not yet') and r['first_reader'] == r['second_reader'] for r in W)
    both = {(r['survey'], r['task']) for r in W if r['first_reader'] == 'on time' or (r['second_reader'] == 'on time' and r['counted_by_the_second'] == 'yes')}
    need(len(both) == 4 and {s for s, _ in both} == {'2016'} and 'together name four' in page, f'on time in either list: {both}')
    need(f'{agree} misses are the same in both' in page and f'only {agree} of them' in limits, 'the misses that both have')
    need(f'Of the {N} dates in the three surveys that the first reader could judge, {miss} missed' in page and f'{N} of its dates are judged here. {miss} missed' in alt, 'the count in words')
    need({(r['survey'], r['task']) for r in A if r['group'] == 'counted'} == {(r['survey'], r['task']) for r in T}, 'the 28 among all')
    need(Counter(r['survey'] for r in A) == {'2016': 32, '2022': 32, '2023': 39}, 'tasks a survey')
    g = Counter(r['group'].split(' ')[0]+(' ahead' if r['group'].endswith('ahead') else '') for r in A)
    need((g['a'], g['met'], g['the ahead'], g['the']) == (12, 10, 40, 13), f'the other dates: {g}')
    need(all(r['result'] == 'sooner' for r in A if r['group'].split(' ')[0] in ('a', 'met')), 'the 22 left out are all too late')
    for r in C:
        gap = float(r['named_year'])-float(r['happened_year'])
        need(r['gap_label'] == f'{round(gap)} years' or (r['task'] == 'Olympiad gold' and int(r['named_year'])-int(float(r['happened_year'])) == int(r['gap_label'].split()[0])), 'gap: '+r['task']+' '+r['asked'])
        need(r['task'] != 'Putnam contest' or any(t['survey'] == r['asked'][-4:] and t['task'].startswith('Putnam') and t['year_named'] == r['named_year'] and t['year_done'] == r['happened_year'] for t in T), 'card against table')
        need(r['named_label'] in alt and r['gap_label'] in alt, 'card in words')
    need(f'of {N} would have missed' in limits and f'{miss-3} of {N}' in limits and f'{miss-1} of {N}' in limits, 'LIMITS')
    if papers:
        P = {}
        for i, r in S.items():
            need(digest(papers/r['file']) == r['sha256'], 'another file: '+r['file'])
            t = (papers/r['file']).read_text(encoding='utf-8', errors='replace')
            P[i] = plain(html.unescape(re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>|<[^>]+>', ' ', t)) if r['file'].endswith('.html') else t)
        Q = rows('tables/quotations.tsv')
        for r in Q:
            need(plain(r['exact_words']) in P[r['source']], 'not in its paper: '+r['exact_words'][:70])
        t = (papers/S['S1']['file']).read_text(encoding='utf-8', errors='replace')
        need(re.search(r'Putnam Math Competition\s+Perform as well as the best\s+45\s+X\s+33\.8', t), 'Table S5, Putnam')
        chart = dict((l.split('\t')[0], l.split('\t')[1:]) for l in (papers/'fig2_2023_years_read_from_chart.tsv').read_text().splitlines())
        need([float(x) for x in chart['Putnam']] == [2033.6, 2031.1], 'Figure 2, Putnam')
        print(f'{len(Q)} quotations and the years of the Putnam question stand in their papers.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    import draw_card
    im = draw_card.draw()
    for name, w in (('CARD.png', None), ('preview1000.png', 1000), ('preview390.png', 390)):
        want = im if w is None else im.resize((w, round(im.height*w/im.width)), Image.Resampling.LANCZOS)
        with Image.open(ROOT/name) as saved:
            need(saved.size == want.size and ImageChops.difference(saved.convert('RGB'), want).getbbox() is None, 'the picture differs: '+name)
    for l in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, name = l.split('  ', 1)
        need(digest(ROOT/name) == h, 'manifest: '+name)
    print(f'{N} dates, {TASKS} tasks: {SOONER} sooner, {NOT_YET} not yet, {ON_TIME} on time, {miss} missed.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args().papers)
    except (ValueError, KeyError, OSError, IndexError) as e:
        sys.exit('count: FAIL: '+str(e))
