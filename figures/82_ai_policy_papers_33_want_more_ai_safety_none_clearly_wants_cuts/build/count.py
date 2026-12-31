"""count.py --check [--papers FOLDER]: counts the tables again, holds README.md, LIMITS.md and ALT.txt against them, draws the card again and checks MANIFEST.sha256.
--papers also finds every quotation in its saved paper. The last line is "count: PASS"."""
import argparse, csv, hashlib, html, re, subprocess, sys
from collections import Counter
from pathlib import Path
from PIL import Image, ImageChops
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'build'))
MORE, LESS, MORE2, LESS2 = 'asks_for_more_ai_safety', 'asks_to_end_or_cut_an_ai_safety_rule_test_or_office', 'second_reader_asks_for_more', 'second_reader_asks_to_end_or_cut'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def rows(n):
    with (ROOT/n).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def plain(s):
    return re.sub(r'[^a-z0-9$]+', '', s.lower())


def check(papers):
    T, O, Q, F, G = (rows('tables/'+n) for n in ('the_82_reports.tsv', 'the_20_of_the_other_side.tsv', 'quotations.tsv', 'the_13_writers_by_footnote.tsv', 'grants_to_govai.tsv'))
    page, limits, alt = ((ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
    a, b, a2, b2 = (Counter(r[k] for r in T) for k in (MORE, LESS, MORE2, LESS2))
    size = Counter(r['group'] for r in T)
    need(len(T) == 82 == len({r['id'] for r in T}) and len(size) == 9 and sorted(size.values()) == [2]+[10]*8, 'the 82 and the nine groups')
    need((a['yes'], a['no'], a['no, for something else'], a['unclear']) == (33, 34, 8, 7), 'asks for more: '+str(a))
    need((b['yes'], b['unclear'], b['no']) == (0, 4, 78), 'asks to cut: '+str(b))
    need((a2['yes'], b2['yes'], b2['unclear']) == (39, 0, 6), 'the second reader: '+str((a2, b2)))
    both = lambda r: r[MORE] == r[MORE2] == 'yes'
    dim = lambda r: 'unclear' in (r[LESS], r[LESS2])
    need((sum(map(both, T)), sum(map(dim, T))) == (33, 9), 'both readers')
    need(Counter(r['names_nonprofits_researchers_or_checkers'] for r in T if r[MORE] == 'yes') == {'yes': 25, 'unclear': 5, 'no': 3}, 'who is named')
    need([sum(r[k] == 'yes' for r in O) for k in ('asks_for_more_in_its_own_field', 'asks_for_less_of_its_own_subject', 'asks_for_fewer_or_narrower_rules_for_others')] == [3, 0, 15] and len(O) == 20, 'the other side')
    need(sum(int(r['writers']) for r in F) == 13 and [int(r['writers']) for r in F][:2] == [1, 2], 'the 13 writers')
    need((len(G), sum(int(r['dollars']) for r in G)) == (15, 46705815), 'the grants')
    need(page.startswith('# At least 33 of 82 AI policy papers ask for more AI safety. None clearly asks to end or cut a rule, a test or an office.\n'), 'the first line')
    for g in size:
        own = [r for r in T if r['group'] == g]
        n = [sum(map(both, own)), sum(r[MORE2] == 'yes' for r in own), sum('yes' in (r[LESS], r[LESS2]) for r in own), sum(map(dim, own))]
        need(f'| {g} | {size[g]} | {n[0]} | {n[1]} | {n[2]} | {n[3]} |' in page, 'the row of '+g)
    need('| **All nine** | **82** | **33** | **39** | **0** | **9** |' in page and '$46,705,815' in page and '33 of 82 against 3 of 20' in limits and '33 ask for more' in alt and 'Unclear: 9' in alt, 'the sums on the page')
    for r in T:
        need(f"[{r['title']}]({r['address']}), {r['date']}" in page and r['the_words'], 'not on the page: '+r['title'])
    if papers:
        P = {}
        for r in rows('sources.tsv'):
            p = papers/r['file']
            need(digest(p) == r['sha256'], 'another file: '+r['file'])
            t = subprocess.run(['pdftotext', str(p), '-'], capture_output=True, text=True, check=True).stdout if p.suffix == '.pdf' else p.read_text(encoding='utf-8', errors='replace')
            P[r['id']] = plain(html.unescape(re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>|<[^>]+>', ' ', t)) if p.suffix == '.html' else t)
        for r in Q:
            need(plain(r['exact_words']) in P[r['source']] or r['source'] == 'S1' and plain(r['exact_words']) in P['S1w'], 'not in its paper: '+r['exact_words'][:70])
        print(f'{len(Q)} quotations stand in their papers.')
        unit = papers/'the_102'
        if unit.is_dir():
            for r in T+O:
                t = plain((unit/(r['id']+'.txt')).read_text(encoding='utf-8', errors='replace'))
                need(all(plain(x) in t for k in ('the_words', 'words_on_less', 'second_reader_words_on_more', 'second_reader_words_on_cuts') for x in r[k].split('. ')), 'not in its paper: '+r['id'])
            print(f'The words of all {len(T)+len(O)} papers stand in them.')
    for link in re.findall(r'\]\((?!https?:|\.\./)([^)#]+)\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    import draw_card
    for n, want in draw_card.copies(draw_card.draw()):
        with Image.open(ROOT/n) as saved:
            need(saved.size == want.size and ImageChops.difference(saved.convert('RGB'), want).getbbox() is None, 'the picture differs: '+n)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, n = line.split('  ', 1)
        need(digest(ROOT/n) == h, 'manifest: '+n)
    print('82 papers of nine groups: 33 ask for more by both readers, 39 by the second, 0 to end or cut, 9 unclear to one of them. The other side: 3, 0 and 15 of 20 by the first reader.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args().papers)
    except (ValueError, KeyError, OSError, IndexError) as e:
        sys.exit('count: FAIL: '+str(e))
