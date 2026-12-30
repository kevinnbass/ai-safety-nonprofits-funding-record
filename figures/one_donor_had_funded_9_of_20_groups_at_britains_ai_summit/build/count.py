"""Check the tables, the page, the card and all pixels. --papers FOLDER counts again from the saved papers and looks up every quotation."""
import argparse
import collections
import csv
import hashlib
import html
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
N, S, Y = "group as Britain's list prints it", 'dollars awarded before November 1, 2023', "had the donor's money"
OURS = {'RAND Corporation': 'RAND Corporation', 'Center for AI Safety': 'Centre for AI Safety', 'Centre for the Governance of AI': 'Centre for the Governance of AI', 'Mila': 'Mila – Quebec Artificial Intelligence Institute', 'Montreal Institute for Learning Algorithms': 'Mila – Quebec Artificial Intelligence Institute', 'Future of Life Institute': 'Future of Life Institute', 'Carnegie Endowment for International Peace': 'Carnegie Endowment', 'Alignment Research Center': 'Alignment Research Center', 'Brookings Institution': 'Brookings Institution'}


# wide on purpose: any receiver whose name could be one of the 20; the ones that are somebody else stand in OTHERS
WIDE = {'Ada Lovelace Institute': 'lovelace|nuffield', 'AI Now Institute': r'\bai now', 'Alan Turing Institute': 'turing', 'Algorithmic Justice League': 'algorithmic', 'Alignment Research Center': 'alignment', 'Brookings Institution': 'brookings', 'Carnegie Endowment': 'carnegie', 'Centre for AI Safety': 'ai safety|artificial intelligence safety', 'Centre for Democracy and Technology': r'democracy (and|&)', 'Centre for Long-Term Resilience': 'resilience|alpenglow', 'Centre for the Governance of AI': r'governance of a|govai', 'Cohere for AI': r'\bcohere', 'Collective Intelligence Project': 'collective intel', 'Concordia AI': 'concordia', 'Future of Life Institute': 'future of life', 'Mila – Quebec Artificial Intelligence Institute': r'\bmila\b|learning algorithms|quebec', 'Mozilla Foundation': 'mozilla', 'Partnership on AI': 'partnership on', 'RAND Corporation': r'\brand\b', 'Real ML': r'\breal ml'}
OTHERS = {'AI SAFETY SUPPORT LTD', 'CARNEGIE MELLON UNIVERSITY', 'CONCORDIA UNIVERSITY'}


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9]', '', html.unescape(t).replace('\ufb01', 'fi').lower())


def read(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def check(args):
    R, A, C, G, F, X, Q = [draw_card.table(n) for n in ('the_20_groups', 'the_30_awards', 'lines_of_the_tax_returns', 'all_120_names', 'other_funders_found', 'others_on_the_list_with_awards', 'quotations')]
    page, limits = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')]
    need(len(R) == 20 and sum(r[Y] == 'yes' for r in R) == 9 and len(A) == 30, '20 groups, nine, 30 awards')
    s, k = collections.Counter(), collections.Counter()
    for a in A:
        need(a['day of the award'] < '2023-11-01', 'an award after the summit')
        s[a[N]] += int(a['dollars awarded'])
        k[a[N]] += 1
    for r in R:
        need(int(r[S] or 0) == s[r[N]] and int(r['number of awards'] or 0) == k[r[N]], 'sum of '+r[N])
    need(sum(s.values()) == 58946399, 'the eight sums together')
    P, L = 'dollars paid by tax returns that match no award on the list', "an award of the same sum on the donor's list"
    need((len(C), len({c[N] for c in C}), sum(int(c['dollars']) for c in C if c['paid or approved for later'] == 'paid in the year')) == (17, 6, 37567719), 'lines of the tax returns')
    for r in R:
        z = sum(int(c['dollars']) for c in C if c[N] == r[N] and c[L] == 'no') if r[N] != 'RAND Corporation' else 0
        need(int(r[P] or 0) == z and (not z or f'${z:,}' in page), 'tax returns, '+r[N])
    for c in C:
        need((c[L] == 'yes') == any(a[N] == c[N] and a['dollars awarded'] == c['dollars'] for a in A), 'same sum, '+c[N])
    need(collections.Counter(g['heading on the list'] for g in G) == {'Academia and civil society': 46, 'Governments': 27, 'Industry and related organisations': 40, 'Multilateral organisations': 7}, '120 names')
    need({g['name as printed'] for g in G if g['on the card'].endswith('9 groups')} == {r[N] for r in R if r[Y] == 'yes'}, 'the nine on the list')
    seen = [f for f in F if f['how we know it'] == 'seen for this page']
    need([len({f[N] for f in seen if f['funder'] == n}) for n in ('Microsoft', 'Google')] == [5, 4], 'Microsoft and Google')
    need(page.startswith("# One donor had funded 9 of 20 groups at Britain's AI summit\n") and len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1000, 'headline or ALT')
    for r in R:
        need(not r[S] or f'${int(r[S]):,}' in page, 'page without '+r[N])
    need(all(q['words'] in page for q in Q if q['who'] != 'Forbes India' and not q['words'].startswith('Cari Tuna and')), 'quotations on the page')
    listed = read(ROOT/'sources.tsv')
    for r in listed:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        t = (args.papers/'summit_list.html').read_text(encoding='utf-8')
        t = t[t.index('id="academia-and-civil-society"'):]
        names = [' '.join(html.unescape(re.sub(r'<[^>]+>', '', x)).split()) for x in re.findall(r'<li>(.*?)</li>', t[:t.index('id="multilateral-organisations"')], re.S)]
        rest = [' '.join(html.unescape(re.sub(r'<[^>]+>', '', x)).split()) for x in re.findall(r'<li>(.*?)</li>', t[t.index('id="multilateral-organisations"'):].split('</ul>')[0], re.S)]
        need([flat(x) for x in names+rest] == [flat(g['name as printed']) for g in G], 'the 120 names on the saved page')
        again = collections.Counter()
        for r in read(args.papers/'funder_list_2026-12-23.tsv'):
            if r['dated'] < '2023-11-01' and r['grantee'] in OURS:
                again[OURS[r['grantee']]] += int(r['dollars'])
        need(again == s, 'the awards, counted again')
        whole = read(args.papers/'good_ventures_all_lines_2016_2023.tsv')
        hits = [(g, r['receiver'], r['dollars'], r['line'], r['purpose'], r['year_to'], r['return_number']) for r in whole for g, words in WIDE.items() if re.search(words, r['receiver'], re.I) and r['receiver'] not in OTHERS]
        need(collections.Counter(hits) == collections.Counter(tuple(list(c.values())[:7]) for c in C), 'a line of the tax returns is left out or changed: '+str(set(hits) ^ {tuple(list(c.values())[:7]) for c in C}))
        need(set(WIDE) == {r[N] for r in R} and len(whole) == 933, 'a pattern for each of the 20')
        text = {}
        for q in Q:
            f = q['saved file']
            text.setdefault(f, flat((args.papers/f).read_text(encoding='utf-8', errors='replace')))
            need(flat(q['words']) in text[f] and flat(q['words'])+'zz' not in text[f], f+': '+q['words'][:60])
        print(len(Q), 'quotations found in their papers. 120 names and 30 awards counted again.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, n = line.split('  ', 1)
        need(digest(ROOT/n) == a, n)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL: '+str(exc))
